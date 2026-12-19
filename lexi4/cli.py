import argparse
import json
from pathlib import Path

import uvicorn

from lexi4 import database
from lexi4.models import Learner, email_local_part
from lexi4.newsletter_delivery import issue_todays_newsletters, send_next_newsletter
from lexi4.newsletter_writer import prepare_upcoming_newsletters, prepare_upcoming_newsletters_for_everyone
from lexi4.onboarding import onboard, onboard_from_syllabus_file
from lexi4.syllabus import syllabus_json_schema

DEFAULT_PORT = 3005


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    arguments = parser.parse_args(argv)
    database.init_database()
    arguments.run(arguments)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lexi4", description="Daily learning newsletters written by Claude Code.")
    commands = parser.add_subparsers(required=True)

    serve = commands.add_parser("serve", help="Run the HTTP API.")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=DEFAULT_PORT)
    serve.set_defaults(run=run_server)

    onboard_parser = commands.add_parser("onboard", help="Generate a syllabus with Claude Code and send day 1.")
    _add_learner_arguments(onboard_parser)
    onboard_parser.add_argument("--days", type=int, default=90)
    onboard_parser.set_defaults(run=run_onboard)

    import_parser = commands.add_parser("import-syllabus", help="Onboard using a syllabus JSON file and send day 1.")
    _add_learner_arguments(import_parser)
    import_parser.add_argument("--file", type=Path, required=True, help="Syllabus JSON matching `lexi4 syllabus-schema`.")
    import_parser.set_defaults(run=run_import_syllabus)

    schema_parser = commands.add_parser("syllabus-schema", help="Print the JSON schema a syllabus file must follow.")
    schema_parser.set_defaults(run=print_syllabus_schema)

    generate_parser = commands.add_parser("generate-content", help="Write the next 10 days of newsletters ahead of time.")
    generate_parser.add_argument("--skill-id", type=int, help="Only this subscription; omit for every active one.")
    generate_parser.set_defaults(run=run_generate_content)

    issue_parser = commands.add_parser("issue-newsletters", help="Send today's newsletter to every active subscription.")
    issue_parser.set_defaults(run=run_issue_newsletters)

    send_next_parser = commands.add_parser("send-next", help="Send the next newsletter of one subscription right now.")
    send_next_parser.add_argument("skill_id", type=int)
    send_next_parser.set_defaults(run=run_send_next)

    list_parser = commands.add_parser("list", help="List subscriptions and their progress.")
    list_parser.set_defaults(run=print_subscriptions)

    stop_parser = commands.add_parser("stop", help="Stop sending newsletters for a subscription.")
    stop_parser.add_argument("skill_id", type=int)
    stop_parser.set_defaults(run=run_stop)

    return parser


def _add_learner_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--email", required=True)
    parser.add_argument("--skill", required=True)
    parser.add_argument("--hours", type=int, default=1, help="Study hours per day.")
    parser.add_argument("--user-id", help="Defaults to the part of the email before '@'.")


def _learner_from(arguments: argparse.Namespace) -> Learner:
    return Learner(
        user_id=arguments.user_id or email_local_part(arguments.email),
        email=arguments.email,
        skill=arguments.skill,
        hours_per_day=arguments.hours,
    )


def run_server(arguments: argparse.Namespace) -> None:
    uvicorn.run("lexi4.api:app", host=arguments.host, port=arguments.port)


def run_onboard(arguments: argparse.Namespace) -> None:
    subscription_id = onboard(_learner_from(arguments), days=arguments.days)
    print(f"Onboarded as skill {subscription_id}; day 1 has been sent.")


def run_import_syllabus(arguments: argparse.Namespace) -> None:
    subscription_id = onboard_from_syllabus_file(_learner_from(arguments), arguments.file)
    print(f"Imported {arguments.file} as skill {subscription_id}; day 1 has been sent.")


def print_syllabus_schema(_: argparse.Namespace) -> None:
    print(json.dumps(syllabus_json_schema(), indent=2))


def run_generate_content(arguments: argparse.Namespace) -> None:
    if arguments.skill_id is None:
        prepare_upcoming_newsletters_for_everyone()
        return
    newsletters_written = prepare_upcoming_newsletters(arguments.skill_id)
    print(f"Prepared {newsletters_written} newsletters for skill {arguments.skill_id}.")


def run_issue_newsletters(_: argparse.Namespace) -> None:
    print(f"Issued {issue_todays_newsletters()} newsletters.")


def run_send_next(arguments: argparse.Namespace) -> None:
    if send_next_newsletter(arguments.skill_id):
        print(f"Sent the next newsletter for skill {arguments.skill_id}.")
    else:
        print(f"Skill {arguments.skill_id} has no newsletters left to send.")


def print_subscriptions(_: argparse.Namespace) -> None:
    for subscription in database.list_subscriptions():
        status = "stopped" if subscription.is_stopped else "active"
        print(
            f"{subscription.id:>4}  {status:<8} {subscription.days_sent:>3}/{subscription.days_total:<3} "
            f"{subscription.email}  {subscription.skill}"
        )


def run_stop(arguments: argparse.Namespace) -> None:
    database.stop_subscription(arguments.skill_id)
    print(f"Stopped sending skill {arguments.skill_id}.")
