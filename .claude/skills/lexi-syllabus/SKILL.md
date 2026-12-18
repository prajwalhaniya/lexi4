---
name: lexi-syllabus
description: Write a Lexi4 learning syllabus for a skill and import it so daily newsletters start. Use when the user asks to create, write, or generate a syllabus / learning plan / course for someone in Lexi4.
---

# Write and import a Lexi4 syllabus

Collect from the user (ask only for what is missing):

- **email** of the learner
- **skill** to learn
- **days** the plan should span (default 90)
- **hours** per day (default 1)

Then:

1. Run `.venv/bin/python -m lexi4 syllabus-schema` to get the exact JSON schema.
2. Act as an expert curriculum designer. Write an in-depth roadmap for the skill that spans exactly the requested
   number of days, grouped as months → weeks → days. Day numbers run 1..days across the whole plan with no gaps.
   Each day's `task` must be specific, actionable, and sized for the daily hours.
3. Save it to `syllabi/<skill-slug>.json`, matching the schema exactly (top-level key is `months`).
4. Validate and count days:
   `.venv/bin/python -c "from pathlib import Path; from lexi4.syllabus import load_syllabus_file; print(len(load_syllabus_file(Path('syllabi/<skill-slug>.json'))))"`
   Fix the file if it fails or the count differs from the requested days.
5. Show the user a short outline (month titles and goals) and ask for confirmation before importing,
   because importing sends the day 1 email.
6. Import:
   `.venv/bin/python -m lexi4 import-syllabus --email <email> --skill "<skill>" --hours <hours> --file syllabi/<skill-slug>.json`

If the import reports the learner already has a syllabus for that skill, tell the user and stop.
