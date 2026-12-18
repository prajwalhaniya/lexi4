---
title: HTTP API
description: Endpoints exposed by lexi4 serve.
---

Start the server with `lexi4 serve`. The default base URL is `http://127.0.0.1:3005`. Live OpenAPI docs are at
`/docs`, and the raw schema is at `/openapi.json`.

The API has **no authentication**; see [Self-hosting](../../guides/self-hosting/).

## Errors

| Status | When |
| --- | --- |
| `404` | The skill ID doesn't exist. |
| `409` | The learner already has a syllabus for that skill. |
| `422` | The request body failed validation. FastAPI's standard error body. |
| `500` | Email isn't configured (`LEXI_EMAIL` / `LEXI_EMAIL_APP_PASSWORD` missing). |
| `502` | Claude Code failed: not installed, not logged in, timed out, or returned an error. |

Errors use the body `{"detail": "<message>"}`.

---

## `GET /health`

```bash
curl http://127.0.0.1:3005/health
```

```json
{ "status": "ok", "uptime_seconds": 3600, "timestamp": "2026-12-18T09:00:00.000000" }
```

## `POST /api/lexi4/subscribe`

Subscribes someone and runs onboarding **in the background**, returning immediately. Use this endpoint for
public sign-up forms.

```bash
curl -X POST http://127.0.0.1:3005/api/lexi4/subscribe \
    -H 'Content-Type: application/json' \
    -d '{"userEmail": "prajwal_email:you@example.com", "role": "Building RAG systems", "days": 30, "hours": 2}'
```

| Field | Type | Description |
| --- | --- | --- |
| `userEmail` | string | `name_email:address` (legacy format) or a plain email address. |
| `role` | string | The skill to learn. |
| `days` | int > 0 | Syllabus length. |
| `hours` | int > 0 | Study hours per day. |
| `language` | string \| null | Accepted for compatibility; not used. |

```json
{ "success": true, "message": "Subscription Success" }
```

Background failures, including a duplicate subscription, appear only in the server log.

## `POST /onboard-user`

Onboards **synchronously**: writes the syllabus, sends day 1, and writes days 2–11 before responding. Expect a
response time of several minutes.

```bash
curl -X POST http://127.0.0.1:3005/onboard-user \
    -H 'Content-Type: application/json' \
    -d '{"user_email": "you@example.com", "skill": "Fundamentals of investing in gold", "days": 20, "hours": 1}'
```

| Field | Type | Default |
| --- | --- | --- |
| `user_email` | string | required |
| `skill` | string | required |
| `user_id` | string | part of the email before `@` |
| `days` | int > 0 | `90` |
| `hours` | int > 0 | `1` |

```json
{ "status": "success", "skill_id": 7, "message": "User you successfully onboarded for Fundamentals of investing in gold" }
```

## `POST /issue-newsletters`

Sends the next lesson to every active subscription.

```bash
curl -X POST http://127.0.0.1:3005/issue-newsletters
```

```json
{ "status": "success", "message": "Issued 4 newsletters" }
```

## `POST /generate-next-10-days`

Writes the next 10 unwritten lessons ahead of time. The body is optional.

```bash
curl -X POST http://127.0.0.1:3005/generate-next-10-days
curl -X POST http://127.0.0.1:3005/generate-next-10-days -H 'Content-Type: application/json' -d '{"skill_id": 7}'
```

## `GET /skills`

Lists every subscription with its progress.

```json
[
    {
        "id": 7,
        "subscriber_name": "you",
        "email": "you@example.com",
        "skill": "Fundamentals of investing in gold",
        "is_stopped": false,
        "days_sent": 3,
        "days_total": 20
    }
]
```

## `POST /skills/{skill_id}/stop`

Stops sending a subscription.

```bash
curl -X POST http://127.0.0.1:3005/skills/7/stop
```

```json
{ "status": "success", "message": "Stopped sending skill 7" }
```
