"""ORM models for parcels and their status history."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, ForeignKeyConstraint, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.modules.parcels.enums import ParcelPriority, ParcelStatus
from app.modules.parcels.tracking import generate_tracking_number


class Parcel(Base):
    """Parcel sent by a client to a recipient."""

    __tablename__ = "parcels"
    __table_args__ = (
        # The courier must be linked to the parcel's zone. Not checked while
        # courier_id is empty. The service must also check that the link is active.
        ForeignKeyConstraint(
            ["courier_id", "zone_id"],
            ["courier_zones.courier_id", "courier_zones.zone_id"],
            name="fk_parcels_courier_zone",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # Public code given to the recipient, who has no account.
    tracking_number: Mapped[str] = mapped_column(
        String(20), unique=True, default=generate_tracking_number
    )
    description: Mapped[str] = mapped_column(String(255))
    weight: Mapped[Decimal] = mapped_column(Numeric(8, 2))  # kilograms
    # native_enum=False stores plain text, which is easier to change in migrations.
    status: Mapped[ParcelStatus] = mapped_column(
        Enum(ParcelStatus, native_enum=False, length=20),
        default=ParcelStatus.CREATED,
        index=True,
    )
    priority: Mapped[ParcelPriority] = mapped_column(
        Enum(ParcelPriority, native_enum=False, length=20), default=ParcelPriority.NORMAL
    )

    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), index=True)
    recipient_id: Mapped[int] = mapped_column(ForeignKey("recipients.id"), index=True)
    pickup_address_id: Mapped[int] = mapped_column(ForeignKey("addresses.id"))
    delivery_address_id: Mapped[int] = mapped_column(ForeignKey("addresses.id"), index=True)
    # Found from the postal code of the delivery address when the parcel is created.
    zone_id: Mapped[int] = mapped_column(ForeignKey("zones.id"), index=True)
    # Empty until the manager assigns a courier.
    courier_id: Mapped[int | None] = mapped_column(ForeignKey("couriers.id"), index=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    # Soft delete: a date here means the parcel is deleted but its history is kept.
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class StatusHistory(Base):
    """One row per parcel creation and per status change."""

    __tablename__ = "status_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    parcel_id: Mapped[int] = mapped_column(ForeignKey("parcels.id"), index=True)
    # The new status. The previous one is in the row before.
    status: Mapped[ParcelStatus] = mapped_column(Enum(ParcelStatus, native_enum=False, length=20))
    actor_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
