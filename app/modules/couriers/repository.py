"""Database access for couriers and the zones they cover."""

from collections.abc import Sequence

from sqlalchemy import select

from app.core.repository import BaseRepository
from app.modules.couriers.models import Courier, CourierZone


class CourierRepository(BaseRepository[Courier]):
    """Queries on the couriers table. Never commits: the service does."""

    model = Courier

    def list(self, offset: int, limit: int) -> Sequence[Courier]:
        """Return one page of couriers, sorted by last name, then first name."""
        query = (
            select(Courier)
            .order_by(Courier.last_name, Courier.first_name, Courier.id)
            .offset(offset)
            .limit(limit)
        )
        return self.db.scalars(query).all()

    def list_by_zone(self, zone_id: int) -> Sequence[Courier]:
        """Return the couriers who currently cover a zone, to assign a parcel."""
        query = (
            select(Courier)
            .join(CourierZone, CourierZone.courier_id == Courier.id)
            .where(CourierZone.zone_id == zone_id, CourierZone.is_active)
            .order_by(Courier.last_name, Courier.first_name, Courier.id)
        )
        return self.db.scalars(query).all()

    def get_by_user_id(self, user_id: int) -> Courier | None:
        """Return the courier linked to this account, or None."""
        return self.db.scalar(select(Courier).where(Courier.user_id == user_id))


class CourierZoneRepository(BaseRepository[CourierZone]):
    """Queries on the courier_zones table. Never commits: the service does.

    The primary key is the pair (courier_id, zone_id), so use get_by_pair(), not
    get_by_id().
    """

    model = CourierZone

    def get_by_pair(self, courier_id: int, zone_id: int) -> CourierZone | None:
        """Return the link, active or not, or None if it never existed."""
        return self.db.get(CourierZone, (courier_id, zone_id))

    def list_by_courier(self, courier_id: int) -> Sequence[CourierZone]:
        """Return the active zones of a courier."""
        query = (
            select(CourierZone)
            .where(CourierZone.courier_id == courier_id, CourierZone.is_active)
            .order_by(CourierZone.zone_id)
        )
        return self.db.scalars(query).all()

    def delete(self, entity: CourierZone) -> None:
        """Turn the link off. The row is kept for the parcels that use it."""
        entity.is_active = False
        self.db.flush()
