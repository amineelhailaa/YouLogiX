"""Convert notification models to API schemas."""

from app.modules.notifications.models import Notification
from app.modules.notifications.schemas import NotificationRead
from app.modules.parcels.models import Parcel, StatusHistory


def to_notification_read(
    notification: Notification, entry: StatusHistory, parcel: Parcel
) -> NotificationRead:
    """Convert a notification to its API representation.

    Args:
        notification: The notification itself.
        entry: The status change that triggered it.
        parcel: The parcel whose status changed.
    """
    return NotificationRead(
        id=notification.id,
        parcel_id=parcel.id,
        tracking_number=parcel.tracking_number,
        status=entry.status,
        timestamp=entry.timestamp,
        is_read=notification.is_read,
    )
