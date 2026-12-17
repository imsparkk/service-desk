from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from backend.app.models.enums import UserRole


class CreateUser(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=32)

class UserResponse(BaseModel):
    user_uuid: UUID
    email: EmailStr
    role: UserRole

    model_config = {"from_attributes": True}