import asyncio
import concurrent.futures
from python_backend_template.boot.workflows.app import create_app
from python_backend_template.common.app import lifecycle
from temporalio.worker import Worker
from temporalio.worker.workflow_sandbox import (
    SandboxedWorkflowRunner,
    SandboxRestrictions,
)


async def main() -> None:
    async with lifecycle(create_app()) as app:
        temporal_workflows = app.aw.temporal__workflows()
        temporal_activities = app.aw.temporal__activities()

        temporal = await app.temporal()

        with concurrent.futures.ThreadPoolExecutor(
            max_workers=app.config.temporal__max_workers.as_int()()
        ) as executor:
            worker = Worker(
                temporal,
                task_queue="python-backend-template",
                workflows=temporal_workflows,
                activities=temporal_activities,
                activity_executor=executor,
                workflow_runner=SandboxedWorkflowRunner(
                    restrictions=SandboxRestrictions.default.with_passthrough_modules(
                        "_pydevd_bundle"
                    )
                ),
            )
            await worker.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
