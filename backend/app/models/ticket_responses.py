import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import UUID, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.tickets import TicketsORM
    from backend.app.models.users import UsersORM


class TicketResponsesORM(Base):
    __tablename__ = "ticket_responses"

    response_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    response_text: Mapped[str] = mapped_column(String(2000), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC))

    ticket_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("tickets.ticket_uuid", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    performer_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_uuid"), nullable=False, index=True)

    ticket: Mapped["TicketsORM"] = relationship(back_populates="response")
    performer: Mapped["UsersORM"] = relationship(back_populates="ticket_responses")