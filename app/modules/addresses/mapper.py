"""Convert address models to API schemas."""

from app.modules.addresses.models import Address
from app.modules.addresses.schemas import AddressRead


def to_address_read(address: Address) -> AddressRead:
    """Convert an address to its API representation, without its owner."""
    return AddressRead(
        id=address.id,
        label=address.label,
        street=address.street,
        city=address.city,
        postal_code=address.postal_code,
        is_active=address.is_active,
    )
