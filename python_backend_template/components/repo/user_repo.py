from sqlalchemy.ext.asyncio import AsyncSession
from python_backend_template.di import singleton
from python_backend_template.db import transaction
from python_backend_template.db.models.user import UserModel
from python_backend_template.domain.user import User, RegisterUserCmd


@singleton()
class UserRepo:
    """Repository for managing user data."""

    @transaction.inject
    async def create_user(self, cmd: RegisterUserCmd, session: AsyncSession) -> User:
        """Create a new user with the given email."""
        user = UserModel(email=cmd.email)
        session.add(user)
        await session.flush()  # Ensure the user gets an ID
        return User(id=user.id, email=user.email)

    @transaction.inject
    async def get_user_by_email(self, email: str, session: AsyncSession) -> User:
        """Retrieve a user by their email."""
        result = await session.execute(session.query(UserModel).filter_by(email=email))
        user: UserModel = result.scalar_one_or_none()
        if user is None:
            return None
        return User(id=user.id, email=user.email)
