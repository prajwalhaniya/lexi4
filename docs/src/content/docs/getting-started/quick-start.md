---
title: Quick start
description: Get your first lesson in your inbox in about five minutes.
---

This guide assumes you've finished [Installation](../../getting-started/installation/).

## 1. Onboard yourself

```bash
.venv/bin/python -m lexi4 onboard \
    --email you@example.com \
    --skill "Fundamentals of investing in gold" \
    --days 30 \
    --hours 1
```

This does the following:

1. Creates a subscription for `you@example.com` + the skill.
2. Runs Claude Code to write a 30-day syllabus. This usually takes one to a few minutes.
3. Writes the day 1 lesson and emails it to you.
4. Writes the lessons for days 2–11 ahead of time.

Logs show each step as it happens. When the command finishes, check your inbox for **"Day 1 - Fundamentals of investing in gold: …"**.

:::tip[Want to review the syllabus first?]
`onboard` sends day 1 straight away. To read and adjust the plan before anything is sent, write it
interactively with Claude Code instead; see [Writing syllabi](../../guides/writing-syllabi/).
:::

## 2. Check progress

```bash
.venv/bin/python -m lexi4 list
```

```
   1  active     1/30  you@example.com  Fundamentals of investing in gold
```

Columns: skill ID, status, days sent / total days, email, skill.

## 3. Send the next day

```bash
.venv/bin/python -m lexi4 issue-newsletters
```

This sends the next lesson to **every** active subscription. Run it once a day; see
[Daily sending](../../guides/daily-sending/) for cron, launchd and systemd setups.

To send the next lesson to just one course right now, use its skill ID:

```bash
.venv/bin/python -m lexi4 send-next 1
```

## 4. Stop a course

```bash
.venv/bin/python -m lexi4 stop 1
```

## What next

- [Writing syllabi](../../guides/writing-syllabi/): three ways to create a syllabus, including reviewing it in Claude Code first.
- [Self-hosting](../../guides/self-hosting/): run the HTTP API so other people can subscribe.
- [All commands](../../reference/commands/): every command on one page.
- [CLI reference](../../reference/cli/).
