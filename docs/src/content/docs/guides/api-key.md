---
title: Using an API key
description: Run Lexi4 with an Anthropic API key instead of a Claude subscription login.
---

If you'd rather pay per token through the [Anthropic Console](https://console.anthropic.com) than use a Claude
subscription, give Claude Code an API key. Lexi4 itself doesn't change: it still runs the `claude` CLI, and
Claude Code authenticates with the key.

:::note
You still need the Claude Code CLI installed. The API key replaces the **login**, not the CLI.
:::

## 1. Create a key

1. Sign in at [console.anthropic.com](https://console.anthropic.com).
2. Add credits under **Billing**.
3. Under **API keys**, create a key. You can scope it to a workspace with a spending limit, which is a good
   idea for a self-hosted job.
4. Copy the key. It starts with `sk-ant-`.

## 2. Add it to `.env`

```bash
LEXI_EMAIL=you@gmail.com
LEXI_EMAIL_APP_PASSWORD=abcd efgh ijkl mnop
ANTHROPIC_API_KEY=sk-ant-...
```

Lexi4 loads `.env` at startup and passes its variables on to every `claude` process it runs. When
`ANTHROPIC_API_KEY` is set, Claude Code uses it instead of any logged-in subscription.

Optionally pin a model:

```bash
ANTHROPIC_MODEL=sonnet
```

## 3. Verify

```bash
set -a; source .env; set +a
claude -p "Reply with OK" --output-format json --tools "" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['result'], d['total_cost_usd'])"
```

You should see `OK` and a small cost. Then run a real generation:

```bash
.venv/bin/python -m lexi4 onboard --email you@example.com --skill "SQL joins" --days 7 --hours 1
```

## Switching back to your subscription

Remove `ANTHROPIC_API_KEY` from `.env` (and from your shell if you exported it), then check with
`claude auth status`.

## Keeping the key safe

- `.env` is gitignored. Keep it that way.
- On a server, make it readable only by the account that runs Lexi4: `chmod 600 .env`.
- Set a spending limit on the Console workspace the key belongs to.
- If a key leaks, revoke it in the Console and create a new one.
