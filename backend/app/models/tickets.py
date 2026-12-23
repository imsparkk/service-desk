import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import UUID, DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.attachments import AttachmentsORM
from backend.app.models.base import Base
from backend.app.models.enums import TicketPriority, TicketStatus

if TYPE_CHECKING:
    from backend.app.models.categories import CategoriesORM
    from backend.app.models.ticket_responses import TicketResponsesORM
    from backend.app.models.tickets_history import TicketsHistoryORM
    from backend.app.models.users import UsersORM


class TicketsORM(Base):
    __tablename__ = "tickets"

    ticket_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status: Mapped[TicketStatus] = mapped_column(Enum(TicketStatus, name="ticket_status"), nullable=False, default=TicketStatus.NEW)
    topic: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(1200), nullable=False)
    priority: Mapped[TicketPriority] = mapped_column(Enum(TicketPriority, name="ticket_priority"), nullable=False, default=TicketPriority.LOW)
    created_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    
    performer_uuid: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.user_uuid"), nullable=True, index=True)
    performer: Mapped["UsersORM | None"] = relationship(back_populates="assigned_tickets", foreign_keys=[performer_uuid])
    
    author_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_uuid"), nullable=False, index=True)
    author: Mapped["UsersORM"] = relationship(back_populates="created_tickets", foreign_keys=[author_uuid])

    category_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("categories.category_uuid"), nullable=False, index=True)
    category: Mapped["CategoriesORM"] = relationship(back_populates="tickets")

    history: Mapped[list["TicketsHistoryORM"]] = relationship(back_populates="ticket")
    
    attachments: Mapped[list["AttachmentsORM"]] = relationship(back_populates="ticket")

    response: Mapped["TicketResponsesORM | None"] = relationship(back_populates="ticket", uselist=False, cascade="all, delete-orphan")