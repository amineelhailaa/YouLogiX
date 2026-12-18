"""HTTP routes for the addresses of a client and of their recipients."""

from fastapi import APIRouter, status

from app.modules.addresses.dependencies import AddressServiceDep
from app.modules.addresses.mapper import to_address_read
from app.modules.addresses.schemas import AddressCreate, AddressRead
from app.modules.clients.dependencies import AccessibleClientId

# A manager may use any client_id, a sender only their own.
router = APIRouter(prefix="/clients/{client_id}", tags=["addresses"])


@router.post("/addresses", status_code=status.HTTP_201_CREATED)
def create_client_address(
    client_id: AccessibleClientId, data: AddressCreate, service: AddressServiceDep
) -> AddressRead:
    """Add a pickup address to the client."""
    return to_address_read(service.create_for_client(client_id, data))


@router.get("/addresses")
def list_client_addresses(
    client_id: AccessibleClientId, service: AddressServiceDep
) -> list[AddressRead]:
    """List the client's own active addresses."""
    return [to_address_read(address) for address in service.list_for_client(client_id)]


@router.post("/recipients/{recipient_id}/addresses", status_code=status.HTTP_201_CREATED)
def create_recipient_address(
    client_id: AccessibleClientId,
    recipient_id: int,
    data: AddressCreate,
    service: AddressServiceDep,
) -> AddressRead:
    """Add a delivery address to one of the client's recipients."""
    return to_address_read(service.create_for_recipient(client_id, recipient_id, data))


@router.get("/recipients/{recipient_id}/addresses")
def list_recipient_addresses(
    client_id: AccessibleClientId, recipient_id: int, service: AddressServiceDep
) -> list[AddressRead]:
    """List the active addresses of one of the client's recipients."""
    addresses = service.list_for_recipient(client_id, recipient_id)
    return [to_address_read(address) for address in addresses]


@router.get("/addresses/{address_id}")
def get_address(
    client_id: AccessibleClientId, address_id: int, service: AddressServiceDep
) -> AddressRead:
    """Return an active address of the client or of one of their recipients."""
    return to_address_read(service.get(client_id, address_id))


@router.post("/addresses/{address_id}/replace", status_code=status.HTTP_201_CREATED)
def replace_address(
    client_id: AccessibleClientId,
    address_id: int,
    data: AddressCreate,
    service: AddressServiceDep,
) -> AddressRead:
    """Create the new address and turn off the old one. Parcels keep the old one."""
    return to_address_read(service.replace(client_id, address_id, data))


@router.delete("/addresses/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
def turn_off_address(
    client_id: AccessibleClientId, address_id: int, service: AddressServiceDep
) -> None:
    """Stop using an address. Parcels that already use it keep it."""
    service.turn_off(client_id, address_id)
