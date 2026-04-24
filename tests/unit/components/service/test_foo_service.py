import asyncio
from unittest.mock import AsyncMock, patch
from uuid import UUID

from python_backend_template.components.service.foo_service import FooService


def test_say_hello_executes_temporal_workflow_and_returns_result() -> None:
    temporal = AsyncMock()
    temporal.execute_workflow.return_value = "hello Humberto"
    workflow_id = UUID("7430c5c6-52b6-4baf-b76c-f4d383c36718")
    service = FooService()

    with patch("python_backend_template.components.service.foo_service.uuid4", return_value=workflow_id):
        result = asyncio.run(service.say_hello(temporal=temporal))

    assert result == "hello Humberto"
    temporal.execute_workflow.assert_awaited_once_with(
        "SayHelloWorkflow",
        "Humberto",
        id=str(workflow_id),
        task_queue="python-backend-template",
    )
