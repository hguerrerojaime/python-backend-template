from datetime import datetime
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from python_backend_template.common.utils import now
from python_backend_template.di import singleton
from python_backend_template.db import transaction
from python_backend_template.db.models.outbox import OutboxModel
from python_backend_template.domain.outbox import (
    OutboxMessage,
    Status,
    PollOutboxMessagesCmd,
    Subject,
    SubmitOutboxMessageCmd,
)


@singleton()
class OutboxRepo:
    """Repository for managing outbox messages."""

    @transaction.inject
    async def submit_message(
        self,
        cmd: SubmitOutboxMessageCmd,
        process_at: datetime,
        max_attempts: int,
        session: AsyncSession,
    ) -> OutboxMessage:
        """Adds a new message to the outbox."""
        message = OutboxModel(
            payload=cmd.payload,
            subject=cmd.subject.value,
            status=Status.PENDING.value,
            expected_process_at=process_at,
            attempt_number=1,
            max_attempts=max_attempts,
        )
        session.add(message)
        await session.flush()  # Ensure the message gets an ID
        return _model_to_domain(message)

    @transaction.inject
    async def update_status(
        self, id: UUID, status: Status, session: AsyncSession
    ) -> OutboxMessage:
        """Updates the status of a message."""
        message = await self._get_message(id, session)
        if message is None:
            raise ValueError(f"Message with id {id} not found")

        message.status = status.value
        message.processed_at = now()
        await session.flush()
        return _model_to_domain(message)

    @transaction.inject
    async def poll_messages(
        self, cmd: PollOutboxMessagesCmd, session: AsyncSession
    ) -> list[OutboxMessage]:
        """Retrieves a batch of pending messages from the outbox."""
        result = await session.execute(
            select(OutboxModel)
            .where(OutboxModel.status == Status.PENDING.value)
            .where(OutboxModel.expected_process_at <= now())
            .order_by(OutboxModel.id)
            .limit(cmd.limit)
            .with_for_update(skip_locked=True)
        )
        messages: list[OutboxModel] = result.scalars().all()
        return [_model_to_domain(message) for message in messages]

    @transaction.inject
    async def schedule_retry(
        self,
        id: UUID,
        next_attempt_at: datetime,
        session: AsyncSession,
    ) -> OutboxMessage:
        """Schedules a retry for a failed message."""
        message = await self._get_message(id, session)
        if message is None:
            raise ValueError(f"Message with id {id} not found")

        message.attempt_number += 1
        message.expected_process_at = next_attempt_at
        await session.flush()
        return _model_to_domain(message)

    async def _get_message(self, id: UUID, session: AsyncSession) -> OutboxMessage:
        """Retrieves a message by ID."""
        result = await session.execute(select(OutboxModel).where(OutboxModel.id == id))
        return result.scalar_one_or_none()


def _model_to_domain(message: OutboxModel) -> OutboxMessage:
    """Converts an OutboxModel instance to an OutboxMessage domain model."""
    return OutboxMessage(
        id=message.id,
        payload=message.payload,
        subject=Subject(message.subject),
        processed_at=message.processed_at,
        expected_process_at=message.expected_process_at,
        status=Status(message.status),
        attempt_number=message.attempt_number,
        max_attempts=message.max_attempts,
    )
