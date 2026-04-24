from uuid_extensions import uuid7
from uuid import UUID
from sqlalchemy.orm import Mapped, mapped_column
from python_backend_template.db.models.base import BaseModel


class UserModel(BaseModel):
    """Represents a user in the system."""

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
