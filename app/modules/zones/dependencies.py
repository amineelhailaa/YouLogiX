"""FastAPI dependencies of the zones module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.zones.service import ZoneService


def get_zone_service(db: DbSession) -> ZoneService:
    """Build the service with the session of the current request."""
    return ZoneService(db)


# Shortcut for route parameters: def route(service: ZoneServiceDep)
ZoneServiceDep = Annotated[ZoneService, Depends(get_zone_service)]
