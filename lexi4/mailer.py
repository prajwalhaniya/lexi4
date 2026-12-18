import html
import smtplib
from email.message import EmailMessage
from pathlib import Path

from lexi4.config import load_mail_settings

NEWSLETTER_TEMPLATE_PATH = Path(__file__).with_name("newsletter_template.html")


def send_newsletter_email(*, recipient: str, title: str, body_html: str) -> None:
    settings = load_mail_settings()

    message = EmailMessage()
    message["Subject"] = title
    message["From"] = settings.sender_email
    message["To"] = recipient
    message.set_content(render_newsletter(title=title, body_html=body_html), subtype="html")

    with smtplib.SMTP_SSL(settings.smtp_host, settings.smtp_port) as smtp:
        smtp.login(settings.sender_email, settings.app_password)
        smtp.send_message(message)


def render_newsletter(*, title: str, body_html: str) -> str:
    template = NEWSLETTER_TEMPLATE_PATH.read_text()
    return template.replace("{{title}}", html.escape(title)).replace("{{content}}", body_html)
