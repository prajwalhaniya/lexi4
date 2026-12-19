import html
import math
import re
import smtplib
from email.message import EmailMessage
from pathlib import Path

import css_inline

from lexi4.config import load_mail_settings
from lexi4.models import DailyTask

NEWSLETTER_TEMPLATE_PATH = Path(__file__).with_name("newsletter_template.html")
READING_WORDS_PER_MINUTE = 220
HTML_TAG_PATTERN = re.compile(r"<[^>]+>")

# Many mail clients (Gmail among them) drop <style> blocks, so styles must sit on each tag.
STYLE_INLINER = css_inline.CSSInliner(keep_at_rules=True, keep_link_tags=True, load_remote_stylesheets=False)


def send_newsletter_email(*, recipient: str, task: DailyTask, body_html: str) -> None:
    settings = load_mail_settings()

    message = EmailMessage()
    message["Subject"] = task.email_subject
    message["From"] = settings.sender_email
    message["To"] = recipient
    message.set_content(render_newsletter(task=task, body_html=body_html), subtype="html")

    with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as smtp:
        smtp.login(settings.sender_email, settings.app_password)
        smtp.send_message(message)


def render_newsletter(*, task: DailyTask, body_html: str) -> str:
    eyebrow = f"Day {task.day} · {reading_minutes(body_html)} min read"
    placeholders = {
        "{{eyebrow}}": html.escape(eyebrow),
        "{{title}}": html.escape(task.topic),
        "{{skill}}": html.escape(task.skill),
        "{{content}}": body_html,
    }
    page = NEWSLETTER_TEMPLATE_PATH.read_text()
    for placeholder, replacement in placeholders.items():
        page = page.replace(placeholder, replacement)
    return STYLE_INLINER.inline(page)


def reading_minutes(body_html: str) -> int:
    word_count = len(HTML_TAG_PATTERN.sub(" ", body_html).split())
    return max(1, math.ceil(word_count / READING_WORDS_PER_MINUTE))
