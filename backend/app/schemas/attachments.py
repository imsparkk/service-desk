import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    attachment_uuid: uuid.UUID
    file_name: str
    file_size: int
    mime_type: str
    created_at: datetime
    ticket_uuid: uuid.UUID
    author_uuid: uuid.UUID