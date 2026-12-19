import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from lexi4 import api, cli, database, newsletter_delivery, newsletter_writer, onboarding
from lexi4.config import MissingConfiguration
from lexi4.mailer import reading_minutes, render_newsletter
from lexi4.models import DailyTask, Learner, PlannedDay
from lexi4.newsletter_writer import _strip_code_fence
from lexi4.syllabus import load_syllabus_file

TWO_DAY_SYLLABUS = {
    "months": [
        {
            "month": 1,
            "title": "Basics",
            "goal": "Learn the basics",
            "weeks": [
                {
                    "week": 1,
                    "title": "Start",
                    "days_range": "Days 1-2",
                    "daily_plan": [
                        {"day": 1, "topic": "What is gold", "task": "Read about gold"},
                        {"day": 2, "topic": "Gold ETFs", "task": "Compare two ETFs"},
                    ],
                }
            ],
        }
    ]
}

LEARNER = Learner(user_id="tester", email="tester@example.com", skill="Gold investing", hours_per_day=1)


@pytest.fixture(autouse=True)
def isolated_database(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LEXI_DB_PATH", str(tmp_path / "lexi.db"))
    monkeypatch.setenv("LEXI_EMAIL", "sender@example.com")
    monkeypatch.setenv("LEXI_EMAIL_APP_PASSWORD", "app password")
    database.init_database()


@pytest.fixture
def sent_emails(monkeypatch: pytest.MonkeyPatch) -> list[dict]:
    outbox: list[dict] = []
    monkeypatch.setattr(newsletter_delivery, "send_newsletter_email", lambda **email: outbox.append(email))
    monkeypatch.setattr(newsletter_writer, "ask_claude", lambda prompt, system_prompt: "<p>written by claude</p>")
    return outbox


@pytest.fixture
def syllabus_file(tmp_path: Path) -> Path:
    path = tmp_path / "syllabus.json"
    path.write_text(json.dumps(TWO_DAY_SYLLABUS))
    return path


def test_syllabus_file_flattens_into_planned_days(syllabus_file: Path) -> None:
    assert load_syllabus_file(syllabus_file) == [
        PlannedDay(month=1, week=1, day=1, topic="What is gold", task="Read about gold"),
        PlannedDay(month=1, week=1, day=2, topic="Gold ETFs", task="Compare two ETFs"),
    ]


def test_importing_a_syllabus_sends_day_one_and_prepares_the_rest(syllabus_file: Path, sent_emails: list[dict]) -> None:
    subscription_id = onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)

    [first_email] = sent_emails
    assert first_email["recipient"] == "tester@example.com"
    assert first_email["task"].email_subject == "Day 1 - Gold investing: What is gold"
    assert first_email["body_html"] == "<p>written by claude</p>"
    next_task = database.find_next_pending_task(subscription_id)
    assert next_task.day == 2
    assert next_task.newsletter_html == "<p>written by claude</p>"


def test_onboarding_twice_for_the_same_skill_is_refused(syllabus_file: Path, sent_emails: list[dict]) -> None:
    onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)

    with pytest.raises(onboarding.AlreadyOnboarded):
        onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)


def test_onboarding_without_mail_settings_fails_before_creating_anything(
    syllabus_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("LEXI_EMAIL_APP_PASSWORD")

    with pytest.raises(MissingConfiguration):
        onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)

    assert database.list_subscriptions() == []


def test_stopped_subscriptions_receive_no_newsletters(syllabus_file: Path, sent_emails: list[dict]) -> None:
    subscription_id = onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)
    database.stop_subscription(subscription_id)

    assert newsletter_delivery.issue_todays_newsletters() == 0


def test_finished_course_sends_nothing_more(syllabus_file: Path, sent_emails: list[dict]) -> None:
    onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)

    assert newsletter_delivery.issue_todays_newsletters() == 1
    assert newsletter_delivery.issue_todays_newsletters() == 0
    assert database.list_subscriptions()[0].days_sent == 2


def test_send_next_sends_one_course_only(
    syllabus_file: Path, sent_emails: list[dict], capsys: pytest.CaptureFixture[str]
) -> None:
    gold_id = onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)
    onboarding.onboard_from_syllabus_file(Learner("other", "other@example.com", "Gold investing", 1), syllabus_file)
    sent_emails.clear()

    cli.main(["send-next", str(gold_id)])
    cli.main(["send-next", str(gold_id)])

    assert [email["recipient"] for email in sent_emails] == ["tester@example.com"]
    assert "no newsletters left" in capsys.readouterr().out


def test_claude_code_fences_are_removed() -> None:
    assert _strip_code_fence("```html\n<h2>Hi</h2>\n```") == "<h2>Hi</h2>"
    assert _strip_code_fence("<h2>Hi</h2>") == "<h2>Hi</h2>"


def test_newsletter_title_is_escaped_and_body_is_styled_inline() -> None:
    task = DailyTask(
        id=1, subscription_id=1, skill="C++", day=3, topic="Pointers & <refs>", task="", hours=1, newsletter_html=None
    )

    page = render_newsletter(task=task, body_html="<p>body</p>")

    assert "Pointers &amp; &lt;refs&gt;" in page
    assert "Day 3 · 1 min read" in page
    assert '<p style="' in page and ">body</p>" in page


def test_reading_time_counts_words_not_markup() -> None:
    assert reading_minutes("<p>" + "word " * 440 + "</p>") == 2


def test_subscribe_accepts_legacy_named_email_format() -> None:
    assert api.split_named_email("prajwal_email:p@example.com") == ("prajwal", "p@example.com")
    assert api.split_named_email("p@example.com") == ("p", "p@example.com")


def test_api_lists_subscriptions(syllabus_file: Path, sent_emails: list[dict]) -> None:
    onboarding.onboard_from_syllabus_file(LEARNER, syllabus_file)

    with TestClient(api.app) as client:
        skills = client.get("/skills").json()

    assert skills[0]["email"] == "tester@example.com"
    assert skills[0]["days_sent"] == 1
