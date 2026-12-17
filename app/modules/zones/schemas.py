"""API input and output schemas for delivery zones.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from pydantic import BaseModel

from app.core.schemas import Name, PartialUpdate, PostalCode


class ZoneCreate(BaseModel):
    """Data required to create a zone."""

    name: Name


class ZoneUpdate(PartialUpdate):
    """Partial update: only the fields sent are changed."""

    name: Name | None = None
    is_active: bool | None = None


class ZoneRead(BaseModel):
    """Zone returned by the API."""

    id: int
    name: str
    is_active: bool


class ZonePostalCodeCreate(BaseModel):
    """Postal code to add to a zone."""

    postal_code: PostalCode


class ZonePostalCodeRead(BaseModel):
    """Postal code covered by a zone."""

    postal_code: str
    zone_id: int
