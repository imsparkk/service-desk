import uuid

from sqlalchemy import UUID, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.app.models.base import Base
from backend.app.models.categories import CategoriesORM
from backend.app.models.users import UsersORM


class TicketsORM(Base):
    __tablename__ = "tickets"

    ticket_uuid: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status: Mapped[str] = mapped_column(String(40), nullable=False)
    topic: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(1200), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False)
    
    performer_uuid: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.user_uuid"), аnullable=True)
    performer: Mapped["UsersORM | None"] = relationship(back_populates="assigned_applications", foreign_keys=[performer_uuid])
    author_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.user_uuid"), nullable=False)
    author: Mapped["UsersORM"] = relationship(back_populates="created_applications", foreign_keys=[author_uuid])

    category: Mapped["CategoriesORM"] = relationship(back_populates="applications")
    category_uuid: Mapped[uuid.UUID] = mapped_column(ForeignKey("categories.category_uuid"), nullable=False)
