---
title: Introduction
description: What Lexi4 does and how the pieces fit together.
---

Lexi4 turns "I want to learn X" into a daily email course:

1. **Syllabus**: Claude Code writes a day-by-day roadmap for the skill, grouped into months and weeks.
   Each day has a topic and a concrete task sized to your daily study hours.
2. **Lessons**: for each day, Claude Code writes a detailed, beginner-friendly HTML lesson about that day's task.
3. **Delivery**: once a day, Lexi4 emails each active learner their next lesson through Gmail SMTP and marks
   that day as sent.

Lexi4 is built for **self-hosting**: one person or a small group running it on their own machine or server.
It has no login and no accounts. Anyone who can reach the HTTP API can use it, so keep the API private
(see [Self-hosting](../../guides/self-hosting/)).

## How it works

```
            ┌──────────────────────────┐
 you ─────▶ │  lexi4 CLI / HTTP API    │
            └────────────┬─────────────┘
                         │
       ┌─────────────────┼──────────────────────┐
       ▼                 ▼                      ▼
 claude -p           data/lexi.db          Gmail SMTP
 (syllabus +         (subscriptions,       (one lesson per
  lessons)            days, lessons)        learner per day)
```

- **Claude Code CLI**: Lexi4 never calls the Anthropic API directly. It runs `claude --print` as a subprocess,
  so Claude Code's own authentication applies: either your Claude.ai login or an `ANTHROPIC_API_KEY`.
  See [Claude Code CLI](../../guides/claude-code-cli/) and [Using an API key](../../guides/api-key/).
- **SQLite**: the database is one file, `data/lexi.db` by default.
- **Gmail**: lessons are sent with `smtplib` over SSL using an
  [app password](../../guides/gmail/).

## Terminology

| Term | Meaning |
| --- | --- |
| **Subscription** (also "skill" in the API) | One learner + one skill. A learner can have several. Stored in the `skills` table; its `id` is the **skill ID** used by `stop`, `--skill-id`, and `/skills/{skill_id}`. |
| **Syllabus** | The day-by-day plan for a subscription. Each day is a row in `daily_tasks`. |
| **Lesson / newsletter** | The HTML email body for one day, stored on that day's row once it has been written. |
| **Onboarding** | Creating the subscription, saving its syllabus, sending day 1, and writing the next 10 lessons ahead of time. |

## Lesson lifecycle

1. A syllabus day starts out **pending**, with no lesson written yet.
2. `generate-content` writes lessons ahead of time, up to 10 days per subscription per run.
   If a lesson is still missing when its day comes up, `issue-newsletters` writes it just before sending.
3. Once the email has been sent, the day is marked **completed**.
4. When every day is completed, the subscription stops receiving emails. `list` shows it as e.g. `30/30`.
