"""Database access for notifications."""

from collections.abc import Sequence

from sqlalchemy import func, select

from app.core.repository import BaseRepository
from app.modules.notifications.models import Notification
from app.modules.parcels.models import Parcel, StatusHistory


class NotificationRepository(BaseRepository[Notification]):
    """Queries on the notifications table. Never commits: the service does."""

    model = Notification

    def list_by_client(self, client_id: int, offset: int, limit: int) -> Sequence[Notification]:
        """Return one page of a client's notifications, newest first."""
        query = (
            select(Notification)
            .join(StatusHistory, StatusHistory.id == Notification.status_history_id)
            .join(Parcel, Parcel.id == StatusHistory.parcel_id)
            .where(Parcel.client_id == client_id)
            .order_by(StatusHistory.timestamp.desc(), Notification.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.scalars(query).all()

    def count_by_client(self, client_id: int, unread_only: bool = False) -> int:
        """Return how many notifications a client has, or only the unread ones."""
        query = (
            select(func.count())
            .select_from(Notification)
            .join(StatusHistory, StatusHistory.id == Notification.status_history_id)
            .join(Parcel, Parcel.id == StatusHistory.parcel_id)
            .where(Parcel.client_id == client_id)
        )
        if unread_only:
            query = query.where(Notification.is_read.is_(False))
        return self.db.scalar(query) or 0
