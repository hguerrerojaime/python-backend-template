import asyncio
from loguru import logger
from typing import Callable, Awaitable
from dependency_injector.wiring import Provide, inject
from sqlalchemy.ext.asyncio import async_sessionmaker
from python_backend_template.components.service.outbox_service import OutboxService
from python_backend_template.db import transaction
from python_backend_template.db.context import set_session
from python_backend_template.di.decorators import singleton
from python_backend_template.domain.outbox import OutboxMessage, PollOutboxMessagesCmd


MessageHandler = Callable[[OutboxMessage], Awaitable[None]]


@singleton()
class OutboxEngine:
    """The Engine class is responsible for running the application."""

    outbox_service: OutboxService
    session_factory: async_sessionmaker
    min_sleep: float
    max_sleep: float
    poll_limit: int

    @inject
    def __init__(
        self,
        outbox_service: OutboxService = Provide["aw.outbox_service"],
        session_factory: async_sessionmaker = Provide["db_session_factory"],
        min_sleep: float = Provide["config.outbox__min_sleep"],
        max_sleep: float = Provide["config.outbox__max_sleep"],
        poll_limit: int = Provide["config.outbox__poll_limit"],
    ):
        self.outbox_service = outbox_service
        self.session_factory = session_factory
        self.min_sleep = float(min_sleep)
        self.max_sleep = float(max_sleep)
        self.poll_limit = int(poll_limit)

    async def run(self, message_handler: MessageHandler) -> None:
        """Run the application."""
        logger.info("Starting outbox engine")
        sleep = self.min_sleep
        max_sleep = self.max_sleep
        while True:
            processed = await self._poll_and_process(message_handler)
            if not processed:
                logger.debug(f"No messages to process, sleeping for {sleep} seconds")
                await asyncio.sleep(sleep)
                sleep = min(sleep * 2, max_sleep)
            else:
                sleep = self.min_sleep

    async def _poll_and_process(self, message_handler: MessageHandler) -> bool:
        """Poll for pending messages and process each one sequentially within a single transaction.

        Returns True if any messages were processed, False if the queue was empty.
        """
        async with (await self.session_factory)() as session:
            set_session(session)
            try:
                async with transaction.wrap():
                    messages = await self.outbox_service.poll_messages(
                        PollOutboxMessagesCmd(limit=self.poll_limit)
                    )
                    if not messages:
                        return False
                    for message in messages:
                        logger.bind(message_id=message.id).info(
                            f"Processing message {message.id}"
                        )
                        try:
                            await message_handler(message)
                            await self.outbox_service.mark_as_processed(message.id)
                        except Exception as e:
                            if message.attempt_number > message.max_attempts:
                                logger.bind(message_id=message.id).error(
                                    f"Failed to process message: {e}, marking as failed"
                                )
                                await self.outbox_service.mark_as_failed(message.id)
                            else:
                                logger.bind(message_id=message.id).error(
                                    f"Failed to process message: {e}, scheduling retry"
                                )
                                await self.outbox_service.schedule_retry(message.id)
                    return True
            finally:
                set_session(None)
