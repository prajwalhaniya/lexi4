---
title: Installation
description: Clone Lexi4, install it, and configure email and Claude Code.
---

## Requirements

| Tool | Why | Check |
| --- | --- | --- |
| Python 3.11 or newer | Runs Lexi4 | `python3 --version` |
| Git | Clones the repository | `git --version` |
| Claude Code CLI | Writes syllabi and lessons | `claude --version` |
| A Gmail account with 2-Step Verification | Sends the emails | |

You don't need Node.js to run Lexi4. Claude Code's native installer doesn't need it either; only the npm install method does.

## 1. Clone the repository

```bash
git clone https://github.com/prajwalhaniya/lexi4.git
cd lexi4
```

Or with SSH:

```bash
git clone git@github.com:prajwalhaniya/lexi4.git
cd lexi4
```

## 2. Create a virtual environment and install dependencies

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Every command in these docs uses `.venv/bin/python` explicitly, so you don't need to activate the environment.
If you prefer to activate it (`source .venv/bin/activate`), you can drop the `.venv/bin/` prefix.

## 3. Install and authenticate Claude Code

Install Claude Code using the instructions at [claude.com/claude-code](https://claude.com/claude-code). For example:

```bash
npm install -g @anthropic-ai/claude-code
```

Then choose **one** way to authenticate it:

- **Subscription login** (Claude Pro/Max/Team/Enterprise): run `claude` once and follow the login prompt.
  See [Claude Code CLI](../../guides/claude-code-cli/).
- **API key** (pay per token through the Anthropic Console): put `ANTHROPIC_API_KEY` in `.env`.
  See [Using an API key](../../guides/api-key/).

## 4. Configure `.env`

```bash
cp .env.example .env
```

Edit `.env`:

```bash
LEXI_EMAIL=you@gmail.com
LEXI_EMAIL_APP_PASSWORD=abcd efgh ijkl mnop
```

Getting an app password takes about a minute; see [Gmail setup](../../guides/gmail/). Every supported variable is
listed in [Configuration](../../reference/configuration/).

:::caution
`.env` holds your secrets. It is already in `.gitignore`, so don't force-add it.
:::

## 5. Verify

```bash
.venv/bin/python -m pytest          # runs offline; no email or Claude calls
.venv/bin/python -m lexi4 list      # creates data/lexi.db; prints nothing on a fresh install
claude -p "Say hi" --output-format json --tools ""   # confirms Claude Code is authenticated
```

Next: [Quick start](../../getting-started/quick-start/).

## Updating

```bash
git pull
.venv/bin/pip install -r requirements.txt
```

The database schema is created with `CREATE TABLE IF NOT EXISTS`, so updating never touches existing data.
