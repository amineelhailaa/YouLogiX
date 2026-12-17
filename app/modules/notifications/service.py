"""Business rules for notifications."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.service import BaseService
from app.modules.clients.service import ClientService
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationDetails, NotificationRepository


class NotificationService(BaseService):
    """Operations on notifications, which are private to one client.

    The reading methods take the client's id, so a notification can never be
    reached through another client.
    """

    def __init__(self, db: Session, client_service: ClientService) -> None:
        super().__init__(db)
        self.notifications = NotificationRepository(db)
        self.client_service = client_service

    def list(
        self, client_id: int, offset: int, limit: int
    ) -> tuple[Sequence[NotificationDetails], int]:
        """Return one page of the client's notifications and how many they have."""
        self.client_service.get(client_id)
        return (
            self.notifications.list_by_client(client_id, offset, limit),
            self.notifications.count_by_client(client_id),
        )

    def count_unread(self, client_id: int) -> int:
        """Return how many notifications the client has not read yet."""
        self.client_service.get(client_id)
        return self.notifications.count_by_client(client_id, unread_only=True)

    def mark_as_read(self, client_id: int, notification_id: int) -> NotificationDetails:
        """Mark one of the client's notifications as read. Doing it twice is fine.

        Raises NotFoundError if it does not exist or belongs to another client.
        """
        details = self.notifications.get_by_client(client_id, notification_id)
        if details is None:
            raise NotFoundError(f"Notification {notification_id} not found")
        details[0].is_read = True
        self.db.commit()
        return details

    def notify(self, status_history_id: int) -> Notification:
        """Tell the client about a status change.

        Does not commit: the caller saves the status change and its notification
        together.
        """
        return self.notifications.add(Notification(status_history_id=status_history_id))
