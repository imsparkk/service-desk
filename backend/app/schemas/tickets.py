import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from backend.app.models.enums import TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    topic: str = Field(min_length=3, max_length=100)
    description: str = Field(min_length=10, max_length=1200)
    category_uuid: uuid.UUID


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ticket_uuid: uuid.UUID
    status: TicketStatus
    topic: str
    description: str
    priority: TicketPriority
    created_at: datetime | None
    updated_at: datetime | None
    closed_at: datetime | None
    performer_uuid: uuid.UUID | None
    author_uuid: uuid.UUID
    category_uuid: uuid.UUID


class TicketUpdate(BaseModel):
    topic: str | None = Field(default=None, min_length=3, max_length=100)
    description: str | None = Field(default=None, min_length=10, max_length=1200)


class TicketAssign(BaseModel):
    performer_uuid: uuid.UUID


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketPriorityUpdate(BaseModel):
    priority: TicketPriority