import inspect
from contextlib import asynccontextmanager
from typing import AsyncIterator
from python_backend_template.db.context import (
    get_session as _get_session,
)

from sqlalchemy.ext.asyncio import AsyncSession


@asynccontextmanager
async def wrap() -> AsyncIterator[AsyncSession]:
    """Creates a transaction scope or reuses the existing one if present."""
    session = _get_session()

    if session is None:
        raise RuntimeError("No active database session found in context.")

    if session.in_transaction():
        yield session
        return

    async with session.begin():
        yield session


def inject(fn):
    """Decorator to inject the current SQLAlchemy session into a function."""

    signature = inspect.signature(fn)

    async def wrapper(*args, **kwargs):
        explicit_session = kwargs.get("session")
        if explicit_session is None:
            try:
                bound = signature.bind_partial(*args, **kwargs)
            except TypeError:
                bound = None

            if bound is not None:
                explicit_session = bound.arguments.get("session")

        if explicit_session is not None:
            return await fn(*args, **kwargs)

        session = _get_session()
        if session is None:
            raise RuntimeError("No active database session found in context.")

        return await fn(*args, session=session, **kwargs)

    return wrapper
