from dependency_injector.wiring import inject, Provide
from python_backend_template.components.service.foo_service import FooService
from fastapi import APIRouter, Depends

router = APIRouter(tags=["home"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/foo")
@inject
async def foo(
    foo_service: FooService = Depends(Provide["aw.foo_service"]),
) -> dict[str, str]:
    message = await foo_service.say_hello()

    return {"message": message}
