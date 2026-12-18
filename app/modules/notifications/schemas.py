"""API input and output schemas for notifications.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from datetime import datetime

from pydantic import BaseModel

from app.modules.parcels.enums import ParcelStatus


class NotificationRead(BaseModel):
    """Notification returned by the API."""

    id: int
    parcel_id: int
    tracking_number: str
    status: ParcelStatus
    timestamp: datetime
    is_read: bool


class UnreadCount(BaseModel):
    """Number of notifications the client has not read yet."""

    unread: int
