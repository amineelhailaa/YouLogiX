"""Database access for addresses."""

from collections.abc import Sequence

from sqlalchemy import or_, select

from app.core.repository import BaseRepository
from app.modules.addresses.models import Address
from app.modules.recipients.models import Recipient


class AddressRepository(BaseRepository[Address]):
    """Queries on the addresses table. Never commits: the service does.

    get_by_id() also returns inactive addresses, because existing parcels may
    still use them.
    """

    model = Address

    def get_active_for_client(self, client_id: int, address_id: int) -> Address | None:
        """Return an active address of the client or of one of their recipients."""
        query = select(Address).where(
            Address.id == address_id,
            Address.is_active,
            or_(
                Address.client_id == client_id,
                Address.recipient_id.in_(
                    select(Recipient.id).where(Recipient.owner_client_id == client_id)
                ),
            ),
        )
        return self.db.scalar(query)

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
