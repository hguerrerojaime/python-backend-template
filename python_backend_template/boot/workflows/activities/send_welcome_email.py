from pydantic import BaseModel
from temporalio import activity
from loguru import logger
from python_backend_template.di import group


class Payload(BaseModel):
    id: str
    email: str


@group("temporal__activities")
@activity.defn
async def send_welcome_email(payload: Payload) -> None:
    logger.info(f"Sending welcome email to {payload.id} at {payload.email}...")
