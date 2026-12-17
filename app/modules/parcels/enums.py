"""Fixed lists of values used by parcels."""

from enum import StrEnum


class ParcelStatus(StrEnum):
    """Steps of a delivery, in order."""

    CREATED = "CREATED"
    COLLECTED = "COLLECTED"
    IN_STOCK = "IN_STOCK"
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"


class ParcelPriority(StrEnum):
    """Delivery priority."""

    NORMAL = "NORMAL"
    EXPRESS = "EXPRESS"
    URGENT = "URGENT"
