# Lexi4

Self-hosted daily learning newsletters. Claude Code writes a syllabus for a skill and one blog-style lesson per day;
Lexi4 emails a lesson every day through your Gmail account.

**Full documentation:** https://prajwalhaniya.github.io/lexi4/ (source in [`docs/`](docs/)). It covers
installation, using a Claude subscription or an Anthropic API key, scheduling, self-hosting, and the API reference.

## Setup

Requirements: Python 3.11+, and [Claude Code](https://claude.com/claude-code) installed and logged in (`claude` on your PATH).

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

Fill `.env` with the Gmail address to send from and a
[Google app password](https://myaccount.google.com/apppasswords):

```
LEXI_EMAIL=you@gmail.com
LEXI_EMAIL_APP_PASSWORD=abcd efgh ijkl mnop
```

Optional: `LEXI_DB_PATH` (default `data/lexi.db`), `LEXI_SMTP_HOST` / `LEXI_SMTP_PORT` (default Gmail SSL),
`LEXI_CLAUDE_PATH` (full path to `claude`; needed under cron, which has a minimal PATH; find it with `which claude`).

## Writing syllabi with Claude Code

**Interactively** (review the plan before anything is sent): open Claude Code in this repo and ask
"create a Lexi4 syllabus for Fundamentals of investing in gold for you@example.com, 30 days, 1 hour a day".
The project skill `.claude/skills/lexi-syllabus` writes the syllabus to `syllabi/`, validates it, shows you an
outline, and imports it once you confirm.

**Manually**, with a syllabus JSON you wrote yourself:

```bash
.venv/bin/python -m lexi4 syllabus-schema            # the format the file must follow
.venv/bin/python -m lexi4 import-syllabus --email you@example.com --skill "Gold investing" --hours 1 --file syllabi/gold.json
```

**Automatically**, where Lexi4 runs `claude -p` itself:

```bash
.venv/bin/python -m lexi4 onboard --email you@example.com --skill "Gold investing" --days 30 --hours 1
```

Each of these sends day 1 right away and writes the next 10 days of lessons ahead of time.

## Daily sending

```bash
.venv/bin/python -m lexi4 issue-newsletters
```

Sends the next lesson to every active subscription. A missing lesson is written on the spot. Schedule it with cron:

```
0 9 * * * cd /path/to/lexi4 && .venv/bin/python -m lexi4 issue-newsletters >> data/lexi4.log 2>&1
```

## Other commands

```bash
.venv/bin/python -m lexi4 list                         # subscriptions and progress (days sent / total)
.venv/bin/python -m lexi4 stop 12                      # stop sending subscription 12
.venv/bin/python -m lexi4 generate-content [--skill-id 12]   # write the next 10 lessons ahead of time
.venv/bin/python -m lexi4 serve [--host 0.0.0.0] [--port 3005]
```

## HTTP API

`serve` listens on `127.0.0.1:3005` by default. There is no auth, so put it behind your own network or proxy
before binding to `0.0.0.0`. Interactive docs are at `/docs`.

| Method | Path | Body |
| --- | --- | --- |
| GET | `/health` | |
| POST | `/api/lexi4/subscribe` | `{"userEmail": "name_email:you@example.com", "role": "<skill>", "days": 30, "hours": 2}`; onboarding runs in the background |
| POST | `/onboard-user` | `{"user_email": "you@example.com", "skill": "<skill>", "days": 20, "hours": 1}` |
| POST | `/issue-newsletters` | |
| POST | `/generate-next-10-days` | optional `{"skill_id": 12}` |
| GET | `/skills` | |
| POST | `/skills/{skill_id}/stop` | |

## Tests

```bash
.venv/bin/python -m pytest
```

## Docs site

```bash
cd docs
npm install
npm run dev        # http://localhost:4321
```

`.github/workflows/docs.yml` deploys `docs/` to GitHub Pages on every push to `main` that touches it.
Enable it once under **Settings → Pages → Build and deployment → Source: GitHub Actions**.
