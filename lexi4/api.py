import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from lexi4 import database
from lexi4.claude_code import ClaudeCodeError
from lexi4.config import MissingConfiguration
from lexi4.models import Learner, Subscription, email_local_part
from lexi4.newsletter_delivery import issue_todays_newsletters
from lexi4.newsletter_writer import prepare_upcoming_newsletters, prepare_upcoming_newsletters_for_everyone
from lexi4.onboarding import AlreadyOnboarded, onboard

logger = logging.getLogger(__name__)

NAMED_EMAIL_SEPARATOR = "_email:"
STARTED_AT = time.monotonic()



@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    database.init_database()
    yield


app = FastAPI(title="Lexi4", version="2.0", lifespan=lifespan)


class SubscribeRequest(BaseModel):
    role: str = Field(description="The skill to learn.")
    userEmail: str = Field(description="Either 'name_email:someone@example.com' or a plain email address.")
    days: int = Field(gt=0)
    hours: int = Field(gt=0)
    language: str | None = None


class OnboardRequest(BaseModel):
    user_email: str
    skill: str
    user_id: str | None = Field(None, description="Defaults to the part of the email before '@'.")
    days: int = Field(90, gt=0)
    hours: int = Field(1, gt=0)


class GenerateContentRequest(BaseModel):
    skill_id: int | None = Field(None, description="Only prepare this subscription; omit to prepare every active one.")


@app.exception_handler(AlreadyOnboarded)
def already_onboarded_handler(_: Request, error: AlreadyOnboarded) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(error)})


@app.exception_handler(ClaudeCodeError)
def claude_code_error_handler(_: Request, error: ClaudeCodeError) -> JSONResponse:
    return JSONResponse(status_code=502, content={"detail": str(error)})


@app.exception_handler(MissingConfiguration)
def missing_configuration_handler(_: Request, error: MissingConfiguration) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(error)})


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "uptime_seconds": round(time.monotonic() - STARTED_AT),
        "timestamp": datetime.now().isoformat(),
    }


@app.post("/api/lexi4/subscribe")
def subscribe(payload: SubscribeRequest, background_tasks: BackgroundTasks) -> dict:
    """Subscribe someone to a skill and onboard them in the background."""
    subscriber_name, email = split_named_email(payload.userEmail)
    learner = Learner(user_id=subscriber_name, email=email, skill=payload.role, hours_per_day=payload.hours)
    background_tasks.add_task(_onboard_in_background, learner, payload.days)
    return {"success": True, "message": "Subscription Success"}


@app.post("/onboard-user")
def onboard_user(payload: OnboardRequest) -> dict:
    """Generate a syllabus with Claude Code, prepare upcoming newsletters and send the first one."""
    learner = Learner(
        user_id=payload.user_id or email_local_part(payload.user_email),
        email=payload.user_email,
        skill=payload.skill,
        hours_per_day=payload.hours,
    )
    subscription_id = onboard(learner, days=payload.days)
    return {
        "status": "success",
        "skill_id": subscription_id,
        "message": f"User {learner.user_id} successfully onboarded for {learner.skill}",
    }


@app.post("/issue-newsletters")
def issue_newsletters() -> dict:
    """Send today's newsletter to every active subscription."""
    newsletters_sent = issue_todays_newsletters()
    return {"status": "success", "message": f"Issued {newsletters_sent} newsletters"}


@app.post("/generate-next-10-days")
def generate_next_10_days(payload: GenerateContentRequest | None = None) -> dict:
    """Write the next 10 days of newsletters ahead of time."""
    if payload and payload.skill_id is not None:
        newsletters_written = prepare_upcoming_newsletters(payload.skill_id)
        return {"status": "success", "message": f"Prepared {newsletters_written} newsletters for skill {payload.skill_id}"}

    prepare_upcoming_newsletters_for_everyone()
    return {"status": "success", "message": "Prepared the next 10 days of newsletters for every active skill"}


@app.get("/skills")
def list_skills() -> list[Subscription]:
    """List every subscription with its progress."""
    return database.list_subscriptions()


@app.post("/skills/{skill_id}/stop")
def stop_skill(skill_id: int) -> dict:
    """Stop sending newsletters for one subscription."""
    try:
        database.stop_subscription(skill_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"status": "success", "message": f"Stopped sending skill {skill_id}"}


def split_named_email(named_email: str) -> tuple[str, str]:
    if NAMED_EMAIL_SEPARATOR in named_email:
        subscriber_name, email = named_email.split(NAMED_EMAIL_SEPARATOR, 1)
        return subscriber_name, email
    return email_local_part(named_email), named_email


def _onboard_in_background(learner: Learner, days: int) -> None:
    try:
        onboard(learner, days=days)
    except Exception:
        logger.exception("Background onboarding failed for %s (%s)", learner.email, learner.skill)
