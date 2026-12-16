import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import UUID, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.tickets import TicketsORM
    from backend.app.models.users import UsersORM


class TicketsHistoryORM(Base):
    __tablename__ = "tickets_history"

    history_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_name: Mapped[str] = mapped_column(String(100), nullable=False)
    old_value: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    new_value: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    ticket_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("tickets.ticket_uuid"), nullable=False, index=True)
    changed_by_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_uuid"), nullable=False, index=True)

    ticket: Mapped["TicketsORM"] = relationship(back_populates="history")
    changed_by: Mapped["UsersORM"] = relationship(back_populates="ticket_history")