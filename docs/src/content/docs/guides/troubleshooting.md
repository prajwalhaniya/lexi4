---
title: Troubleshooting
description: Common errors and how to fix them.
---

## `Claude Code CLI not found at 'claude'`

The `claude` binary isn't on the `PATH` of the process running Lexi4. This is common under cron, launchd, and
systemd. Set the full path in `.env`:

```bash
LEXI_CLAUDE_PATH=/full/path/from/which/claude
```

## `Claude Code exited with code 1: ... not logged in` / `Invalid API key`

Run `claude auth status` **as the same user** that runs Lexi4. If it isn't authenticated, either:

- run `claude auth login` as that user, or
- put `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`) or `ANTHROPIC_API_KEY` in `.env`.

On macOS, cron jobs may not be able to read the login keychain where the subscription login is stored. Use a
token in `.env`, or schedule with launchd instead (see [Daily sending](../../guides/daily-sending/)).

## `env: node: No such file or directory`

Claude Code was installed through npm/nvm and the scheduled job can't find `node`. Either install Claude Code
with the native installer, or add Node's directory to the job's `PATH`, for example in the crontab:

```cron
PATH=/Users/you/.nvm/versions/node/v22.22.0/bin:/usr/bin:/bin
```

## `Set LEXI_EMAIL and LEXI_EMAIL_APP_PASSWORD in .env`

Lexi4 couldn't find the variables. Check that `.env` is in the directory you run the command from (the
repository root), and that the names are spelled exactly as shown.

## `smtplib.SMTPAuthenticationError: (535, ... Username and Password not accepted)`

- Use an [app password](../../guides/gmail/), not your normal Google password.
- Make sure 2-Step Verification is still on. Turning it off revokes all app passwords.
- Make sure `LEXI_EMAIL` is the same account that created the app password.

## Syllabus import fails with a validation error

The JSON doesn't match the [syllabus format](../../reference/syllabus-format/). The error names the field, for
example `months.0.weeks.1.daily_plan.3.task Field required`. Fix that field and run the import again.
A failed import doesn't write anything to the database.

## `AlreadyOnboarded` / HTTP 409

That email already has a syllabus for that exact skill name. See
[One syllabus per learner and skill](../../guides/writing-syllabi/#one-syllabus-per-learner-and-skill).

## Lessons come out as raw HTML or with code fences in the email

Lexi4 strips a surrounding Markdown code fence from Claude's output. If a lesson still looks wrong, clear it so
it gets written again on the next run:

```bash
sqlite3 data/lexi.db "UPDATE daily_tasks SET newsletter = NULL WHERE id = <task id>"
```

## Someone received two lessons in one day

`issue-newsletters` ran twice. Check your scheduler for duplicate entries, for example both a cron line and a
launchd job.

## Something else

Every command logs to stderr with timestamps. Run the failing command by hand from the repository root to see
the full traceback, and [open an issue](https://github.com/prajwalhaniya/lexi4/issues) if it looks like a bug.
