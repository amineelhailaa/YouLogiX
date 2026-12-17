"""API input and output schemas for clients.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from typing import ClassVar

from pydantic import BaseModel

from app.core.schemas import Email, Name, PartialUpdate, Phone


class ClientCreate(BaseModel):
    """Data required to create a client."""

    last_name: Name
    first_name: Name
    email: Email | None = None
    phone: Phone


class ClientUpdate(PartialUpdate):
    """Partial update: only the fields sent are changed."""

    nullable_fields: ClassVar[frozenset[str]] = frozenset({"email"})

    last_name: Name | None = None
    first_name: Name | None = None
    email: Email | None = None
    phone: Phone | None = None


class ClientRead(BaseModel):
    """Client returned by the API."""

    id: int
    user_id: int | None
    last_name: str
    first_name: str
    email: str | None
    phone: str
