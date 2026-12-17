"""ORM models for delivery zones and the postal codes they cover."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Zone(Base):
    """Delivery zone. Turned off rather than deleted, because parcels refer to it."""

    __tablename__ = "zones"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)


class ZonePostalCode(Base):
    """Postal code covered by a zone. Each code belongs to only one zone."""

    __tablename__ = "zone_postal_codes"

    # Text, not a number: an integer would lose leading zeros.
    postal_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"), index=True)
