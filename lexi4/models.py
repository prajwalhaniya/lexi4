from dataclasses import dataclass


@dataclass(frozen=True)
class Learner:
    user_id: str
    email: str
    skill: str
    hours_per_day: int


@dataclass(frozen=True)
class Subscription:
    id: int
    subscriber_name: str | None
    email: str
    skill: str
    is_stopped: bool
    days_sent: int
    days_total: int


@dataclass(frozen=True)
class PlannedDay:
    month: int
    week: int
    day: int
    topic: str
    task: str


@dataclass(frozen=True)
class DailyTask:
    id: int
    subscription_id: int
    skill: str
    day: int
    topic: str
    task: str
    hours: int
    newsletter_html: str | None

    @property
    def email_subject(self) -> str:
        return f"Day {self.day} - {self.skill}: {self.topic}"


def email_local_part(email: str) -> str:
    return email.split("@", 1)[0]
