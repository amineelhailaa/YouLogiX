"""Database access for delivery zones and their postal codes."""

from collections.abc import Sequence

from sqlalchemy import select

from app.core.repository import BaseRepository
from app.modules.zones.models import Zone, ZonePostalCode


class ZoneRepository(BaseRepository[Zone]):
    """Queries on the zones table. Never commits: the service does."""

    model = Zone

    def list(self, offset: int, limit: int) -> Sequence[Zone]:
        """Return one page of zones, active or not, sorted by name.

        Args:
            offset: Number of zones to skip before the page starts (0 for the first page).
            limit: Maximum number of zones to return (the page size).

        Returns:
            The zones of the page, or an empty list if there are none left.

        Example:
            Page 3 with 10 zones per page skips the first 20:

                repository.list(offset=20, limit=10)
        """
        query = select(Zone).order_by(Zone.name, Zone.id).offset(offset).limit(limit)
        return self.db.scalars(query).all()

    def get_by_name(self, name: str) -> Zone | None:
        """Return the zone with this exact name, active or not, or None."""
        return self.db.scalar(select(Zone).where(Zone.name == name))

    def get_by_postal_code(self, postal_code: str) -> Zone | None:
        """Return the zone covering this postal code, or None if there is none.

        The zone may be inactive: the service must check is_active.
        """
        query = (
            select(Zone)
            .join(ZonePostalCode, ZonePostalCode.zone_id == Zone.id)
            .where(ZonePostalCode.postal_code == postal_code)
        )
        return self.db.scalar(query)

    def delete(self, entity: Zone) -> None:
        """Turn the zone off. The row is kept for the parcels that use it."""
        entity.is_active = False
        self.db.flush()


class ZonePostalCodeRepository(BaseRepository[ZonePostalCode]):
    """Queries on the zone_postal_codes table. Never commits: the service does.

    The primary key is the code itself, so use get_by_code(), not get_by_id().
    """

    model = ZonePostalCode

    def get_by_code(self, postal_code: str) -> ZonePostalCode | None:
        """Return the postal code row, or None if no zone covers it."""
        return self.db.get(ZonePostalCode, postal_code)

    def list_by_zone(self, zone_id: int) -> Sequence[ZonePostalCode]:
        """Return all postal codes of a zone, in order."""
        query = (
            select(ZonePostalCode)
            .where(ZonePostalCode.zone_id == zone_id)
            .order_by(ZonePostalCode.postal_code)
        )
        return self.db.scalars(query).all()
