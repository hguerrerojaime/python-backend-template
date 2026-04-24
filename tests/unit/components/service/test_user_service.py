import asyncio
from unittest.mock import ANY, AsyncMock

from python_backend_template.components.service.user_service import UserService
from python_backend_template.components.repo.user_repo import UserRepo
from python_backend_template.components.service.outbox_service import OutboxService
from python_backend_template.domain.user import RegisterUserCmd, User


def test_register_user_delegates_to_repo() -> None:
    repo = AsyncMock(spec=UserRepo)
    cmd = RegisterUserCmd(email="user@example.com")
    expected = User.model_validate(
        {"id": "56f57e26-c358-4ebf-bc39-6f8bf0d54d57", "email": cmd.email}
    )
    repo.create_user.return_value = expected

    outbox = AsyncMock(spec=OutboxService)

    service = UserService(user_repo=repo, outbox_service=outbox)

    result = asyncio.run(service.register_user(cmd))

    assert result == expected
    repo.create_user.assert_awaited_once_with(cmd)
    outbox.submit_message.assert_awaited_once_with(ANY)
