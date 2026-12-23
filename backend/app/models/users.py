import uuid
from typing import TYPE_CHECKING

from sqlalchemy import UUID, Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base
from backend.app.models.enums import UserRole

if TYPE_CHECKING:
    from backend.app.models.attachments import AttachmentsORM
    from backend.app.models.ticket_responses import TicketResponsesORM
    from backend.app.models.tickets import TicketsORM
    from backend.app.models.tickets_history import TicketsHistoryORM


class UsersORM(Base):
    __tablename__ = "users"

    user_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, name="user_role"), nullable=False, default=UserRole.USER)
    
    assigned_tickets: Mapped[list["TicketsORM"]] = relationship(back_populates="performer", foreign_keys="TicketsORM.performer_uuid")
    created_tickets: Mapped[list["TicketsORM"]] = relationship(back_populates="author", foreign_keys="TicketsORM.author_uuid")

    ticket_history: Mapped[list["TicketsHistoryORM"]] = relationship(back_populates="changed_by")
    attachments: Mapped[list["AttachmentsORM"]] = relationship(back_populates="author")

    ticket_responses: Mapped[list["TicketResponsesORM"]] = relationship(back_populates="performer")