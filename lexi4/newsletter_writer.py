import logging
import re

from lexi4 import database
from lexi4.claude_code import ask_claude
from lexi4.models import DailyTask

logger = logging.getLogger(__name__)

UPCOMING_DAYS_TO_PREPARE = 10

NEWSLETTER_SYSTEM_PROMPT = (
    "You are a senior technical educator and blog writer. "
    "Write a detailed, beginner-friendly blog explaining the concept or task described. "
    "Focus on practical explanation, step-by-step instructions, examples, and insights. "
    "Return only clean HTML body content with no CSS, no <html>/<head>/<body> wrappers, no markdown code fences, "
    "and no extra headers or metadata. This HTML is sent via email, so keep it to markup Gmail renders safely. "
    "When giving examples, choose ones relevant to the industry or skill that is given."
)

CODE_FENCE_PATTERN = re.compile(r"^```(?:html)?\s*\n(?P<body>.*)\n```$", re.DOTALL)


def prepare_upcoming_newsletters_for_everyone() -> None:
    for subscription_id in database.list_active_subscription_ids():
        try:
            prepare_upcoming_newsletters(subscription_id)
        except Exception:
            logger.exception("Could not prepare newsletters for subscription %s", subscription_id)


def prepare_upcoming_newsletters(subscription_id: int, *, days: int = UPCOMING_DAYS_TO_PREPARE) -> int:
    tasks = database.find_pending_tasks_without_newsletter(subscription_id, limit=days)
    for task in tasks:
        write_newsletter(task)
    return len(tasks)


def write_newsletter(task: DailyTask) -> str:
    logger.info("Writing newsletter for task %s: %s", task.id, task.email_subject)
    prompt = (
        f"Write a detailed blog about the following title: {task.topic} "
        f"for skill {task.skill} for task:\n\n{task.task}"
    )
    newsletter_html = _strip_code_fence(ask_claude(prompt, system_prompt=NEWSLETTER_SYSTEM_PROMPT))
    database.save_newsletter(task.id, newsletter_html)
    return newsletter_html


def _strip_code_fence(text: str) -> str:
    stripped = text.strip()
    fenced = CODE_FENCE_PATTERN.match(stripped)
    return fenced.group("body") if fenced else stripped
