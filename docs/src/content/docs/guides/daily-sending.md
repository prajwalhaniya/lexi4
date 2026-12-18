---
title: Daily sending
description: Schedule issue-newsletters with cron, launchd, or systemd.
---

Lexi4 doesn't keep its own timer. Run this once a day with your system's scheduler:

```bash
.venv/bin/python -m lexi4 issue-newsletters
```

For each active subscription, it:

1. Finds the next day that hasn't been sent.
2. Writes the lesson with Claude Code if it doesn't exist yet.
3. Emails it and marks the day as completed.

If one subscription fails (for example, a bad email address or a Claude Code timeout), the error is logged and
the remaining subscriptions are still sent. The failed day stays pending and is retried on the next run.

Optionally, write lessons ahead of time an hour earlier so sending is quick:

```bash
.venv/bin/python -m lexi4 generate-content
```

Before scheduling anything, read [Running unattended](../../guides/claude-code-cli/#running-unattended-cron-systemd-launchd):
scheduled jobs need `LEXI_CLAUDE_PATH` and usually a token-based login.

## cron (Linux and macOS)

`crontab -e`:

```cron
# Write lessons ahead at 08:00, send at 09:00
0 8 * * * cd /path/to/lexi4 && .venv/bin/python -m lexi4 generate-content >> data/lexi4.log 2>&1
0 9 * * * cd /path/to/lexi4 && .venv/bin/python -m lexi4 issue-newsletters >> data/lexi4.log 2>&1
```

## launchd (macOS)

Save as `~/Library/LaunchAgents/com.lexi4.issue-newsletters.plist`, replacing `/path/to/lexi4`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.lexi4.issue-newsletters</string>
    <key>WorkingDirectory</key>
    <string>/path/to/lexi4</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/lexi4/.venv/bin/python</string>
        <string>-m</string>
        <string>lexi4</string>
        <string>issue-newsletters</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>9</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>StandardOutPath</key>
    <string>/path/to/lexi4/data/lexi4.log</string>
    <key>StandardErrorPath</key>
    <string>/path/to/lexi4/data/lexi4.log</string>
</dict>
</plist>
```

```bash
launchctl load ~/Library/LaunchAgents/com.lexi4.issue-newsletters.plist
launchctl start com.lexi4.issue-newsletters   # run once now to test
```

Unlike cron, launchd catches up on a run that was missed while the Mac was asleep.

## systemd timer (Linux)

`/etc/systemd/system/lexi4-issue.service`:

```ini
[Unit]
Description=Send today's Lexi4 lessons

[Service]
Type=oneshot
User=lexi4
WorkingDirectory=/opt/lexi4
ExecStart=/opt/lexi4/.venv/bin/python -m lexi4 issue-newsletters
```

`/etc/systemd/system/lexi4-issue.timer`:

```ini
[Unit]
Description=Send Lexi4 lessons daily

[Timer]
OnCalendar=*-*-* 09:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now lexi4-issue.timer
sudo systemctl start lexi4-issue.service      # run once now to test
journalctl -u lexi4-issue.service -f
```

## Over HTTP

If the [API server](../../guides/self-hosting/) is running, a scheduler can call it instead:

```bash
curl -X POST http://127.0.0.1:3005/issue-newsletters
```

## Don't run it twice a day

Every run sends the **next** day to everyone, so running it twice in one day sends two lessons. Schedule exactly
one run per day.
