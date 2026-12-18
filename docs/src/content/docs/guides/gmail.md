---
title: Gmail setup
description: Create a Gmail app password so Lexi4 can send lessons.
---

Lexi4 sends email through Gmail's SMTP server (`smtp.gmail.com:465`, SSL) using an **app password**: a
16-character password that only works for apps like this one and that you can revoke at any time.

## Create an app password

1. Turn on **2-Step Verification** for the Google account: [myaccount.google.com/security](https://myaccount.google.com/security).
   App passwords aren't available without it.
2. Open [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).
3. Enter a name such as `Lexi4` and click **Create**.
4. Copy the 16-character password Google shows. It's only shown once.

## Add it to `.env`

```bash
LEXI_EMAIL=you@gmail.com
LEXI_EMAIL_APP_PASSWORD=abcd efgh ijkl mnop
```

You can paste the password with or without the spaces; Lexi4 removes them.

`LEXI_EMAIL` is both the account Lexi4 logs in with and the **From** address on every lesson.

## Test it

The quickest end-to-end test is to onboard yourself with a short course:

```bash
.venv/bin/python -m lexi4 onboard --email you@gmail.com --skill "Touch typing" --days 3 --hours 1
```

## Other providers

Any SMTP server that supports implicit SSL works. Set the host and port as well:

```bash
LEXI_SMTP_HOST=smtp.fastmail.com
LEXI_SMTP_PORT=465
```

STARTTLS-only servers on port 587 aren't supported.

## Sending limits

Personal Gmail accounts can send roughly 500 emails a day. A Lexi4 instance sends one email per active
subscription per day, so you're very unlikely to reach that.
