"""ORM model for addresses."""

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Address(Base):
    """Pickup or delivery address, owned by one client or one recipient.

    An address is never edited, so a parcel keeps the address it was sent to.
    To change one, create a new address and turn off the old one.
    """

    __tablename__ = "addresses"
    __table_args__ = (
        # Exactly one owner: never zero, never both.
        CheckConstraint(
            "num_nonnulls(client_id, recipient_id) = 1",
            name="ck_addresses_one_owner",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    client_id: Mapped[int | None] = mapped_column(ForeignKey("clients.id"), index=True)
    recipient_id: Mapped[int | None] = mapped_column(
        ForeignKey("recipients.id"), index=True
    )
    label: Mapped[str] = mapped_column(String(50))  # for example "Home" or "Office"
    street: Mapped[str] = mapped_column(String(255))  # street and number
    city: Mapped[str] = mapped_column(String(100))
    postal_code: Mapped[str] = mapped_column(String(10))
    is_active: Mapped[bool] = mapped_column(default=True)
