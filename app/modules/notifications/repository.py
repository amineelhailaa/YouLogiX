"""Database access for notifications."""

from collections.abc import Sequence

from sqlalchemy import Select, func, select

from app.core.repository import BaseRepository
from app.modules.notifications.models import Notification
from app.modules.parcels.models import Parcel, StatusHistory

# A notification with the status change that triggered it and the parcel.
type NotificationDetails = tuple[Notification, StatusHistory, Parcel]


class NotificationRepository(BaseRepository[Notification]):
    """Queries on the notifications table. Never commits: the service does."""

    model = Notification

    def get_by_client(self, client_id: int, notification_id: int) -> NotificationDetails | None:
        """Return the client's notification, or None if it is not theirs."""
        query = self._select_details(client_id).where(Notification.id == notification_id)
        return self.db.execute(query).tuples().one_or_none()

    def list_by_client(
        self, client_id: int, offset: int, limit: int
    ) -> Sequence[NotificationDetails]:
        """Return one page of a client's notifications, newest first."""
        query = (
            self._select_details(client_id)
            .order_by(StatusHistory.timestamp.desc(), Notification.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.db.execute(query).tuples().all()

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

    @staticmethod
    def _select_details(client_id: int) -> Select[NotificationDetails]:
        """Select a client's notifications with everything needed to show them.

        One query loads the three objects, instead of two more per notification.
        """
        return (
            select(Notification, StatusHistory, Parcel)
            .join(StatusHistory, StatusHistory.id == Notification.status_history_id)
            .join(Parcel, Parcel.id == StatusHistory.parcel_id)
            .where(Parcel.client_id == client_id)
        )
