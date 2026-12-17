"""FastAPI dependencies of the couriers module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.couriers.service import CourierService
from app.modules.zones.dependencies import ZoneServiceDep


def get_courier_service(db: DbSession, zone_service: ZoneServiceDep) -> CourierService:
    """Build the service. Both services share the session of the request."""
    return CourierService(db, zone_service)


# Shortcut for route parameters: def route(service: CourierServiceDep)
CourierServiceDep = Annotated[CourierService, Depends(get_courier_service)]
