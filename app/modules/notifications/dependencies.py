"""FastAPI dependencies of the notifications module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.notifications.service import NotificationService


def get_notification_service(db: DbSession) -> NotificationService:
    """Build the service with the session of the current request."""
    return NotificationService(db)


# Shortcut for route parameters: def route(service: NotificationServiceDep)
NotificationServiceDep = Annotated[NotificationService, Depends(get_notification_service)]
