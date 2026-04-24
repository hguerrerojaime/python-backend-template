from collections.abc import Awaitable, Callable
from fastapi import FastAPI, Request, Response
from sqlalchemy.ext.asyncio import async_sessionmaker
from python_backend_template.db.context import set_session


def register_db_session_middleware(
    app: FastAPI,
    session_factory: async_sessionmaker,
) -> None:
    @app.middleware("http")
    async def db_middleware(
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        async with session_factory() as session:
            set_session(session)
            try:
                return await call_next(request)
            finally:
                set_session(None)
