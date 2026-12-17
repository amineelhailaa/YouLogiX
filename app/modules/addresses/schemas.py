"""API input and output schemas for addresses.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from typing import Annotated

from pydantic import BaseModel, StringConstraints

from app.core.schemas import Name, PostalCode, Text

# For example "Home" or "Office". The limit matches the database column.
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]


# There is no update schema: a change creates a new address.
class AddressCreate(BaseModel):
    """Data required to create an address."""

    label: Label
    street: Text
    city: Name
    postal_code: PostalCode


class AddressRead(BaseModel):
    """Address returned by the API."""

    id: int
    label: str
    street: str
    city: str
    postal_code: str
    is_active: bool
