import random
from loguru import logger
from typing import List, Optional, Any
from uuid import UUID
from datetime import datetime, timedelta
from dependency_injector.wiring import inject, Provide
from python_backend_template.di import singleton
from python_backend_template.components.repo.outbox_repo import OutboxRepo
from python_backend_template.domain.outbox import (
    OutboxMessage,
    PollOutboxMessagesCmd,
    SubmitOutboxMessageCmd,
    Subject,
    Status,
)
from python_backend_template.common.utils import now


def outbox_cmd(subject: Subject, payload: Any) -> SubmitOutboxMessageCmd:
    """Helper function to create a SubmitOutboxMessageCmd with default values."""
    return SubmitOutboxMessageCmd(
        subject=subject,
        payload=payload,
    )


@singleton()
class OutboxService:
    outbox_repo: OutboxRepo

    @inject
    def __init__(self, outbox_repo: OutboxRepo = Provide["aw.outbox_repo"]):
        self.outbox_repo = outbox_repo

    @inject
    async def submit_message(
        self,
        cmd: SubmitOutboxMessageCmd,
        process_at: Optional[datetime] = None,
        max_attempts: int = Provide["config.outbox__max_attempts"],
    ) -> OutboxMessage:
        if not process_at:
            process_at = now()

        return await self.outbox_repo.submit_message(cmd, process_at, int(max_attempts))

    async def mark_as_processed(self, id: UUID) -> OutboxMessage:
        """
        Marks a message as processed. This method is intended to be called when a message processing succeeds.
        """
        return await self.outbox_repo.update_status(id, Status.PROCESSED)

    async def mark_as_failed(self, id: UUID) -> OutboxMessage:
        """
        Marks a message as failed. This method is intended to be called when
        max attempts have been reached or when a message processing fails and should not be retried immediately.
        """
        return await self.outbox_repo.update_status(id, Status.FAILED)

    async def schedule_retry(self, id: UUID) -> OutboxMessage:
        """
        Schedules a retry for a message that has failed. This method calculates the next attempt time using a backoff strategy with jitter.
        """
        next_attempt_at = _calculate_backoff_jitter()
        logger.info(f"Scheduling retry for message {id} at {next_attempt_at}")
        return await self.outbox_repo.schedule_retry(id, next_attempt_at)

    async def poll_messages(
        self,
        cmd: PollOutboxMessagesCmd,
    ) -> List[OutboxMessage]:
        """
        Polls for messages that are pending and ready to be processed. This method is intended to be called by a worker process.
        """
        return await self.outbox_repo.poll_messages(cmd)


def _calculate_backoff_jitter(base_delay: timedelta = timedelta(seconds=5)) -> datetime:
    """Calculates the next attempt time with jitter."""
    jitter = timedelta(seconds=random.randint(0, 60))
    return now() + base_delay + jitter
