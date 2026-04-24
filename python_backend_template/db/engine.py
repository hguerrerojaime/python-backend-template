from collections.abc import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine


async def create_engine(url: str, echo: bool) -> AsyncIterator[AsyncEngine]:
    """Create an asynchronous SQLAlchemy engine."""
    engine = create_async_engine(url, echo=echo, pool_pre_ping=True)
    try:
        yield engine
    finally:
        await engine.dispose()
