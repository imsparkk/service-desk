from enum import StrEnum


class UserRole(StrEnum):
    USER = "user"
    PERFORMER = "performer"
    ADMIN = "admin"


class TicketStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    ON_REVIEW = "on_review"
    CLOSED = "closed"
    REJECTED = "rejected"


class TicketPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"