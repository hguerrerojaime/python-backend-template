from fastapi import APIRouter, Depends
from dependency_injector.wiring import inject, Provide
from python_backend_template.components.service.user_service import UserService
from python_backend_template.domain.user import RegisterUserCmd, User
from python_backend_template.db import transaction


router = APIRouter(tags=["user"], prefix="/user")


@router.post("/")
@transaction.wrap()
@inject
async def create_user(
    cmd: RegisterUserCmd,
    user_service: UserService = Depends(Provide["aw.user_service"]),
) -> User:
    return await user_service.register_user(cmd)
