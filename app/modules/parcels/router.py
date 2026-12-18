"""HTTP routes for parcels and their public tracking."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.pagination import Page, PageQuery
from app.modules.auth.dependencies import (
    CourierOrManager,
    CurrentUser,
    ManagerOnly,
    SenderOrManager,
)
from app.modules.clients.dependencies import AccessibleClientId
from app.modules.parcels.dependencies import ParcelServiceDep
from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.mapper import (
    to_parcel_read,
    to_parcel_tracking,
    to_status_history_read,
)
from app.modules.parcels.repository import ParcelFilters, ParcelSort
from app.modules.parcels.schemas import (
    ParcelAssign,
    ParcelCreateByClient,
    ParcelCreateByManager,
    ParcelRead,
    ParcelStatusUpdate,
    ParcelTracking,
    ParcelUpdate,
    ParcelZoneUpdate,
    StatusHistoryRead,
)

router = APIRouter(tags=["parcels"])

# Public: anyone with the tracking number, without logging in.
tracking_router = APIRouter(prefix="/tracking", tags=["tracking"])


def parcel_filters(
    status: ParcelStatus | None = None,
    priority: ParcelPriority | None = None,
    destination_city: str | None = None,
    zone_id: int | None = None,
    courier_id: int | None = None,
    client_id: int | None = None,
    recipient_id: int | None = None,
) -> ParcelFilters:
    """Read the optional filters from the query string."""
    return ParcelFilters(
        status=status,
        priority=priority,
        destination_city=destination_city,
        zone_id=zone_id,
        courier_id=courier_id,
        client_id=client_id,
        recipient_id=recipient_id,
    )


ParcelFiltersQuery = Annotated[ParcelFilters, Depends(parcel_filters)]


@router.post("/parcels", status_code=status.HTTP_201_CREATED, dependencies=[ManagerOnly])
def create_parcel_for_client(
    data: ParcelCreateByManager, user: CurrentUser, service: ParcelServiceDep
) -> ParcelRead:
    """Create a parcel for any client. Managers only."""
    return to_parcel_read(service.create(data.client_id, data, user.id))


@router.post("/clients/{client_id}/parcels", status_code=status.HTTP_201_CREATED)
def create_parcel(
    client_id: AccessibleClientId,
    data: ParcelCreateByClient,
    user: CurrentUser,
    service: ParcelServiceDep,
) -> ParcelRead:
    """Create a parcel sent by the client. A sender may only use their own client_id."""
    return to_parcel_read(service.create(client_id, data, user.id))


@router.get("/parcels")
def list_parcels(
    user: CurrentUser,
    page: PageQuery,
    filters: ParcelFiltersQuery,
    service: ParcelServiceDep,
    sort_by: ParcelSort = ParcelSort.CREATED_AT,
    descending: bool = True,
) -> Page[ParcelRead]:
    """List parcels. Senders see the ones they sent, couriers the ones assigned to them."""
    parcels, total = service.list_for_user(
        user, page.offset, page.limit, filters, sort_by, descending
    )
    return Page(
        items=[to_parcel_read(parcel) for parcel in parcels],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/parcels/{parcel_id}")
def get_parcel(parcel_id: int, user: CurrentUser, service: ParcelServiceDep) -> ParcelRead:
    """Return one parcel the user may see."""
    return to_parcel_read(service.get_for_user(parcel_id, user))


@router.get("/parcels/{parcel_id}/history")
def list_parcel_history(
    parcel_id: int, user: CurrentUser, service: ParcelServiceDep
) -> list[StatusHistoryRead]:
    """Return the status changes of the parcel, oldest first."""
    return [to_status_history_read(entry) for entry in service.list_history(parcel_id, user)]


@router.patch("/parcels/{parcel_id}", dependencies=[SenderOrManager])
def update_parcel(
    parcel_id: int, data: ParcelUpdate, user: CurrentUser, service: ParcelServiceDep
) -> ParcelRead:
    """Change only the fields that are sent."""
    return to_parcel_read(service.update(parcel_id, data, user))


@router.delete(
    "/parcels/{parcel_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[SenderOrManager],
)
def delete_parcel(parcel_id: int, user: CurrentUser, service: ParcelServiceDep) -> None:
    """Delete a parcel that was not collected yet."""
    service.delete(parcel_id, user)


@router.patch("/parcels/{parcel_id}/status", dependencies=[CourierOrManager])
def change_parcel_status(
    parcel_id: int, data: ParcelStatusUpdate, user: CurrentUser, service: ParcelServiceDep
) -> ParcelRead:
    """Move the parcel to the next status. A courier only for their own parcels."""
    return to_parcel_read(service.change_status(parcel_id, data.status, user))


@router.put("/parcels/{parcel_id}/courier", dependencies=[ManagerOnly])
def assign_courier(
    parcel_id: int, data: ParcelAssign, service: ParcelServiceDep
) -> ParcelRead:
    """Give the parcel to a courier who covers its zone, or replace the current one."""
    return to_parcel_read(service.assign_courier(parcel_id, data.courier_id))


@router.put("/parcels/{parcel_id}/zone", dependencies=[ManagerOnly])
def change_parcel_zone(
    parcel_id: int, data: ParcelZoneUpdate, service: ParcelServiceDep
) -> ParcelRead:
    """Move the parcel to another active zone. Its courier is removed."""
    return to_parcel_read(service.change_zone(parcel_id, data.zone_id))


@tracking_router.get("/{tracking_number}")
def track_parcel(tracking_number: str, service: ParcelServiceDep) -> ParcelTracking:
    """Follow a parcel with its tracking number. Shows no name, phone or address."""
    return to_parcel_tracking(*service.track(tracking_number))
