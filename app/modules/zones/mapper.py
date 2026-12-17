"""Convert zone models to API schemas."""

from app.modules.zones.models import Zone, ZonePostalCode
from app.modules.zones.schemas import ZonePostalCodeRead, ZoneRead


def to_zone_read(zone: Zone) -> ZoneRead:
    """Convert a zone to its API representation."""
    return ZoneRead(id=zone.id, name=zone.name, is_active=zone.is_active)


def to_zone_postal_code_read(row: ZonePostalCode) -> ZonePostalCodeRead:
    """Convert a postal code row to its API representation."""
    return ZonePostalCodeRead(postal_code=row.postal_code, zone_id=row.zone_id)
