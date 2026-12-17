"""Business rules for addresses."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.service import BaseService
from app.modules.addresses.models import Address
from app.modules.addresses.repository import AddressRepository
from app.modules.addresses.schemas import AddressCreate
from app.modules.clients.service import ClientService
from app.modules.recipients.service import RecipientService


class AddressService(BaseService):
    """Operations on the addresses of a client and of their recipients.

    An address is never edited: replace() creates a new one and turns off the
    old one, so each parcel keeps the address it was sent to.
    """

    def __init__(
        self, db: Session, client_service: ClientService, recipient_service: RecipientService
    ) -> None:
        super().__init__(db)
        self.addresses = AddressRepository(db)
        self.client_service = client_service
        self.recipient_service = recipient_service

    def get(self, client_id: int, address_id: int) -> Address:
        """Return an active address of the client or of one of their recipients.

        Raises NotFoundError if it does not exist, is turned off or belongs to
        someone else.
        """
        address = self.addresses.get_active_for_client(client_id, address_id)
        if address is None:
            raise NotFoundError(f"Address {address_id} not found")
        return address

    def get_used_by_parcel(self, address_id: int) -> Address:
        """Return the address of a parcel, even if it was turned off since.

        Does not check the owner: only call it with an id read from a parcel.
        """
        address = self.addresses.get_by_id(address_id)
        if address is None:
            raise NotFoundError(f"Address {address_id} not found")
        return address

    def list_for_client(self, client_id: int) -> Sequence[Address]:
        """Return the client's own active addresses."""
        self.client_service.get(client_id)
        return self.addresses.list_by_client(client_id)

    def list_for_recipient(self, client_id: int, recipient_id: int) -> Sequence[Address]:
        """Return the active addresses of one of the client's recipients."""
        self.recipient_service.get(client_id, recipient_id)
        return self.addresses.list_by_recipient(recipient_id)

    def create_for_client(self, client_id: int, data: AddressCreate) -> Address:
        """Add an address to the client, to pick up parcels."""
        self.client_service.get(client_id)
        address = self.addresses.add(Address(**data.model_dump(), client_id=client_id))
        self.db.commit()
        return address

    def create_for_recipient(
        self, client_id: int, recipient_id: int, data: AddressCreate
    ) -> Address:
        """Add an address to one of the client's recipients, to deliver parcels."""
        self.recipient_service.get(client_id, recipient_id)
        address = self.addresses.add(Address(**data.model_dump(), recipient_id=recipient_id))
        self.db.commit()
        return address

    def replace(self, client_id: int, address_id: int, data: AddressCreate) -> Address:
        """Create the new address for the same owner and turn off the old one.

        Both changes are saved together or not at all.
        """
        old = self.get(client_id, address_id)
        new = self.addresses.add(
            Address(
                **data.model_dump(), client_id=old.client_id, recipient_id=old.recipient_id
            )
        )
        self.addresses.delete(old)
        self.db.commit()
        return new

    def turn_off(self, client_id: int, address_id: int) -> None:
        """Stop using an address. Parcels that already use it keep it."""
        self.addresses.delete(self.get(client_id, address_id))
        self.db.commit()
