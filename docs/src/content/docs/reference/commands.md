---
title: All commands
description: Every Lexi4 command in one place, grouped by what you want to do.
---

Every command on one page. Run them from the repository root. The examples shorten
`.venv/bin/python -m lexi4` to `lexi4`, and `12` stands for a skill ID from `lexi4 list`.

```bash
alias lexi4='.venv/bin/python -m lexi4'
```

## At a glance

```bash
# Start a course
lexi4 onboard --email you@example.com --skill "Gold investing" --days 30 --hours 1
lexi4 import-syllabus --email you@example.com --skill "Gold investing" --file syllabi/gold.json
lexi4 syllabus-schema > syllabus-schema.json

# Write lessons ahead of time
lexi4 generate-content                 # next 10 unwritten lessons, every active course
lexi4 generate-content --skill-id 12   # next 10 unwritten lessons, one course

# Send lessons
lexi4 issue-newsletters                # next lesson to every active course
lexi4 send-next 12                     # next lesson to one course, right now

# Manage courses
lexi4 list                             # skill IDs, status, days sent / total
lexi4 stop 12                          # stop sending; data is kept

# Run the HTTP API
lexi4 serve --host 127.0.0.1 --port 3005
```

Add `--help` to any command for its built-in help.

## Start a course

| Command | What it does |
| --- | --- |
| `lexi4 onboard --email … --skill … [--days 90] [--hours 1] [--user-id …]` | Claude writes the syllabus, day 1 is sent, days 2–11 are written ahead. |
| `lexi4 import-syllabus --email … --skill … --file … [--hours 1] [--user-id …]` | Same, using a syllabus JSON file you reviewed. |
| `lexi4 syllabus-schema` | Prints the JSON Schema a syllabus file must follow. |

To draft and review a syllabus with Claude first, open Claude Code in the repository and ask:
*"Create a Lexi4 syllabus for SQL for you@example.com, 30 days"*. See [Writing syllabi](../../guides/writing-syllabi/).

## Write lessons

| Command | What it does |
| --- | --- |
| `lexi4 generate-content` | Writes the next 10 unwritten lessons for every active course. |
| `lexi4 generate-content --skill-id 12` | Writes the next 10 unwritten lessons for one course. Run it again for the 10 after that. |

Lessons that are already written are skipped, so rerunning is safe. Writing never sends email, and sending
writes any missing lesson itself, so this step is optional.

## Send lessons

| Command | What it does |
| --- | --- |
| `lexi4 issue-newsletters` | Sends the next lesson to every active course. Schedule it once a day. |
| `lexi4 send-next 12` | Sends the next lesson of one course immediately, even if it's stopped. |

Both send one more day each time they run. Scheduling is covered in [Daily sending](../../guides/daily-sending/).

## Manage courses

| Command | What it does |
| --- | --- |
| `lexi4 list` | Lists every course: skill ID, status, days sent / total, email, skill. |
| `lexi4 stop 12` | Stops sending a course. Its syllabus and lessons are kept. |

There are no commands for the following tasks. Run them directly against the database:

```bash
# Resume a stopped course
sqlite3 data/lexi.db "UPDATE skills SET stop_sending = 0 WHERE id = 12;"

# Resend day 3 on the next send
sqlite3 data/lexi.db "UPDATE daily_tasks SET completed = 0 WHERE skill_id = 12 AND day = 3;"

# Have Claude rewrite day 4
sqlite3 data/lexi.db "UPDATE daily_tasks SET newsletter = NULL WHERE skill_id = 12 AND day = 4;"

# Delete a course completely
sqlite3 data/lexi.db "DELETE FROM daily_tasks WHERE skill_id = 12; DELETE FROM skills WHERE id = 12;"
```

More queries are in the [database reference](../../reference/database/).

## HTTP API equivalents

Start the API with `lexi4 serve`. Every endpoint is listed in the [HTTP API reference](../../reference/http-api/).

| Command | HTTP equivalent |
| --- | --- |
| `onboard` | `POST /onboard-user` (waits) or `POST /api/lexi4/subscribe` (background) |
| `generate-content` | `POST /generate-next-10-days` |
| `generate-content --skill-id 12` | `POST /generate-next-10-days` with `{"skill_id": 12}` |
| `issue-newsletters` | `POST /issue-newsletters` |
| `list` | `GET /skills` |
| `stop 12` | `POST /skills/12/stop` |
| `import-syllabus`, `syllabus-schema`, `send-next` | CLI only |

```bash
curl -X POST http://127.0.0.1:3005/issue-newsletters
curl -X POST http://127.0.0.1:3005/generate-next-10-days -H 'Content-Type: application/json' -d '{"skill_id": 12}'
curl http://127.0.0.1:3005/skills
curl -X POST http://127.0.0.1:3005/skills/12/stop
```

## Development

```bash
.venv/bin/python -m pytest              # run the tests (offline)
cd docs && npm install && npm run dev   # docs site at http://localhost:4321
```
