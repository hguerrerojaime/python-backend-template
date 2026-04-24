from dependency_injector.providers import Dict
from dependency_injector.wiring import inject, Provide
from temporalio.client import Client as Temporal
from python_backend_template.di import group
from python_backend_template.domain.outbox import OutboxMessage, Subject


TEMPORAL_WORKFLOW = "UserRegistration"


@group(
    "outbox__subject_handlers",
    group_type=Dict,
    component_name=Subject.USER_REGISTERED.value,
)
@inject
async def user_registered_handler(
    message: OutboxMessage,
    temporal: Temporal = Provide["temporal"],
) -> None:
    payload = dict(message.payload)
    temporal_id = payload.get("id")

    await temporal.execute_workflow(
        TEMPORAL_WORKFLOW,
        payload,
        id=temporal_id,
        task_queue="python-backend-template",
    )
