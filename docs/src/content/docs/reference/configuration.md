---
title: Configuration
description: Every environment variable Lexi4 and Claude Code read.
---

Lexi4 reads `.env` from the directory you run it in. Variables already set in the environment take precedence
over `.env`.

## Required

| Variable | Description |
| --- | --- |
| `LEXI_EMAIL` | Gmail address to log in to SMTP with and send from. |
| `LEXI_EMAIL_APP_PASSWORD` | Its [app password](../../guides/gmail/). Spaces are ignored. |

## Optional: Lexi4

| Variable | Default | Description |
| --- | --- | --- |
| `LEXI_DB_PATH` | `data/lexi.db` | SQLite database file. Its parent directory is created if needed. |
| `LEXI_CLAUDE_PATH` | `claude` | Claude Code executable. Use a full path for cron, launchd, and systemd. |
| `LEXI_SMTP_HOST` | `smtp.gmail.com` | SMTP server. Must support implicit SSL. |
| `LEXI_SMTP_PORT` | `465` | SMTP SSL port. |

## Optional: passed through to Claude Code

Lexi4 doesn't read these itself. They're inherited by every `claude` process it starts.

| Variable | Description |
| --- | --- |
| `ANTHROPIC_API_KEY` | Bill generations to an Anthropic Console API key instead of a subscription login. See [Using an API key](../../guides/api-key/). |
| `CLAUDE_CODE_OAUTH_TOKEN` | Long-lived subscription token from `claude setup-token`, for servers and scheduled jobs. |
| `ANTHROPIC_MODEL` | Model alias or ID for all generations, e.g. `sonnet` or `opus`. |

## Example

```bash
LEXI_EMAIL=you@gmail.com
LEXI_EMAIL_APP_PASSWORD=abcd efgh ijkl mnop

LEXI_CLAUDE_PATH=/Users/you/.local/bin/claude
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=sonnet
```

## Fixed values

These are constants in the code:

| Value | Where | Meaning |
| --- | --- | --- |
| 10 | `newsletter_writer.UPCOMING_DAYS_TO_PREPARE` | Lessons written ahead per subscription per run. |
| 20 minutes | `claude_code.CLAUDE_TIMEOUT_SECONDS` | Timeout for one Claude Code call. |
| 3005 | `cli.DEFAULT_PORT` | Default `serve` port. |
| 09:00 | `database.DEFAULT_REMINDER_TIME` | Stored on new subscriptions; the actual send time is set by your scheduler. |
