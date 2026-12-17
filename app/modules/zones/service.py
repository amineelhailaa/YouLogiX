"""Business rules for delivery zones and their postal codes."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.core.service import BaseService
from app.modules.zones.models import Zone, ZonePostalCode
from app.modules.zones.repository import ZonePostalCodeRepository, ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate


class ZoneService(BaseService):
    """Operations on zones. Owns the transaction: only services commit."""

    def __init__(self, db: Session) -> None:
        super().__init__(db)
        self.zones = ZoneRepository(db)
        self.postal_codes = ZonePostalCodeRepository(db)

    def get(self, zone_id: int) -> Zone:
        """Return the zone, active or not, or raise NotFoundError."""
        zone = self.zones.get_by_id(zone_id)
        if zone is None:
            raise NotFoundError(f"Zone {zone_id} not found")
        return zone

    def get_active(self, zone_id: int) -> Zone:
        """Return the zone, or raise BusinessRuleError if it is turned off."""
        zone = self.get(zone_id)
        if not zone.is_active:
            raise BusinessRuleError(f"Zone {zone_id} is turned off")
        return zone

    def get_active_by_postal_code(self, postal_code: str) -> Zone:
        """Return the active zone that covers the postal code.

        Raises BusinessRuleError if there is none or if it is turned off.
        """
        zone = self.zones.get_by_postal_code(postal_code)
        if zone is None:
            raise BusinessRuleError(f"No zone covers the postal code {postal_code}")
        return self.get_active(zone.id)

    def list(self, offset: int, limit: int) -> tuple[Sequence[Zone], int]:
        """Return one page of zones and the total number of zones."""
        return self.zones.list(offset, limit), self.zones.count()

    def create(self, data: ZoneCreate) -> Zone:
        """Create an active zone without postal codes.

        Raises ConflictError if the name is already used.
        """
        self._check_name_is_free(data.name)
        zone = Zone(**data.model_dump())
        self.db.add(zone)
        self._commit("A zone with this name already exists")
        return zone

    def update(self, zone_id: int, data: ZoneUpdate) -> Zone:
        """Change only the fields that were sent. Can turn the zone back on.

        Raises ConflictError if the new name belongs to another zone.
        """
        zone = self.get(zone_id)
        self._check_name_is_free(data.name, ignored_zone_id=zone.id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(zone, field, value)
        self._commit("A zone with this name already exists")
        return zone

    def turn_off(self, zone_id: int) -> None:
        """Refuse new parcels in the zone. Current parcels are still delivered."""
        self.zones.delete(self.get(zone_id))
        self.db.commit()

    def list_postal_codes(self, zone_id: int) -> Sequence[ZonePostalCode]:
        """Return the postal codes of the zone."""
        self.get(zone_id)
        return self.postal_codes.list_by_zone(zone_id)

    def add_postal_code(self, zone_id: int, postal_code: str) -> ZonePostalCode:
        """Add a postal code to the zone.

        Raises ConflictError if a zone, this one or another, already has it.
        """
        self.get(zone_id)
        existing = self.postal_codes.get_by_code(postal_code)
        if existing is not None:
            raise ConflictError(
                f"Postal code {postal_code} already belongs to zone {existing.zone_id}"
            )
        row = ZonePostalCode(postal_code=postal_code, zone_id=zone_id)
        self.db.add(row)
        self._commit(f"Postal code {postal_code} already belongs to a zone")
        return row

    def remove_postal_code(self, zone_id: int, postal_code: str) -> None:
        """Remove a postal code. Existing parcels keep their zone.

        Raises NotFoundError if the code is not in this zone.
        """
        self.get(zone_id)
        row = self.postal_codes.get_by_code(postal_code)
        if row is None or row.zone_id != zone_id:
            raise NotFoundError(f"Postal code {postal_code} is not in zone {zone_id}")
        self.postal_codes.delete(row)
        self.db.commit()

    def _check_name_is_free(self, name: str | None, ignored_zone_id: int | None = None) -> None:
        """Raise ConflictError if another zone, active or not, has this name."""
        if name is None:
            return
        existing = self.zones.get_by_name(name)
        if existing is not None and existing.id != ignored_zone_id:
            raise ConflictError(f"A zone named {name} already exists")
