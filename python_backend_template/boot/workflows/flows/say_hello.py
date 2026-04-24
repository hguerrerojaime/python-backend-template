import asyncio
from datetime import timedelta
from temporalio import workflow
from python_backend_template.di import group


@group("temporal__workflows")
@workflow.defn
class SayHello:
    @workflow.run
    async def run(self, name: str) -> str:
        greeting_activity = workflow.execute_activity(
            "build_greeting",
            name,
            start_to_close_timeout=timedelta(seconds=10),
        )
        time_of_day_activity = workflow.execute_activity(
            "build_time_of_day",
            start_to_close_timeout=timedelta(seconds=10),
        )
        signature_activity = workflow.execute_activity(
            "build_signature",
            start_to_close_timeout=timedelta(seconds=10),
        )

        greeting, time_of_day, signature = await asyncio.gather(
            greeting_activity,
            time_of_day_activity,
            signature_activity,
        )

        return f"{greeting} {time_of_day} {signature}"
