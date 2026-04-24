from dependency_injector import containers, providers
from python_backend_template.db import create_engine
from python_backend_template.di import defaults
from python_backend_template.common.settings import SETTINGS
from python_backend_template.common.utils import parse_bool
from temporalio.client import Client
from temporalio.contrib.pydantic import pydantic_data_converter
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker


class Container(containers.DeclarativeContainer):
    """Dependency injection container for the application."""

    config = providers.Configuration(strict=True, default=defaults(SETTINGS))

    temporal = providers.Resource(
        Client.connect,
        target_host=config.temporal__target,
        namespace=config.temporal__namespace,
        data_converter=pydantic_data_converter,
    )

    db_engine = providers.Resource(
        create_engine,
        url=config.database__dsn,
        echo=config.database__echo.as_(parse_bool),
    )

    db_session_factory = providers.Resource(
        async_sessionmaker,
        bind=db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
