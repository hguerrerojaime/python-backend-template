from pydantic import BaseModel
from datetime import timedelta
from temporalio import workflow
from python_backend_template.di import group


class Payload(BaseModel):
    id: str
    email: str


@group("temporal__workflows")
@workflow.defn
class UserRegistration:
    @workflow.run
    async def run(self, payload: Payload) -> None:
        await workflow.execute_activity(
            "send_welcome_email",
            payload,
            task_queue="python-backend-template",
            start_to_close_timeout=timedelta(seconds=10),
        )
