#!/usr/bin/env python3
"""Email the LeetCode daily challenge every morning.

Fetches the daily challenge from LeetCode, formats the message, and sends it
through Gmail SMTP (or any SMTP server). No paid API is required.
"""
from __future__ import annotations

import argparse
import html
import os
import smtplib
import sys
import time
from datetime import date, datetime
from email.message import EmailMessage
from typing import Any
from zoneinfo import ZoneInfo

import requests

IST = ZoneInfo("Asia/Kolkata")
LEETCODE_URL = "https://leetcode.com/graphql"
DAILY_QUERY = """
query questionOfToday {
  activeDailyCodingChallengeQuestion {
    date
    link
    question {
      title
      titleSlug
      difficulty
    }
  }
}
"""


def env(name: str, default: str = "") -> str:
    return (os.getenv(name) or default).strip()


def fetch_daily() -> dict[str, Any]:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
        ),
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Origin": "https://leetcode.com",
        "Referer": "https://leetcode.com/problemset/",
    }
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            response = requests.post(
                LEETCODE_URL,
                json={"query": DAILY_QUERY, "operationName": "questionOfToday"},
                headers=headers,
                timeout=25,
            )
            response.raise_for_status()
            payload = response.json()
            daily = payload.get("data", {}).get("activeDailyCodingChallengeQuestion")
            if not daily or not daily.get("link"):
                raise RuntimeError(f"Unexpected LeetCode response: {str(payload)[:300]}")
            return daily
        except Exception as exc:  # noqa: BLE001
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not fetch LeetCode daily challenge: {last_error}")


def full_link(link: str) -> str:
    link = (link or "").strip()
    if link.startswith("http://") or link.startswith("https://"):
        return link
    if not link.startswith("/"):
        link = "/" + link
    return "https://leetcode.com" + link


def build_message(today: date, link: str) -> tuple[str, str]:
    start_raw = env("COUNT_START_DATE")
    try:
        start_date = date.fromisoformat(start_raw) if start_raw else today
    except ValueError as exc:
        raise RuntimeError("COUNT_START_DATE must be YYYY-MM-DD") from exc
    try:
        start_number = int(env("COUNT_START_NUMBER", "1") or "1")
    except ValueError as exc:
        raise RuntimeError("COUNT_START_NUMBER must be an integer") from exc
    count = start_number + max(0, (today - start_date).days)
    date_label = f"{today.day}/{today.month}/{today.strftime('%y')}"
    subject = f"Leetcode of the Day({date_label}) #{count}"
    body = f"{subject}:\n{full_link(link)}"
    return subject, body


def send_email(subject: str, body: str) -> None:
    host = env("SMTP_HOST", "smtp.gmail.com")
    try:
        port = int(env("SMTP_PORT", "465") or "465")
    except ValueError as exc:
        raise RuntimeError("SMTP_PORT must be a number") from exc
    username = env("SMTP_USER")
    password = env("SMTP_PASSWORD")
    recipient = env("EMAIL_TO") or username
    sender = env("EMAIL_FROM") or username
    missing = [
        name for name, value in {
            "SMTP_USER": username,
            "SMTP_PASSWORD": password,
            "EMAIL_TO (or SMTP_USER)": recipient,
        }.items() if not value
    ]
    if missing:
        raise RuntimeError("Missing email settings: " + ", ".join(missing))

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(body)
    html_body = (
        f"<p><strong>{html.escape(subject)}:</strong><br>"
        f"<a href=\"{html.escape(full_link(body.splitlines()[-1]))}\">{html.escape(full_link(body.splitlines()[-1]))}</a></p>"
    )
    message.add_alternative(html_body, subtype="html")

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=30) as smtp:
            smtp.login(username, password)
            smtp.send_message(message)
    else:
        with smtplib.SMTP(host, port, timeout=30) as smtp:
            smtp.ehlo()
            if smtp.has_extn("starttls"):
                smtp.starttls()
                smtp.ehlo()
            smtp.login(username, password)
            smtp.send_message(message)
    print(f"Email sent to {recipient}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Email the LeetCode daily challenge")
    parser.add_argument("--dry-run", action="store_true", help="Print the message without sending it")
    args = parser.parse_args()

    now = datetime.now(IST)
    daily = fetch_daily()
    subject, body = build_message(now.date(), daily["link"])
    print(subject)
    print(body)
    print(f"Challenge: {daily.get('question', {}).get('title', '')} ({daily.get('question', {}).get('difficulty', '')})")
    if args.dry_run:
        print("Dry run: not sent.")
        return 0
    send_email(subject, body)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
