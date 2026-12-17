"""API input and output schemas for recipients.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from pydantic import BaseModel

from app.core.schemas import Email, Name, PartialUpdate, Phone


class RecipientCreate(BaseModel):
    """Data required to create a recipient."""

    last_name: Name
    first_name: Name
    email: Email
    phone: Phone


class RecipientUpdate(PartialUpdate):
    """Partial update: only the fields sent are changed."""

    last_name: Name | None = None
    first_name: Name | None = None
    email: Email | None = None
    phone: Phone | None = None


class RecipientRead(BaseModel):
    """Recipient returned by the API."""

    id: int
    owner_client_id: int
    last_name: str
    first_name: str
    email: str
    phone: str
