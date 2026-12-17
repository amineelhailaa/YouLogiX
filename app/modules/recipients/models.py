"""ORM model for recipients."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Recipient(Base):
    """Person who receives parcels. Has no account, only a tracking number.

    Each recipient is a private contact of one client. Two clients sending to
    the same person have two separate rows.
    """

    __tablename__ = "recipients"

    id: Mapped[int] = mapped_column(primary_key=True)
    owner_client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"), index=True)
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str] = mapped_column(String(20))
