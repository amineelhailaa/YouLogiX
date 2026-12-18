"""HTTP routes for the notifications of a client."""

from fastapi import APIRouter

from app.core.pagination import Page, PageQuery
from app.modules.clients.dependencies import AccessibleClientId
from app.modules.notifications.dependencies import NotificationServiceDep
from app.modules.notifications.mapper import to_notification_read
from app.modules.notifications.schemas import NotificationRead, UnreadCount

# A manager may use any client_id, a sender only their own.
router = APIRouter(prefix="/clients/{client_id}/notifications", tags=["notifications"])


@router.get("")
def list_notifications(
    client_id: AccessibleClientId, page: PageQuery, service: NotificationServiceDep
) -> Page[NotificationRead]:
    """List the client's notifications, newest first."""
    notifications, total = service.list(client_id, page.offset, page.limit)
    return Page(
        items=[to_notification_read(*details) for details in notifications],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/unread-count")
def count_unread_notifications(
    client_id: AccessibleClientId, service: NotificationServiceDep
) -> UnreadCount:
    """Return how many notifications the client has not read yet."""
    return UnreadCount(unread=service.count_unread(client_id))


@router.post("/{notification_id}/read")
def mark_notification_as_read(
    client_id: AccessibleClientId, notification_id: int, service: NotificationServiceDep
) -> NotificationRead:
    """Mark one notification as read."""
    return to_notification_read(*service.mark_as_read(client_id, notification_id))
