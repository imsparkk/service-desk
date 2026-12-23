import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from backend.app.models.enums import UserRole


class CreateUser(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=32)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_uuid: uuid.UUID
    email: EmailStr
    role: UserRole


class UserEmailUpdate(BaseModel):
    email: EmailStr


class UserPasswordUpdate(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=32)


class UserRoleUpdate(BaseModel):
    role: UserRole