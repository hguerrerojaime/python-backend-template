from pydantic import BaseModel
from uuid import UUID


class RegisterUserCmd(BaseModel):
    email: str


class User(BaseModel):
    id: UUID
    email: str
