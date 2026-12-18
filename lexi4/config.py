import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_DATABASE_PATH = "data/lexi.db"
GMAIL_SMTP_HOST = "smtp.gmail.com"
GMAIL_SMTP_SSL_PORT = 465


class MissingConfiguration(RuntimeError):
    pass


@dataclass(frozen=True)
class MailSettings:
    sender_email: str
    app_password: str
    smtp_host: str
    smtp_port: int


def load_mail_settings() -> MailSettings:
    sender_email = os.getenv("LEXI_EMAIL")
    app_password = os.getenv("LEXI_EMAIL_APP_PASSWORD")
    if not sender_email or not app_password:
        raise MissingConfiguration("Set LEXI_EMAIL and LEXI_EMAIL_APP_PASSWORD in .env to send newsletters")

    return MailSettings(
        sender_email=sender_email,
        app_password=app_password.replace(" ", ""),
        smtp_host=os.getenv("LEXI_SMTP_HOST", GMAIL_SMTP_HOST),
        smtp_port=int(os.getenv("LEXI_SMTP_PORT", GMAIL_SMTP_SSL_PORT)),
    )


def database_path() -> Path:
    return Path(os.getenv("LEXI_DB_PATH", DEFAULT_DATABASE_PATH))


def claude_executable() -> str:
    return os.getenv("LEXI_CLAUDE_PATH", "claude")


def ensure_mail_is_configured() -> None:
    load_mail_settings()
