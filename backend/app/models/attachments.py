import uuid
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from sqlalchemy import UUID, BigInteger, CheckConstraint, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base

if TYPE_CHECKING:
    from backend.app.models.tickets import TicketsORM
    from backend.app.models.users import UsersORM


class AttachmentsORM(Base):
    __tablename__ = "attachments"
    __table_args__ = (
        CheckConstraint(
            "file_size > 0 AND file_size <= 10485760",
            name="check_file_size_limit"
        ),
    )

    attachment_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(UTC))

    ticket_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("tickets.ticket_uuid"), nullable=False, index=True)
    author_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_uuid"), nullable=False, index=True)

    ticket: Mapped["TicketsORM"] = relationship(back_populates="attachments")
    author: Mapped["UsersORM"] = relationship(back_populates="attachments")