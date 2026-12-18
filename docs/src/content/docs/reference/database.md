---
title: Database
description: The SQLite schema and handy queries.
---

Lexi4 stores everything in one SQLite file, `data/lexi.db` by default (see `LEXI_DB_PATH`). Tables are
created on first run with `CREATE TABLE IF NOT EXISTS`. The schema matches earlier Lexi4 versions, so an
existing `lexi.db` can be copied in as-is.

## `skills`: subscriptions

| Column | Type | Description |
| --- | --- | --- |
| `id` | integer PK | The **skill ID** used across the CLI and API. |
| `name` | text | Subscriber name (`--user-id`). |
| `email` | text | Where lessons are sent. |
| `phone` | text | Unused. |
| `skill` | text | What is being learned. |
| `skill_reminder_time` | text | Stored as `09:00`; the actual send time is set by your scheduler. |
| `created_at`, `updated_at` | datetime | |
| `stop_sending` | boolean | `1` after `lexi4 stop`. |

## `daily_tasks`: syllabus days and lessons

| Column | Type | Description |
| --- | --- | --- |
| `id` | integer PK | Task ID. |
| `skill_id` | integer | → `skills.id`. |
| `user_id` | text | Subscriber name at onboarding time. |
| `skill` | text | Copy of the skill name; used in the subject line. |
| `month`, `week`, `day` | integer | Position in the syllabus. |
| `topic`, `task` | text | From the syllabus. |
| `hours` | integer | Study hours per day. |
| `newsletter` | text | The lesson HTML; `NULL` until written. |
| `completed` | boolean | `1` once emailed. |
| `created_at` | timestamp | |

## Handy queries

Open the database:

```bash
sqlite3 data/lexi.db
```

Resume a stopped subscription:

```sql
UPDATE skills SET stop_sending = 0 WHERE id = 7;
```

Resend a day by marking it unsent. It goes out on the next `issue-newsletters` run:

```sql
UPDATE daily_tasks SET completed = 0 WHERE skill_id = 7 AND day = 3;
```

Rewrite a lesson:

```sql
UPDATE daily_tasks SET newsletter = NULL WHERE skill_id = 7 AND day = 4;
```

Delete a subscription completely, for example to onboard the same skill again:

```sql
DELETE FROM daily_tasks WHERE skill_id = 7;
DELETE FROM skills WHERE id = 7;
```

Preview a lesson in your browser:

```bash
sqlite3 data/lexi.db "SELECT newsletter FROM daily_tasks WHERE skill_id = 7 AND day = 1" > /tmp/lesson.html && open /tmp/lesson.html
```
