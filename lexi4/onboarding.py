from pathlib import Path

from lexi4 import database
from lexi4.config import ensure_mail_is_configured
from lexi4.models import Learner, PlannedDay
from lexi4.newsletter_delivery import send_next_newsletter
from lexi4.newsletter_writer import prepare_upcoming_newsletters
from lexi4.syllabus import generate_syllabus, load_syllabus_file


class AlreadyOnboarded(RuntimeError):
    pass


def onboard(learner: Learner, *, days: int) -> int:
    ensure_mail_is_configured()
    subscription_id = reserve_subscription(learner)
    planned_days = generate_syllabus(learner.skill, days=days, hours_per_day=learner.hours_per_day)
    start_course(learner, subscription_id, planned_days)
    return subscription_id


def onboard_from_syllabus_file(learner: Learner, syllabus_path: Path) -> int:
    ensure_mail_is_configured()
    planned_days = load_syllabus_file(syllabus_path)
    subscription_id = reserve_subscription(learner)
    start_course(learner, subscription_id, planned_days)
    return subscription_id


def reserve_subscription(learner: Learner) -> int:
    subscription_id = database.find_subscription_id(email=learner.email, skill=learner.skill)
    if subscription_id is None:
        return database.create_subscription(email=learner.email, skill=learner.skill, subscriber_name=learner.user_id)

    if database.has_syllabus(subscription_id):
        raise AlreadyOnboarded(f"{learner.email} already has a syllabus for '{learner.skill}' (subscription {subscription_id})")
    return subscription_id


def start_course(learner: Learner, subscription_id: int, planned_days: list[PlannedDay]) -> None:
    database.insert_syllabus(learner, subscription_id, planned_days)
    send_next_newsletter(subscription_id)
    prepare_upcoming_newsletters(subscription_id)
