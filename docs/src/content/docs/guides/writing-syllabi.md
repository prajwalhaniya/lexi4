---
title: Writing syllabi
description: Three ways to create a syllabus, from fully automatic to reviewed by hand in Claude Code.
---

Every course starts with a syllabus: one row per day, each with a topic and a concrete task. You can create one
in three ways:

| Way | Review before sending? | Command |
| --- | --- | --- |
| [Interactive with Claude Code](#interactive-with-claude-code-recommended) | Yes | Ask Claude Code in this repo |
| [Import a JSON file](#import-a-json-file) | Yes | `lexi4 import-syllabus` |
| [Fully automatic](#fully-automatic) | No | `lexi4 onboard` or `POST /onboard-user` |

All three finish the same way: day 1 is sent right away and days 2–11 are written ahead of time.

## Interactive with Claude Code (recommended)

The repository includes a Claude Code project skill, `.claude/skills/lexi-syllabus`. Open Claude Code in the
repository and describe the course:

```bash
cd lexi4
claude
```

```
> Create a Lexi4 syllabus for "Fundamentals of investing in gold" for you@example.com, 30 days, 1 hour a day
```

Claude Code will:

1. Ask for anything you left out (email, skill, days, hours).
2. Get the exact format from `lexi4 syllabus-schema`.
3. Write the plan to `syllabi/<skill>.json`.
4. Validate the file and check that it has the number of days you asked for.
5. Show you an outline of the months and their goals, and **wait for your confirmation**.
6. Run `lexi4 import-syllabus`, which sends day 1.

Before you confirm, you can ask for changes in plain English, for example "make week 2 more hands-on" or
"add a day on tax rules". You can also open the JSON file and edit it yourself.

Because this runs in your interactive Claude Code session, it uses whatever account Claude Code is logged in
with, just like Lexi4's own generations.

## Import a JSON file

Write the syllabus however you like (by hand, with Claude.ai, or with a script), as long as it matches the
[syllabus format](../../reference/syllabus-format/):

```bash
.venv/bin/python -m lexi4 syllabus-schema > syllabi/schema.json   # the format, as JSON Schema
.venv/bin/python -m lexi4 import-syllabus \
    --email you@example.com \
    --skill "Fundamentals of investing in gold" \
    --hours 1 \
    --file syllabi/gold.json
```

The file is validated **before** anything is written to the database. If it's malformed, you get a validation
error that points to the bad field, and nothing is created.

Files in `syllabi/` are gitignored, so personal course plans don't end up in your repository.

## Fully automatic

Lexi4 runs Claude Code itself with the syllabus JSON schema enforced:

```bash
.venv/bin/python -m lexi4 onboard --email you@example.com --skill "Kubernetes basics" --days 60 --hours 2
```

Or over HTTP:

```bash
curl -X POST http://127.0.0.1:3005/onboard-user \
    -H 'Content-Type: application/json' \
    -d '{"user_email": "you@example.com", "skill": "Kubernetes basics", "days": 60, "hours": 2}'
```

The HTTP request stays open until the syllabus is written and day 1 is sent, which can take a few minutes.
`POST /api/lexi4/subscribe` does the same work in the background and returns immediately.

## One syllabus per learner and skill

A learner can have only one syllabus per skill. Onboarding the same email and skill again is refused with
`AlreadyOnboarded` (HTTP `409`). To restart a course, stop the old subscription and use a slightly different
skill name, or delete its rows from the database (see [Database](../../reference/database/)).

## Tips for good syllabi

- **Be specific about the skill.** "Python for data analysis with pandas" gets a more focused plan than "Python".
- **Match hours to reality.** Tasks are sized to `--hours`; a 1-hour plan and a 3-hour plan for the same skill
  look quite different.
- **Shorter courses work better.** 30–60 days keeps each lesson substantial. You can always onboard a follow-up skill.
