"""API input and output schemas for couriers.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from pydantic import BaseModel

from app.core.schemas import Name, PartialUpdate, Phone


class CourierCreate(BaseModel):
    """Data required to create a courier."""

    last_name: Name
    first_name: Name
    phone: Phone
    vehicle: Name


class CourierUpdate(PartialUpdate):
    """Partial update: only the fields sent are changed."""

    last_name: Name | None = None
    first_name: Name | None = None
    phone: Phone | None = None
    vehicle: Name | None = None


class CourierRead(BaseModel):
    """Courier returned by the API."""

    id: int
    user_id: int | None
    last_name: str
    first_name: str
    phone: str
    vehicle: str
    is_active: bool


class CourierZoneCreate(BaseModel):
    """Zone to add to a courier."""

    zone_id: int


class CourierZoneRead(BaseModel):
    """Zone covered by a courier."""

    courier_id: int
    zone_id: int
    is_active: bool
