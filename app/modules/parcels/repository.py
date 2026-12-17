"""Database access for parcels and their status history."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from sqlalchemy import ColumnElement, func, select

from app.core.repository import BaseRepository
from app.modules.addresses.models import Address
from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.models import Parcel, StatusHistory


@dataclass(frozen=True)
class ParcelFilters:
    """Optional search criteria. None means "do not filter on this"."""

    status: ParcelStatus | None = None
    priority: ParcelPriority | None = None
    destination_city: str | None = None
    zone_id: int | None = None
    courier_id: int | None = None
    client_id: int | None = None
    recipient_id: int | None = None


class ParcelSort(StrEnum):
    """Columns that can be used to sort parcels."""

    CREATED_AT = "created_at"
    WEIGHT = "weight"


class ParcelRepository(BaseRepository[Parcel]):
    """Queries on the parcels table. Deleted parcels are always hidden.

    Never commits: the service does.
    """

    model = Parcel

    def get_by_id(self, entity_id: int) -> Parcel | None:
        """Return the parcel, or None if it does not exist or was deleted."""
        query = select(Parcel).where(Parcel.id == entity_id, Parcel.deleted_at.is_(None))
        return self.db.scalar(query)

    def get_for_update(self, parcel_id: int) -> Parcel | None:
        """Same as get_by_id(), but lock the row until the transaction ends.

        Other requests that lock the same parcel wait for this one to finish.
        """
        query = (
            select(Parcel)
            .where(Parcel.id == parcel_id, Parcel.deleted_at.is_(None))
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.db.scalar(query)

    def get_by_tracking_number(self, tracking_number: str) -> Parcel | None:
        """Return the parcel with this number, or None if unknown or deleted."""
        query = select(Parcel).where(
            Parcel.tracking_number == tracking_number, Parcel.deleted_at.is_(None)
        )
        return self.db.scalar(query)

    def list(
        self,
        offset: int,
        limit: int,
        filters: ParcelFilters = ParcelFilters(),
        sort_by: ParcelSort = ParcelSort.CREATED_AT,
        descending: bool = True,
    ) -> Sequence[Parcel]:
        """Return one page of parcels matching the filters, newest first by default."""
        column = getattr(Parcel, sort_by.value)
        query = (
            select(Parcel)
            .where(*self._conditions(filters))
            # The id keeps the order stable when two parcels have the same value.
            .order_by(column.desc() if descending else column.asc(), Parcel.id)
            .offset(offset)
            .limit(limit)
        )
        return self.db.scalars(query).all()

    def count(self, filters: ParcelFilters = ParcelFilters()) -> int:
        """Return the number of parcels matching the filters."""
        query = select(func.count()).select_from(Parcel).where(*self._conditions(filters))
        return self.db.scalar(query) or 0

    def delete(self, entity: Parcel) -> None:
        """Mark the parcel as deleted. The row and its history are kept."""
        entity.deleted_at = func.now()
        self.db.flush()

    @staticmethod
    def _conditions(filters: ParcelFilters) -> Sequence[ColumnElement[bool]]:
        """Build the WHERE conditions shared by list() and count()."""
        conditions = [Parcel.deleted_at.is_(None)]
        if filters.status is not None:
            conditions.append(Parcel.status == filters.status)
        if filters.priority is not None:
            conditions.append(Parcel.priority == filters.priority)
        if filters.destination_city is not None:
            # The city is in the delivery address. Ignore case: "rabat" finds "Rabat".
            conditions.append(
                Parcel.delivery_address_id.in_(
                    select(Address.id).where(
                        func.lower(Address.city) == filters.destination_city.lower()
                    )
                )
            )
        if filters.zone_id is not None:
            conditions.append(Parcel.zone_id == filters.zone_id)
        if filters.courier_id is not None:
            conditions.append(Parcel.courier_id == filters.courier_id)
        if filters.client_id is not None:
            conditions.append(Parcel.client_id == filters.client_id)
        if filters.recipient_id is not None:
            conditions.append(Parcel.recipient_id == filters.recipient_id)
        return conditions


class StatusHistoryRepository(BaseRepository[StatusHistory]):
    """Queries on the status_history table. Never commits: the service does."""

    model = StatusHistory

    def list_by_parcel(self, parcel_id: int) -> Sequence[StatusHistory]:
        """Return the full history of a parcel, oldest first."""
        query = (
            select(StatusHistory)
            .where(StatusHistory.parcel_id == parcel_id)
            .order_by(StatusHistory.timestamp, StatusHistory.id)
        )
        return self.db.scalars(query).all()
