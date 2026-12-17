"""FastAPI dependencies of the addresses module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.addresses.service import AddressService
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.recipients.dependencies import RecipientServiceDep


def get_address_service(
    db: DbSession, client_service: ClientServiceDep, recipient_service: RecipientServiceDep
) -> AddressService:
    """Build the service. All services share the session of the request."""
    return AddressService(db, client_service, recipient_service)


# Shortcut for route parameters: def route(service: AddressServiceDep)
AddressServiceDep = Annotated[AddressService, Depends(get_address_service)]
