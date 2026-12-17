"""Business rules for notifications."""

from sqlalchemy.orm import Session

from app.core.service import BaseService
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository


class NotificationService(BaseService):
    """Operations on notifications."""

    def __init__(self, db: Session) -> None:
        super().__init__(db)
        self.notifications = NotificationRepository(db)

    def notify(self, status_history_id: int) -> Notification:
        """Tell the client about a status change.

        Does not commit: the caller saves the status change and its notification
        together.
        """
        return self.notifications.add(Notification(status_history_id=status_history_id))
