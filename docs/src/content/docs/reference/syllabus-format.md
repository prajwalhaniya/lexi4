---
title: Syllabus format
description: The JSON shape for imported and generated syllabi.
---

A syllabus is a JSON object with one key, `months`. Each month contains weeks, and each week contains days. Lexi4
flattens this into one row per day; the month and week titles help with writing a good plan but aren't stored.

Print the authoritative JSON Schema with:

```bash
.venv/bin/python -m lexi4 syllabus-schema
```

## Fields

**Month**

| Field | Type | Description |
| --- | --- | --- |
| `month` | int | Month number: 1, 2, 3, … |
| `title` | string | Name of the month's learning phase. |
| `goal` | string | What the learner can do by the end of the month. |
| `weeks` | array | The weeks in this month. |

**Week**

| Field | Type | Description |
| --- | --- | --- |
| `week` | int | Week number across the whole plan, not within the month. |
| `title` | string | Summary of the week's topics. |
| `days_range` | string | For example `"Days 1-7"`. |
| `daily_plan` | array | The days in this week. |

**Day**

| Field | Type | Description |
| --- | --- | --- |
| `day` | int | Day number across the whole plan, starting at 1. Sets the sending order and appears in the subject line. |
| `topic` | string | The day's subject. Becomes the email subject: `Day {day} - {skill}: {topic}`. |
| `task` | string | What to do that day, specific and actionable. Claude writes the lesson from this. |

## Example

```json
{
    "months": [
        {
            "month": 1,
            "title": "Foundations",
            "goal": "Understand what moves the gold price and the ways to own gold",
            "weeks": [
                {
                    "week": 1,
                    "title": "Why gold",
                    "days_range": "Days 1-2",
                    "daily_plan": [
                        {
                            "day": 1,
                            "topic": "Gold as an asset",
                            "task": "Read about gold's history as money. List three reasons investors hold gold today and one reason they don't."
                        },
                        {
                            "day": 2,
                            "topic": "Ways to own gold",
                            "task": "Compare physical gold, ETFs, sovereign gold bonds and mining stocks on cost, liquidity and risk in a table."
                        }
                    ]
                }
            ]
        }
    ]
}
```

## Validation rules

- Every field above is required.
- The syllabus must contain at least one day.
- Day numbers aren't checked for gaps or duplicates. Days are sent in ascending `day` order, so keep them unique
  and consecutive. The Claude Code skill checks this for you.
