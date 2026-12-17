"""ORM model for notifications."""

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Notification(Base):
    """Tells a client that the status of their parcel changed.

    The status, date and client are not repeated here: they come from the
    status_history row and its parcel.
    """

    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(primary_key=True)
    status_history_id: Mapped[int] = mapped_column(
        ForeignKey("status_history.id"), unique=True
    )
    is_read: Mapped[bool] = mapped_column(default=False)
