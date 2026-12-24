# LeetCode Daily Email

Emails you one message every day at **6:00 AM IST**:

```text
Leetcode of the Day(24/12/26) #1:
https://leetcode.com/problems/...
```

Runs on GitHub Actions. No laptop needed. Uses Gmail SMTP, so no paid API.

## 1. Push to GitHub

Create a new repo, for example `leetcode-daily-email`, then:

```bash
git init
git add .
git commit -m "chore: add LeetCode daily email bot"
git branch -M main
git remote add origin https://github.com/<your-username>/leetcode-daily-email.git
git push -u origin main
```

## 2. Create a Gmail App Password

1. Google Account → **Security**.
2. Turn on **2-Step Verification** if it is not already on.
3. Search **App passwords**.
4. Create one named `leetcode-daily`.
5. Copy the 16-character password.

Use this as `SMTP_PASSWORD`. Do not use your normal Gmail password.

## 3. Add GitHub secrets

Repo → **Settings → Secrets and variables → Actions → Secrets**.

```text
SMTP_USER      = your-gmail-address@gmail.com
SMTP_PASSWORD  = your 16-character Gmail App Password
EMAIL_TO       = where to receive the message
EMAIL_FROM     = your-gmail-address@gmail.com
```

If `EMAIL_TO` is blank, it sends to `SMTP_USER`.

## 4. Add GitHub variables

Repo → **Settings → Secrets and variables → Actions → Variables**.

```text
COUNT_START_DATE   = 2026-12-02
COUNT_START_NUMBER = 59
```

Those values match the screenshot series. Use today’s date and `1` to start fresh.

Optional for non-Gmail SMTP:

```text
SMTP_HOST = smtp.yourprovider.com
SMTP_PORT = 465
```

## 5. Test

Open **Actions → LeetCode Daily Email → Run workflow**.

- `dry_run: true` → prints the message only.
- `dry_run: false` → sends the email.

The schedule is `cron: "30 0 * * *"` — 00:30 UTC, which is **6:00 AM IST**.

## Local test

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# fill in .env

python send_daily.py --dry-run
python send_daily.py
```

## Notes

- LeetCode is fetched from its public GraphQL endpoint; no LeetCode API key is needed.
- Gmail free accounts can send plenty for one message per day.
- If Gmail rejects the login, create a new App Password and update `SMTP_PASSWORD`.
- If the email lands in spam, mark it as “Not spam” and create a filter.
