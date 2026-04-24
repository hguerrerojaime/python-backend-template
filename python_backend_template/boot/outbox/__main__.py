import asyncio
from python_backend_template.boot.outbox.app import create_app
from python_backend_template.common.app import lifecycle
from python_backend_template.common.container import Container
from python_backend_template.domain.outbox import OutboxMessage
from python_backend_template.boot.outbox.outbox_engine import OutboxEngine


async def _handle_message(message: OutboxMessage, container: Container):
    handler = container.aw.outbox__subject_handlers().get(message.subject.value)
    if handler is None:
        raise ValueError(f"No handler found for subject {message.subject}")
    await handler(message)


async def main():
    """Main entry point for the outbox engine."""
    async with lifecycle(create_app()) as container:
        engine: OutboxEngine = container.aw.outbox_engine()
        await engine.run(lambda message: _handle_message(message, container))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
