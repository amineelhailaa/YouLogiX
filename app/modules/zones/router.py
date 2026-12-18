"""HTTP routes for delivery zones and their postal codes."""

from fastapi import APIRouter, status

from app.core.pagination import Page, PageQuery
from app.modules.auth.dependencies import ManagerOnly
from app.modules.zones.dependencies import ZoneServiceDep
from app.modules.zones.mapper import to_zone_postal_code_read, to_zone_read
from app.modules.zones.schemas import (
    ZoneCreate,
    ZonePostalCodeCreate,
    ZonePostalCodeRead,
    ZoneRead,
    ZoneUpdate,
)

router = APIRouter(prefix="/zones", tags=["zones"], dependencies=[ManagerOnly])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_zone(data: ZoneCreate, service: ZoneServiceDep) -> ZoneRead:
    """Create an active zone without postal codes."""
    return to_zone_read(service.create(data))


@router.get("")
def list_zones(page: PageQuery, service: ZoneServiceDep) -> Page[ZoneRead]:
    """List zones, active or not, sorted by name."""
    zones, total = service.list(page.offset, page.limit)
    return Page(
        items=[to_zone_read(zone) for zone in zones],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/{zone_id}")
def get_zone(zone_id: int, service: ZoneServiceDep) -> ZoneRead:
    """Return one zone."""
    return to_zone_read(service.get(zone_id))


@router.patch("/{zone_id}")
def update_zone(zone_id: int, data: ZoneUpdate, service: ZoneServiceDep) -> ZoneRead:
    """Change only the fields that are sent. Send is_active=true to turn a zone back on."""
    return to_zone_read(service.update(zone_id, data))


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def turn_off_zone(zone_id: int, service: ZoneServiceDep) -> None:
    """Turn the zone off. It is not deleted."""
    service.turn_off(zone_id)


@router.get("/{zone_id}/postal-codes")
def list_zone_postal_codes(zone_id: int, service: ZoneServiceDep) -> list[ZonePostalCodeRead]:
    """List the postal codes of the zone."""
    return [to_zone_postal_code_read(row) for row in service.list_postal_codes(zone_id)]


@router.post("/{zone_id}/postal-codes", status_code=status.HTTP_201_CREATED)
def add_zone_postal_code(
    zone_id: int, data: ZonePostalCodeCreate, service: ZoneServiceDep
) -> ZonePostalCodeRead:
    """Add a postal code to the zone."""
    return to_zone_postal_code_read(service.add_postal_code(zone_id, data.postal_code))


@router.delete("/{zone_id}/postal-codes/{postal_code}", status_code=status.HTTP_204_NO_CONTENT)
def remove_zone_postal_code(zone_id: int, postal_code: str, service: ZoneServiceDep) -> None:
    """Remove a postal code from the zone."""
    service.remove_postal_code(zone_id, postal_code)
