"""Convert courier models to API schemas."""

from app.modules.couriers.models import Courier, CourierZone
from app.modules.couriers.schemas import CourierRead, CourierZoneRead


def to_courier_read(courier: Courier) -> CourierRead:
    """Convert a courier to its API representation."""
    return CourierRead(
        id=courier.id,
        user_id=courier.user_id,
        last_name=courier.last_name,
        first_name=courier.first_name,
        phone=courier.phone,
        vehicle=courier.vehicle,
        is_active=courier.is_active,
    )


def to_courier_zone_read(link: CourierZone) -> CourierZoneRead:
    """Convert a courier's link to a zone to its API representation."""
    return CourierZoneRead(
        courier_id=link.courier_id,
        zone_id=link.zone_id,
        is_active=link.is_active,
    )
