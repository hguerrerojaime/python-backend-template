import asyncio
from contextlib import asynccontextmanager
from python_backend_template.common.container import Container, SETTINGS
from typing import Set
from loguru import logger
import sys
from python_backend_template.di import Autowire, configure
from dependency_injector.providers import Configuration


DEFAULT_COMPONENT_MODULES = {"python_backend_template.components"}


def create_app(
    scan_modules: Set[str] = DEFAULT_COMPONENT_MODULES,
    wiring_modules: Set[str] = DEFAULT_COMPONENT_MODULES,
) -> Container:
    """Build and configure the application container."""

    container = Container()
    Autowire(
        container,
        scan_modules=scan_modules,
        wiring_modules=wiring_modules,
    ).boot()

    configure(container.config, SETTINGS)
    _configure_logging(container.config)

    return container


@asynccontextmanager
async def lifecycle(container: Container):
    await container.init_resources()
    try:
        logger.info("Application lifecycle initialized successfully.")
        yield container
    finally:
        logger.info("Shutting down application lifecycle...")
        try:
            await container.shutdown_resources()
        except asyncio.CancelledError:
            # Ctrl+C can cancel teardown; ignore to keep shutdown noise-free.
            pass


def _configure_logging(config: Configuration) -> None:
    if config.environment() != "local":
        logger.remove()
        logger.add(
            sys.stderr,
            level=config.log__level(),
            serialize=True,
        )
