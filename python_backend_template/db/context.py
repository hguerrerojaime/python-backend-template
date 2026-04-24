from contextvars import ContextVar
from sqlalchemy.ext.asyncio import AsyncSession

_session: ContextVar[AsyncSession | None] = ContextVar("session", default=None)


def get_session() -> AsyncSession | None:
    """Returns the active SQLAlchemy session from the current execution context."""
    return _session.get()


def set_session(session: AsyncSession) -> None:
    """Sets the active SQLAlchemy session in the current execution context."""
    _session.set(session)
