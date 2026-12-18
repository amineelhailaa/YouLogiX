"""API input and output schemas for user accounts and login.

Class docstrings appear in the OpenAPI documentation (/docs).
"""

from datetime import datetime

from pydantic import BaseModel, Field, SecretStr

from app.core.schemas import Email
from app.modules.auth.enums import UserRole


class UserCreate(BaseModel):
    """Data required to create an account."""

    email: Email
    password: SecretStr = Field(min_length=8, max_length=128)
    role: UserRole


class UserRead(BaseModel):
    """Account returned by the API, without its password."""

    id: int
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    """Access token returned after a successful login."""

    access_token: str
    token_type: str = "bearer"


class PasswordChange(BaseModel):
    """Current password, and the new one that replaces it."""

    old_password: SecretStr
    new_password: SecretStr = Field(min_length=8, max_length=100)


class AccountCreate(BaseModel):
    """Login for a courier or a client. The role comes from the profile."""

    email: Email
    password: SecretStr = Field(min_length=8, max_length=128)
