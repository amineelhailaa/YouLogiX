"""HTTP routes for couriers and the zones they cover."""

from fastapi import APIRouter, status

from app.core.pagination import Page, PageQuery
from app.modules.auth.dependencies import ManagerOnly
from app.modules.auth.schemas import AccountCreate
from app.modules.couriers.dependencies import CourierServiceDep
from app.modules.couriers.mapper import to_courier_read, to_courier_zone_read
from app.modules.couriers.schemas import (
    CourierCreate,
    CourierRead,
    CourierUpdate,
    CourierZoneCreate,
    CourierZoneRead,
)

router = APIRouter(prefix="/couriers", tags=["couriers"], dependencies=[ManagerOnly])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_courier(data: CourierCreate, service: CourierServiceDep) -> CourierRead:
    """Create a courier without an account or a zone."""
    return to_courier_read(service.create(data))


@router.get("")
def list_couriers(page: PageQuery, service: CourierServiceDep) -> Page[CourierRead]:
    """List couriers, sorted by last name."""
    couriers, total = service.list(page.offset, page.limit)
    return Page(
        items=[to_courier_read(courier) for courier in couriers],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/by-zone/{zone_id}")
def list_couriers_by_zone(zone_id: int, service: CourierServiceDep) -> list[CourierRead]:
    """List the active couriers who can deliver in the zone, to assign a parcel."""
    return [to_courier_read(courier) for courier in service.list_by_zone(zone_id)]


@router.get("/{courier_id}")
def get_courier(courier_id: int, service: CourierServiceDep) -> CourierRead:
    """Return one courier."""
    return to_courier_read(service.get(courier_id))


@router.patch("/{courier_id}")
def update_courier(
    courier_id: int, data: CourierUpdate, service: CourierServiceDep
) -> CourierRead:
    """Change only the fields that are sent."""
    return to_courier_read(service.update(courier_id, data))


@router.post("/{courier_id}/turn-off", status_code=status.HTTP_204_NO_CONTENT)
def turn_off_courier(courier_id: int, service: CourierServiceDep) -> None:
    """Turn off a courier who no longer works. Refused while they have parcels."""
    service.turn_off(courier_id)


@router.post("/{courier_id}/turn-on")
def turn_on_courier(courier_id: int, service: CourierServiceDep) -> CourierRead:
    """Turn a courier back on, with the zones they covered before."""
    return to_courier_read(service.turn_on(courier_id))


@router.post("/{courier_id}/account", status_code=status.HTTP_201_CREATED)
def create_courier_account(
    courier_id: int, data: AccountCreate, service: CourierServiceDep
) -> CourierRead:
    """Create the courier's login. The role is always COURIER."""
    courier = service.create_account(
        courier_id, data.email, data.password.get_secret_value()
    )
    return to_courier_read(courier)


@router.get("/{courier_id}/zones")
def list_courier_zones(courier_id: int, service: CourierServiceDep) -> list[CourierZoneRead]:
    """List the zones the courier currently covers."""
    return [to_courier_zone_read(link) for link in service.list_zones(courier_id)]


@router.post("/{courier_id}/zones", status_code=status.HTTP_201_CREATED)
def add_courier_zone(
    courier_id: int, data: CourierZoneCreate, service: CourierServiceDep
) -> CourierZoneRead:
    """Let the courier deliver in a zone."""
    return to_courier_zone_read(service.add_zone(courier_id, data.zone_id))


@router.delete("/{courier_id}/zones/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_courier_zone(courier_id: int, zone_id: int, service: CourierServiceDep) -> None:
    """Stop the courier from delivering in a zone."""
    service.remove_zone(courier_id, zone_id)
