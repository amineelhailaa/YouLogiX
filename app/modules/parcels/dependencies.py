"""FastAPI dependencies of the parcels module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.addresses.dependencies import AddressServiceDep
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.couriers.dependencies import CourierServiceDep
from app.modules.notifications.dependencies import NotificationServiceDep
from app.modules.parcels.service import ParcelService
from app.modules.recipients.dependencies import RecipientServiceDep
from app.modules.zones.dependencies import ZoneServiceDep


def get_parcel_service(
    db: DbSession,
    client_service: ClientServiceDep,
    recipient_service: RecipientServiceDep,
    address_service: AddressServiceDep,
    zone_service: ZoneServiceDep,
    courier_service: CourierServiceDep,
    notification_service: NotificationServiceDep,
) -> ParcelService:
    """Build the service. All services share the session of the request."""
    return ParcelService(
        db,
        client_service,
        recipient_service,
        address_service,
        zone_service,
        courier_service,
        notification_service,
    )


# Shortcut for route parameters: def route(service: ParcelServiceDep)
ParcelServiceDep = Annotated[ParcelService, Depends(get_parcel_service)]
