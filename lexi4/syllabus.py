from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from lexi4.claude_code import ask_claude_for_json
from lexi4.models import PlannedDay

SYLLABUS_SYSTEM_PROMPT = (
    "You are an expert curriculum designer and career mentor. "
    "Your task is to create an in-depth, structured learning roadmap for the requested skill. "
    "The plan must strictly adhere to the provided JSON schema. "
    "The total duration must match the requested number of days. "
    "Ensure the daily tasks are specific, actionable, and cover the necessary depth "
    "for the given skill and time commitment."
)


class DailyPlan(BaseModel):
    day: int = Field(description="The day number in the overall plan (1 to total days).")
    topic: str = Field(description="The main topic or concept for this specific day.")
    task: str = Field(description="A specific, actionable, and detailed learning task for the daily hours.")


class WeeklyPlan(BaseModel):
    week: int = Field(description="The week number within the total duration.")
    title: str = Field(description="A title summarizing the week's topics.")
    days_range: str = Field(description="The range of days covered in this week, e.g. 'Days 1-7'.")
    daily_plan: list[DailyPlan]


class MonthlyPlan(BaseModel):
    month: int = Field(description="The month number (1, 2, 3, ...).")
    title: str = Field(description="A descriptive title for the month's learning phase.")
    goal: str = Field(description="The main learning goal for this month.")
    weeks: list[WeeklyPlan]


class Syllabus(BaseModel):
    months: list[MonthlyPlan]


def syllabus_json_schema() -> dict[str, Any]:
    return Syllabus.model_json_schema()


def generate_syllabus(skill: str, *, days: int, hours_per_day: int) -> list[PlannedDay]:
    prompt = (
        f"Create a comprehensive learning syllabus to master the skill '{skill}'. "
        f"The total plan must span exactly {days} days, "
        f"with an expected time commitment of {hours_per_day} hours per day."
    )
    syllabus_json = ask_claude_for_json(prompt, system_prompt=SYLLABUS_SYSTEM_PROMPT, json_schema=syllabus_json_schema())
    return flatten_syllabus(Syllabus.model_validate(syllabus_json))


def load_syllabus_file(syllabus_path: Path) -> list[PlannedDay]:
    syllabus = Syllabus.model_validate_json(syllabus_path.read_text())
    return flatten_syllabus(syllabus)


def flatten_syllabus(syllabus: Syllabus) -> list[PlannedDay]:
    planned_days = [
        PlannedDay(month=month.month, week=week.week, day=daily.day, topic=daily.topic, task=daily.task)
        for month in syllabus.months
        for week in month.weeks
        for daily in week.daily_plan
    ]
    if not planned_days:
        raise ValueError("Syllabus contains no days")
    return planned_days
