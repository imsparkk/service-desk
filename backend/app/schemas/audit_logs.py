import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    log_uuid: uuid.UUID
    action: str
    entity_type: str
    details: dict[str, Any]
    created_at: datetime
    user_uuid: uuid.UUID | None