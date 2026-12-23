import uuid

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=80)


class CategoryUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=80)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    category_uuid: uuid.UUID
    name: str