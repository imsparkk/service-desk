import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TicketHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    history_uuid: uuid.UUID
    field_name: str
    old_value: str | None
    new_value: str | None
    created_at: datetime
    ticket_uuid: uuid.UUID
    changed_by_uuid: uuid.UUID