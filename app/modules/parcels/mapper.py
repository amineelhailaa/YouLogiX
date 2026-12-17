"""Convert parcel and status history models to API schemas."""

from collections.abc import Sequence

from app.modules.parcels.models import Parcel, StatusHistory
from app.modules.parcels.schemas import (
    ParcelRead,
    ParcelTracking,
    StatusHistoryRead,
    TrackingStep,
)


def to_parcel_read(parcel: Parcel) -> ParcelRead:
    """Convert a parcel to its API representation."""
    return ParcelRead(
        id=parcel.id,
        tracking_number=parcel.tracking_number,
        description=parcel.description,
        weight=parcel.weight,
        status=parcel.status,
        priority=parcel.priority,
        client_id=parcel.client_id,
        recipient_id=parcel.recipient_id,
        pickup_address_id=parcel.pickup_address_id,
        delivery_address_id=parcel.delivery_address_id,
        zone_id=parcel.zone_id,
        courier_id=parcel.courier_id,
        created_at=parcel.created_at,
        updated_at=parcel.updated_at,
    )


def to_status_history_read(entry: StatusHistory) -> StatusHistoryRead:
    """Convert a status change to its API representation."""
    return StatusHistoryRead(
        id=entry.id,
        status=entry.status,
        actor_user_id=entry.actor_user_id,
        timestamp=entry.timestamp,
    )


def to_parcel_tracking(
    parcel: Parcel, destination_city: str, history: Sequence[StatusHistory]
) -> ParcelTracking:
    """Build the public tracking page of a parcel.

    Anyone with the tracking number can see the result: never add a name, phone
    number, address or internal id.

    Args:
        parcel: The parcel being tracked.
        destination_city: City of the delivery address.
        history: Status changes of the parcel, oldest first.
    """
    return ParcelTracking(
        tracking_number=parcel.tracking_number,
        status=parcel.status,
        destination_city=destination_city,
        history=[
            TrackingStep(status=entry.status, timestamp=entry.timestamp) for entry in history
        ],
    )
