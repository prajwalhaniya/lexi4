---
title: Claude Code CLI
description: How Lexi4 uses the claude CLI, how to log in, and how to run it unattended.
---

Lexi4 writes every syllabus and lesson by running the [Claude Code](https://claude.com/claude-code) CLI in
headless ("print") mode. It doesn't need an Anthropic SDK or API key of its own; whatever `claude` is logged in
as is what Lexi4 uses.

## Install

Follow the installer for your platform at [claude.com/claude-code](https://claude.com/claude-code), or use npm:

```bash
npm install -g @anthropic-ai/claude-code
claude --version
```

## Authenticate

Pick one of these:

| Method | Best for | How |
| --- | --- | --- |
| **Subscription login** | Your own laptop or desktop | `claude auth login` (or start `claude` and follow the prompt) |
| **Long-lived subscription token** | Servers, cron, Docker | `claude setup-token`, then put the token in `.env` as `CLAUDE_CODE_OAUTH_TOKEN=...` |
| **API key** | Pay-as-you-go billing through the Anthropic Console | `ANTHROPIC_API_KEY=...` in `.env`; see [Using an API key](../../guides/api-key/) |

Check which one is active:

```bash
claude auth status
```

Lexi4 loads `.env` into its own environment before it runs `claude`, so `CLAUDE_CODE_OAUTH_TOKEN` or
`ANTHROPIC_API_KEY` set in `.env` reach Claude Code without being exported in your shell.

## What Lexi4 runs

For a **lesson**:

```bash
claude --print \
    --output-format json \
    --tools "" \
    --no-session-persistence \
    --system-prompt "<lesson-writer instructions>" \
    < prompt
```

For a **syllabus**, the same command plus `--json-schema '<syllabus schema>'`. Claude Code then returns
JSON validated against the schema, and Lexi4 reads it from the response's `structured_output` field.

| Flag | Why |
| --- | --- |
| `--print` / `--output-format json` | Non-interactive; returns one JSON object Lexi4 can parse. |
| `--tools ""` | Writing a lesson needs no tools, so Claude can't read files or run commands. |
| `--no-session-persistence` | Keeps thousands of one-off generations out of your `claude --resume` list. |
| `--system-prompt` | Replaces Claude Code's default coding-agent prompt with a curriculum designer or lesson writer prompt. |
| `--json-schema` | Forces the syllabus into the months → weeks → days shape. |

The prompt goes in through stdin. The process runs in the system temp directory, so this repository's
`CLAUDE.md` and project skills don't affect the output. Each call times out after **20 minutes**.

## Choosing a model

Claude Code reads `ANTHROPIC_MODEL` from the environment. Add it to `.env` to pin a model for everything Lexi4
writes, for example:

```bash
ANTHROPIC_MODEL=sonnet
```

Leave it unset to use Claude Code's default model.

## Running unattended (cron, systemd, launchd)

Scheduled jobs run with a minimal `PATH` and sometimes without access to your login keychain. Two settings
make them reliable:

1. **Point Lexi4 at the binary.** Find it with `which claude`, then set the full path in `.env`:

    ```bash
    LEXI_CLAUDE_PATH=/Users/you/.local/bin/claude
    ```

    If you installed through nvm, the path looks like `~/.nvm/versions/node/v22.x/bin/claude`. That binary is
    a Node script, so the matching `node` must also be on the job's `PATH`. The native installer avoids this.

2. **Use a token instead of the interactive login.** Either `CLAUDE_CODE_OAUTH_TOKEN` from
   `claude setup-token` (uses your subscription) or `ANTHROPIC_API_KEY` (uses Console credits), set in `.env`.

Test it the way cron will run it:

```bash
env -i HOME="$HOME" /bin/sh -c 'cd /path/to/lexi4 && .venv/bin/python -m lexi4 generate-content --skill-id 1'
```

## Usage and cost

Each subscription costs **one** large generation for the syllabus, then **one** generation per day for lessons.
With 10 active learners that's about 10 lesson generations a day. On a subscription these count toward your
plan's usage limits; with an API key they're billed per token.

`generate-content` writes up to 10 lessons per subscription in one run. If you hit rate limits, run it for one
subscription at a time with `--skill-id`, or rely on `issue-newsletters`, which writes each missing lesson just
before it is sent.
