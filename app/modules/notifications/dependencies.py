"""FastAPI dependencies of the notifications module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.notifications.service import NotificationService


def get_notification_service(
    db: DbSession, client_service: ClientServiceDep
) -> NotificationService:
    """Build the service. Both services share the session of the request."""
    return NotificationService(db, client_service)


# Shortcut for route parameters: def route(service: NotificationServiceDep)
NotificationServiceDep = Annotated[NotificationService, Depends(get_notification_service)]
