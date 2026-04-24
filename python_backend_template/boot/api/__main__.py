import asyncio
import uvicorn
from fastapi import FastAPI
from python_backend_template.boot.api.app import create_app
from python_backend_template.common.app import lifecycle
from python_backend_template.boot.api.middlewares import register_db_session_middleware
from python_backend_template.boot.api.routes import router


async def main() -> None:
    async with lifecycle(create_app()) as container:
        app = FastAPI(title="Python Backend Template API", version="0.1.0")
        register_db_session_middleware(app, await container.db_session_factory())
        app.state.container = container
        app.include_router(router)
        server = uvicorn.Server(
            uvicorn.Config(
                app=app,
                host=container.config.host(),
                port=int(container.config.port.as_int()()),
                log_level=container.config.log__level().lower(),
            )
        )
        await server.serve()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
