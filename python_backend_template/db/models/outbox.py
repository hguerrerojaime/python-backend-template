from uuid_extensions import uuid7
from uuid import UUID
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON, DateTime
from python_backend_template.db.models.base import BaseModel


class OutboxModel(BaseModel):
    """Represents an outbox message in the system."""

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid7)
    payload: Mapped[str] = mapped_column(JSON, nullable=False)
    subject: Mapped[str] = mapped_column(nullable=False)
    processed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(nullable=False)
    attempt_number: Mapped[int] = mapped_column(default=1, nullable=False)
    max_attempts: Mapped[int] = mapped_column(default=25, nullable=False)
    expected_process_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )
