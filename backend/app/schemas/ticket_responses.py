import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TicketResponseCreate(BaseModel):
    response_text: str = Field(min_length=1, max_length=2000)


class TicketResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    response_uuid: uuid.UUID
    ticket_uuid: uuid.UUID
    performer_uuid: uuid.UUID
    response_text: str
    created_at: datetime