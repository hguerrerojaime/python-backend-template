from uuid import UUID
from typing import Any, Optional
from datetime import datetime
from pydantic import BaseModel
from enum import Enum


class Subject(Enum):
    USER_REGISTERED = "user.registered"


class Status(Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


class SubmitOutboxMessageCmd(BaseModel):
    subject: Subject
    payload: Any


class PollOutboxMessagesCmd(BaseModel):
    limit: int = 100


class OutboxMessage(BaseModel):
    id: UUID
    subject: Subject
    payload: Any
    processed_at: Optional[datetime]
    expected_process_at: Optional[datetime]
    status: Status
    attempt_number: int
    max_attempts: int
