"""ORM models for couriers and the zones they cover."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Courier(Base):
    """Delivery driver. Turned off rather than deleted, because parcels refer to them."""

    __tablename__ = "couriers"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Empty until the courier has an account.
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True)
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    # Identifies the courier: two couriers cannot share a number.
    phone: Mapped[str] = mapped_column(String(20), unique=True)
    vehicle: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(default=True)


class CourierZone(Base):
    """Zone covered by a courier.

    Turned off rather than deleted, because parcels refer to the pair. If the
    courier returns to the zone, turn the same row back on.
    """

    __tablename__ = "courier_zones"

    courier_id: Mapped[int] = mapped_column(ForeignKey("couriers.id"), primary_key=True)
    zone_id: Mapped[int] = mapped_column(
        ForeignKey("zones.id"), primary_key=True, index=True
    )
    is_active: Mapped[bool] = mapped_column(default=True)
