import asyncio
from unittest.mock import ANY, AsyncMock

from python_backend_template.components.service.outbox_service import OutboxService
from python_backend_template.domain.outbox import (
    OutboxMessage,
    PollOutboxMessagesCmd,
    Status,
    SubmitOutboxMessageCmd,
    Subject,
)


def _message(
    *,
    id: str = "4eb8139f-0116-4a22-92bb-0e88dadad5be",
    status: Status = Status.PENDING,
) -> OutboxMessage:
    return OutboxMessage.model_validate(
        {
            "id": id,
            "subject": Subject.USER_REGISTERED,
            "payload": {"email": "user@example.com"},
            "processed_at": None,
            "expected_process_at": None,
            "status": status,
            "attempt_number": 0,
            "max_attempts": 25,
        }
    )


def test_submit_message_delegates_to_repo() -> None:
    repo = AsyncMock()
    cmd = SubmitOutboxMessageCmd(
        subject=Subject.USER_REGISTERED,
        payload={"email": "user@example.com"},
    )
    expected = _message()
    repo.submit_message.return_value = expected
    service = OutboxService(outbox_repo=repo)

    result = asyncio.run(service.submit_message(cmd, max_attempts=10))

    assert result == expected
    repo.submit_message.assert_awaited_once_with(cmd, ANY, 10)


def test_mark_as_processed_sets_processed_status() -> None:
    repo = AsyncMock()
    message = _message(status=Status.PROCESSED)
    repo.update_status.return_value = message
    service = OutboxService(outbox_repo=repo)

    result = asyncio.run(service.mark_as_processed(message.id))

    assert result == message
    repo.update_status.assert_awaited_once_with(message.id, Status.PROCESSED)


def test_mark_as_failed_sets_failed_status() -> None:
    repo = AsyncMock()
    message = _message(status=Status.FAILED)
    repo.update_status.return_value = message
    service = OutboxService(outbox_repo=repo)

    result = asyncio.run(service.mark_as_failed(message.id))

    assert result == message
    repo.update_status.assert_awaited_once_with(message.id, Status.FAILED)


def test_poll_messages_delegates_to_repo() -> None:
    repo = AsyncMock()
    cmd = PollOutboxMessagesCmd(limit=5)
    expected = [_message()]
    repo.poll_messages.return_value = expected
    service = OutboxService(outbox_repo=repo)

    result = asyncio.run(service.poll_messages(cmd))

    assert result == expected
    repo.poll_messages.assert_awaited_once_with(cmd)
