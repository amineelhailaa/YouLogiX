"""ORM model for user accounts."""

from datetime import datetime

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.modules.auth.enums import UserRole


class User(Base):
    """Login account. Personal details are stored in clients or couriers."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Always saved in lowercase, so the same email cannot be registered twice.
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[UserRole] = mapped_column(Enum(UserRole, native_enum=False, length=20))
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
