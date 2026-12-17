"""Order of the parcel statuses."""

from app.modules.parcels.enums import ParcelStatus

# A status can only move to the next step: no skipping and no going back.
NEXT_STATUS: dict[ParcelStatus, ParcelStatus] = {
    ParcelStatus.CREATED: ParcelStatus.COLLECTED,
    ParcelStatus.COLLECTED: ParcelStatus.IN_STOCK,
    ParcelStatus.IN_STOCK: ParcelStatus.IN_TRANSIT,
    ParcelStatus.IN_TRANSIT: ParcelStatus.DELIVERED,
}


def can_change_status(current: ParcelStatus, new: ParcelStatus) -> bool:
    """Return True if new is the step right after current."""
    return NEXT_STATUS.get(current) == new
