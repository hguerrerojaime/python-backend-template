from uuid import uuid4
from loguru import logger
from dependency_injector.wiring import inject, Provide
from temporalio.client import Client as Temporal
from python_backend_template.di import singleton
from python_backend_template.common import Container


@singleton()
class FooService:
    @inject
    async def say_hello(self, temporal: Temporal = Provide[Container.temporal]) -> str:
        result = await temporal.execute_workflow(
            "SayHelloWorkflow",
            "Humberto",
            id=str(uuid4()),
            task_queue="python-backend-template",
        )

        logger.info("Received result from workflow: %s", result)

        return result
