import logging

from lexi4 import database
from lexi4.mailer import send_newsletter_email
from lexi4.newsletter_writer import write_newsletter

logger = logging.getLogger(__name__)


def issue_todays_newsletters() -> int:
    newsletters_sent = 0
    for subscription_id in database.list_active_subscription_ids():
        try:
            if send_next_newsletter(subscription_id):
                newsletters_sent += 1
        except Exception:
            logger.exception("Could not send today's newsletter for subscription %s", subscription_id)
    return newsletters_sent


def send_next_newsletter(subscription_id: int) -> bool:
    task = database.find_next_pending_task(subscription_id)
    if task is None:
        logger.info("Subscription %s has no pending days left", subscription_id)
        return False

    newsletter_html = task.newsletter_html or write_newsletter(task)
    recipient = database.get_subscription_email(subscription_id)
    send_newsletter_email(recipient=recipient, title=task.email_subject, body_html=newsletter_html)
    database.mark_task_completed(task.id)
    logger.info("Sent '%s' to %s", task.email_subject, recipient)
    return True
