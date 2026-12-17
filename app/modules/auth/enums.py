"""Fixed lists of values used by auth."""

from enum import StrEnum


class UserRole(StrEnum):
    """What a user is allowed to do."""

    MANAGER = "MANAGER"  # logistics manager
    COURIER = "COURIER"
    SENDER = "SENDER"
