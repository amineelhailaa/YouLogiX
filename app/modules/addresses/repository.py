"""Database access for addresses."""

from collections.abc import Sequence

from sqlalchemy import select

from app.core.repository import BaseRepository
from app.modules.addresses.models import Address


class AddressRepository(BaseRepository[Address]):
    """Queries on the addresses table. Never commits: the service does.

    get_by_id() also returns inactive addresses, because existing parcels may
    still use them.
    """

    model = Address

    def list_by_client(self, client_id: int) -> Sequence[Address]:
        """Return the active addresses of a client, sorted by label."""
        query = (
            select(Address)
            .where(Address.client_id == client_id, Address.is_active)
            .order_by(Address.label, Address.id)
        )
        return self.db.scalars(query).all()

    def list_by_recipient(self, recipient_id: int) -> Sequence[Address]:
        """Return the active addresses of a recipient, sorted by label."""
        query = (
            select(Address)
            .where(Address.recipient_id == recipient_id, Address.is_active)
            .order_by(Address.label, Address.id)
        )
        return self.db.scalars(query).all()

    def delete(self, entity: Address) -> None:
        """Turn the address off. The row is kept for the parcels that use it."""
        entity.is_active = False
        self.db.flush()
