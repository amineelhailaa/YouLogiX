"""ORM model for clients."""
from xmlrpc.client import DateTime

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Client(Base):
    """Client: sends parcels. Their addresses are in the addresses table."""

    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Empty for a client without an account, created by a manager.
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), unique=True)
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    # Contact email, in lowercase. The login email is in users.
    email: Mapped[str | None] = mapped_column(String(255), unique=True)
    phone: Mapped[str] = mapped_column(String(20))