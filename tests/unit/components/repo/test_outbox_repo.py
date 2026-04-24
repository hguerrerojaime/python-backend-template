from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch
from uuid import UUID

import pytest

from python_backend_template.components.repo.outbox_repo import OutboxRepo
from python_backend_template.domain.outbox import (
    PollOutboxMessagesCmd,
    Status,
    Subject,
    SubmitOutboxMessageCmd,
)
from tests.unit.components.repo.helpers import (
    run,
    scalar_result,
    scalars_result,
    session_mock,
)


def test_submit_message_adds_model_and_returns_domain_message() -> None:
    repo = OutboxRepo()
    session = session_mock()
    expected_id = UUID("293c0a27-87ab-4dbe-b74b-8934477c860f")
    process_at = datetime(2026, 4, 17, 11, 45, 0)
    session.add.side_effect = lambda message: _assign_submit_defaults(
        message, expected_id
    )
    cmd = SubmitOutboxMessageCmd(
        subject=Subject.USER_REGISTERED,
        payload={"email": "user@example.com"},
    )

    result = run(
        repo.submit_message(
            cmd,
            process_at=process_at,
            max_attempts=10,
            session=session,
        )
    )

    session.add.assert_called_once()
    session.flush.assert_awaited_once_with()
    added_message = session.add.call_args.args[0]
    assert added_message.payload == cmd.payload
    assert added_message.subject == cmd.subject.value
    assert added_message.status == Status.PENDING.value
    assert added_message.expected_process_at == process_at
    assert result.id == expected_id
    assert result.expected_process_at == process_at
    assert result.status == Status.PENDING
    assert result.attempt_number == 1
    assert result.max_attempts == 10


def test_update_status_updates_message_and_returns_domain_message() -> None:
    repo = OutboxRepo()
    session = session_mock()
    message_id = UUID("69f37887-40bd-4b6e-93bf-59a1226ae766")
    persisted = SimpleNamespace(
        id=message_id,
        payload={"email": "user@example.com"},
        subject=Subject.USER_REGISTERED,
        processed_at=None,
        expected_process_at=None,
        status=Status.PENDING.value,
        attempt_number=2,
        max_attempts=25,
    )
    session.query.return_value.filter_by.return_value = object()
    session.execute.return_value = scalar_result(persisted)
    now = datetime(2026, 4, 17, 12, 0, 0)

    with patch("python_backend_template.components.repo.outbox_repo.now", return_value=now):
        result = run(repo.update_status(message_id, Status.PROCESSED, session=session))

    session.flush.assert_awaited_once_with()
    assert persisted.status == Status.PROCESSED.value
    assert persisted.processed_at == now
    assert result.id == message_id
    assert result.status == Status.PROCESSED


def test_update_status_raises_when_message_is_missing() -> None:
    repo = OutboxRepo()
    session = session_mock()
    session.query.return_value.filter_by.return_value = object()
    session.execute.return_value = scalar_result(None)
    message_id = UUID("c1319a54-0f40-42be-b73a-886c6a79bce8")

    with pytest.raises(ValueError, match=str(message_id)):
        run(repo.update_status(message_id, Status.FAILED, session=session))


def test_poll_messages_returns_domain_messages_from_query_results() -> None:
    repo = OutboxRepo()
    session = session_mock()
    message_id = UUID("0675d4c4-e56b-43c6-b9df-f5f86654d65a")
    persisted = SimpleNamespace(
        id=message_id,
        payload={"email": "user@example.com"},
        subject=Subject.USER_REGISTERED,
        processed_at=None,
        expected_process_at=None,
        status=Status.PENDING.value,
        attempt_number=1,
        max_attempts=25,
        created_at=datetime(2026, 4, 17, 12, 0, 0),
    )
    session.execute.return_value = scalars_result([persisted])

    result = run(repo.poll_messages(PollOutboxMessagesCmd(limit=5), session=session))

    executed_statement = session.execute.await_args.args[0]
    compiled = str(
        executed_statement.compile(compile_kwargs={"literal_binds": True})
    ).lower()
    assert executed_statement._for_update_arg is not None
    assert executed_statement._for_update_arg.skip_locked is True
    assert "from outbox" in compiled
    assert "where outbox.status = 'pending'" in compiled
    assert "order by outbox.id" in compiled
    assert "limit 5" in compiled
    assert "for update" in compiled
    assert len(result) == 1
    assert result[0].id == message_id
    assert result[0].subject == Subject.USER_REGISTERED
    assert result[0].status == Status.PENDING


def _assign_submit_defaults(message, message_id: UUID) -> None:
    message.id = message_id
    message.attempt_number = 1
    message.processed_at = None
