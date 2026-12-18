---
title: Self-hosting
description: Run the Lexi4 HTTP API on a server, keep it private, and back up your data.
---

The CLI is all you need for a personal setup. Run the HTTP API when you want other people or tools to subscribe,
for example from a landing page form.

## Start the server

```bash
.venv/bin/python -m lexi4 serve                     # http://127.0.0.1:3005
.venv/bin/python -m lexi4 serve --host 0.0.0.0 --port 8080
```

Interactive API docs (Swagger UI) are at `http://127.0.0.1:3005/docs`. Every endpoint is described in the
[HTTP API reference](../../reference/http-api/).

:::danger[There is no authentication]
Anyone who can reach the server can subscribe any address, start Claude Code generations (which use your
subscription or API credits), and send email from your Gmail account. Keep the default `127.0.0.1` binding and
put a reverse proxy with authentication in front if the API must be public.
:::

## Run it as a service (systemd)

```bash
sudo useradd --system --home /opt/lexi4 lexi4
sudo git clone https://github.com/prajwalhaniya/lexi4.git /opt/lexi4
cd /opt/lexi4
sudo python3 -m venv .venv && sudo .venv/bin/pip install -r requirements.txt
sudo cp .env.example .env && sudo nano .env      # email, app password, ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN, LEXI_CLAUDE_PATH
sudo chown -R lexi4: /opt/lexi4 && sudo chmod 600 /opt/lexi4/.env
```

`/etc/systemd/system/lexi4.service`:

```ini
[Unit]
Description=Lexi4 API
After=network-online.target

[Service]
User=lexi4
WorkingDirectory=/opt/lexi4
ExecStart=/opt/lexi4/.venv/bin/python -m lexi4 serve --port 3005
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now lexi4
```

Claude Code also has to be installed and usable by the `lexi4` user. Use `ANTHROPIC_API_KEY` or
`CLAUDE_CODE_OAUTH_TOKEN` in `.env`, because a system user can't do an interactive login.

## Put it behind a reverse proxy

A minimal Caddy example that adds basic auth and HTTPS:

```caddy
lexi.example.com {
    basicauth {
        admin <hash from `caddy hash-password`>
    }
    reverse_proxy 127.0.0.1:3005
}
```

To expose only the subscribe form publicly and keep everything else private:

```caddy
lexi.example.com {
    handle /api/lexi4/subscribe {
        reverse_proxy 127.0.0.1:3005
    }
    respond 404
}
```

Even with only that route exposed, anyone can still trigger syllabus generations, so add rate limiting at the
proxy or a CAPTCHA on your form.

## Back up your data

Everything lives in `data/lexi.db`. Use SQLite's online backup, which is safe while the server is running:

```bash
sqlite3 data/lexi.db ".backup 'data/lexi-$(date +%F).db'"
```

## Moving to a new machine

Copy `data/lexi.db` and `.env`, clone the repository, and follow [Installation](../../getting-started/installation/).
Progress continues where it left off.
