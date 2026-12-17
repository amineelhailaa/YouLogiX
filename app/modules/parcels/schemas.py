"""API input and output schemas for parcels.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

from app.core.schemas import PartialUpdate, Text
from app.modules.parcels.enums import ParcelPriority, ParcelStatus

# Kilograms. The limits match the database column.
Weight = Annotated[Decimal, Field(gt=0, max_digits=8, decimal_places=2)]


class ParcelCreateByClient(BaseModel):
    """Delivery request made by a client, who is always the sender."""

    description: Text
    weight: Weight
    priority: ParcelPriority = ParcelPriority.NORMAL
    recipient_id: int
    pickup_address_id: int
    delivery_address_id: int


class ParcelCreateByManager(ParcelCreateByClient):
    """Parcel created by a manager, who chooses the sender."""

    client_id: int


class ParcelUpdate(PartialUpdate):
    """Partial update: only the fields sent are changed."""

    description: Text | None = None
    weight: Weight | None = None
    priority: ParcelPriority | None = None
    delivery_address_id: int | None = None


class ParcelAssign(BaseModel):
    """Courier to assign to a parcel."""

    courier_id: int


class ParcelZoneUpdate(BaseModel):
    """Zone to move a parcel to, when its own zone is turned off."""

    zone_id: int


class ParcelStatusUpdate(BaseModel):
    """New status of a parcel."""

    status: ParcelStatus


class ParcelRead(BaseModel):
    """Parcel returned by the API."""

    id: int
    tracking_number: str
    description: str
    weight: Decimal
    status: ParcelStatus
    priority: ParcelPriority
    client_id: int
    recipient_id: int
    pickup_address_id: int
    delivery_address_id: int
    zone_id: int
    courier_id: int | None
    created_at: datetime
    updated_at: datetime


class StatusHistoryRead(BaseModel):
    """Status change, with the user who made it."""

    id: int
    status: ParcelStatus
    actor_user_id: int
    timestamp: datetime


# Public schemas: anyone with the tracking number sees them, so they contain no
# name, phone number, address or internal id.
class TrackingStep(BaseModel):
    """Status reached by a parcel."""

    status: ParcelStatus
    timestamp: datetime


class ParcelTracking(BaseModel):
    """Public tracking information of a parcel."""

    tracking_number: str
    status: ParcelStatus
    destination_city: str
    history: list[TrackingStep]
