# Lexi4

**Learn any skill, one email a day.**

Lexi4 is a self-hosted platform that turns any skill into a personalized daily email course. A learner picks a
topic, a duration and how many hours a day they can study. Claude generates a structured month → week → day
curriculum, then writes one in-depth lesson per day, and Lexi4 emails a lesson every morning.

It has run 30 courses totalling about 1,800 lesson days.

📖 **Documentation:** [prajwalhaniya.github.io/lexi4](https://prajwalhaniya.github.io/lexi4/)

## Highlights

- **LLM orchestration with structured output.** Syllabi are generated against a JSON Schema derived from
  Pydantic models, so Claude's output is validated before it reaches the database. Lessons are written in batches
  ahead of time; any that are missing are written just before sending.
- **Consolidated architecture.** I rewrote a three-service Go + Node.js + Python system as one cohesive Python
  package with a CLI and a FastAPI HTTP API, and migrated the existing data with no schema changes.
- **Human-in-the-loop workflow.** A custom Claude Code skill lets you draft, review and edit a syllabus
  interactively before the first lesson goes out.
- **Fault-isolated daily sends.** Each learner is processed independently. One failure is logged and retried
  the next day, and it never blocks anyone else's lesson.
- **Built for operators.** One SQLite file and configuration through environment variables. Works with a Claude
  subscription or an Anthropic API key. Deployment is documented for cron, launchd and systemd.
- **Documented and tested.** Typed, readable code with a pytest suite. An Astro Starlight docs site is deployed
  to GitHub Pages by GitHub Actions.

## How it works

```mermaid
flowchart LR
    U[Learner / operator] -->|CLI or HTTP API| L[Lexi4]
    L -->|"claude -p --json-schema"| S[Syllabus<br/>months → weeks → days]
    L -->|"claude -p"| C[Daily lesson HTML]
    S --> DB[(SQLite)]
    C --> DB
    DB -->|daily scheduler| M[Gmail SMTP]
    M --> I[Learner's inbox]
```

1. **Onboard:** Claude Code writes a day-by-day syllabus sized to the learner's daily hours. Day 1 is sent
   immediately, and the next 10 lessons are written ahead of time.
2. **Every day:** `issue-newsletters` sends each active learner their next lesson and records their progress.
3. **Finish:** when every day has been sent, the course ends. Operators can stop a course at any time.

## Tech stack

| Area | Tools |
| --- | --- |
| Backend | Python 3.11+, FastAPI, Pydantic, Uvicorn |
| AI | Claude via the Claude Code CLI (headless, schema-constrained output) |
| Storage | SQLite |
| Delivery | SMTP (Gmail app passwords) |
| Docs and CI | Astro Starlight, GitHub Actions, GitHub Pages |
| Testing | pytest, FastAPI TestClient |

## Quick start

Requirements: Python 3.11+, and [Claude Code](https://claude.com/claude-code) installed and either logged in or
given an `ANTHROPIC_API_KEY`.

```bash
git clone https://github.com/prajwalhaniya/lexi4.git
cd lexi4
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # add LEXI_EMAIL and LEXI_EMAIL_APP_PASSWORD
```

Start your first course:

```bash
.venv/bin/python -m lexi4 onboard --email you@example.com --skill "Fundamentals of investing in gold" --days 30 --hours 1
```

Then schedule the daily send:

```cron
0 9 * * * cd /path/to/lexi4 && .venv/bin/python -m lexi4 issue-newsletters >> data/lexi4.log 2>&1
```

See the [installation guide](https://prajwalhaniya.github.io/lexi4/getting-started/installation/) for Gmail
setup, [API key usage](https://prajwalhaniya.github.io/lexi4/guides/api-key/), and
[running unattended](https://prajwalhaniya.github.io/lexi4/guides/claude-code-cli/).

## Usage

### Three ways to create a syllabus

| Way | Review first? | How |
| --- | --- | --- |
| Interactive | Yes | Open Claude Code in this repo and ask: *"Create a Lexi4 syllabus for SQL for you@example.com, 30 days"* |
| Import JSON | Yes | `lexi4 import-syllabus --email … --skill … --file syllabi/sql.json` |
| Automatic | No | `lexi4 onboard --email … --skill … --days 30` |

### CLI

Every command, its HTTP equivalent, and common database fixes are on one page: [All commands](https://prajwalhaniya.github.io/lexi4/reference/commands/).

```bash
.venv/bin/python -m lexi4 onboard            # generate a syllabus, send day 1
.venv/bin/python -m lexi4 import-syllabus    # onboard from a reviewed JSON file
.venv/bin/python -m lexi4 issue-newsletters  # send today's lesson to everyone
.venv/bin/python -m lexi4 send-next <skill-id>  # send one course's next lesson now
.venv/bin/python -m lexi4 generate-content   # write upcoming lessons ahead of time
.venv/bin/python -m lexi4 list               # courses and progress
.venv/bin/python -m lexi4 stop <skill-id>    # stop a course
.venv/bin/python -m lexi4 serve              # start the HTTP API on 127.0.0.1:3005
```

### HTTP API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/api/lexi4/subscribe` | Subscribe and onboard in the background |
| `POST` | `/onboard-user` | Onboard and wait for the result |
| `POST` | `/issue-newsletters` | Send today's lessons |
| `POST` | `/generate-next-10-days` | Write upcoming lessons ahead of time |
| `GET` | `/skills` | List courses and progress |
| `POST` | `/skills/{skill_id}/stop` | Stop a course |

Interactive OpenAPI docs are served at `/docs`. The API has no authentication by design (it's for self-hosting), so keep it
on `127.0.0.1` or behind an authenticating reverse proxy. Request and response details are in the
[HTTP API reference](https://prajwalhaniya.github.io/lexi4/reference/http-api/).

## Project structure

```
lexi4/
├── lexi4/
│   ├── cli.py                  # command-line entry point
│   ├── api.py                  # FastAPI app
│   ├── onboarding.py           # subscription → syllabus → first send
│   ├── syllabus.py             # syllabus schema, generation, file import
│   ├── newsletter_writer.py    # lesson generation
│   ├── newsletter_delivery.py  # daily sending
│   ├── claude_code.py          # headless Claude Code wrapper
│   ├── mailer.py               # SMTP + HTML template
│   ├── database.py             # SQLite access
│   ├── models.py               # domain dataclasses
│   └── config.py               # environment configuration
├── tests/                      # pytest suite (runs offline)
├── docs/                       # Astro Starlight documentation site
├── .claude/skills/lexi-syllabus/  # Claude Code skill for interactive syllabi
└── .github/workflows/docs.yml  # docs deployment to GitHub Pages
```

## Development

```bash
.venv/bin/python -m pytest              # tests, no network or email needed

cd docs && npm install && npm run dev   # docs site at http://localhost:4321
```

Pushes to `main` that touch `docs/` deploy the documentation automatically through GitHub Actions.
