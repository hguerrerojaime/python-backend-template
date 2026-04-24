from dependency_injector.wiring import inject, Provide
from python_backend_template.di import singleton
from python_backend_template.components.repo.user_repo import UserRepo
from python_backend_template.components.service.outbox_service import OutboxService, outbox_cmd
from python_backend_template.domain.outbox import Subject
from python_backend_template.domain.user import User, RegisterUserCmd


@singleton()
class UserService:
    user_repo: UserRepo
    outbox_service: OutboxService

    @inject
    def __init__(
        self,
        user_repo: UserRepo = Provide["aw.user_repo"],
        outbox_service: OutboxService = Provide["aw.outbox_service"],
    ):
        self.user_repo = user_repo
        self.outbox_service = outbox_service

    async def register_user(self, cmd: RegisterUserCmd) -> User:
        user: User = await self.user_repo.create_user(cmd)
        await self.outbox_service.submit_message(
            outbox_cmd(
                Subject.USER_REGISTERED,
                {"id": str(user.id), "email": user.email},
            )
        )
        return user
