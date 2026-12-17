"""Convert user models to API schemas."""

from app.modules.auth.models import User
from app.modules.auth.schemas import UserRead


def to_user_read(user: User) -> UserRead:
    """Convert an account to its API representation, without its password hash."""
    return UserRead(
        id=user.id,
        email=user.email,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at,
    )
