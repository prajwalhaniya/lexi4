---
title: CLI
description: Every lexi4 command and option.
---

Run from the repository root:

```bash
.venv/bin/python -m lexi4 <command> [options]
```

Every command loads `.env` from the current directory and creates the database if it doesn't exist.
Run `.venv/bin/python -m lexi4 <command> --help` for built-in help.

## `onboard`

Writes a syllabus with Claude Code, sends day 1, and writes days 2–11 ahead of time.

```bash
lexi4 onboard --email you@example.com --skill "Gold investing" [--days 90] [--hours 1] [--user-id you]
```

| Option | Default | Description |
| --- | --- | --- |
| `--email` | required | Learner's email address. |
| `--skill` | required | What to learn. Together with the email, this identifies the subscription. |
| `--days` | `90` | Length of the syllabus. |
| `--hours` | `1` | Study hours per day; tasks are sized to fit. |
| `--user-id` | part of email before `@` | Stored as the subscriber name. |

## `import-syllabus`

Like `onboard`, but reads the syllabus from a JSON file instead of generating it.

```bash
lexi4 import-syllabus --email you@example.com --skill "Gold investing" --file syllabi/gold.json [--hours 1] [--user-id you]
```

| Option | Description |
| --- | --- |
| `--file` | Path to a JSON file in the [syllabus format](../../reference/syllabus-format/). Required. |
| `--email`, `--skill`, `--hours`, `--user-id` | Same as `onboard`. There's no `--days`; the file decides. |

## `syllabus-schema`

Prints the JSON Schema that syllabus files must follow.

```bash
lexi4 syllabus-schema
```

## `generate-content`

Writes the next 10 unwritten lessons for each active subscription, or for one subscription.

```bash
lexi4 generate-content [--skill-id 12]
```

## `issue-newsletters`

Sends the next lesson to every active subscription, writing it first if needed. Run it once a day.

```bash
lexi4 issue-newsletters
```

Prints `Issued N newsletters.`

## `send-next`

Sends the next lesson of one subscription right now, writing it first if needed. Other subscriptions are
untouched. Find the skill ID with `lexi4 list`.

```bash
lexi4 send-next 12
```

Each run sends one more day, so running it twice sends two lessons. It also works on a stopped subscription.

## `list`

```bash
lexi4 list
```

```
   1  active    12/30  you@example.com  Gold investing
   2  stopped   40/40  friend@example.com  Public speaking
```

Columns: skill ID, status, days sent / total, email, skill.

## `stop`

Stops sending a subscription. Its data is kept.

```bash
lexi4 stop 12
```

## `serve`

Runs the [HTTP API](../../reference/http-api/).

```bash
lexi4 serve [--host 127.0.0.1] [--port 3005]
```
