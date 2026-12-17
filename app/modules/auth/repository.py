"""Database access for user accounts."""

from sqlalchemy import select

from app.core.repository import BaseRepository
from app.modules.auth.models import User


class UserRepository(BaseRepository[User]):
    """Queries on the users table. Never commits: the service does."""

    model = User

    def get_by_email(self, email: str) -> User | None:
        """Return the user with this email, ignoring case, or None.

        Inactive users are returned too: the service must refuse their login.
        """
        return self.db.scalar(select(User).where(User.email == email.lower()))

    def delete(self, entity: User) -> None:
        """Turn the account off. The row is kept for the status history."""
        entity.is_active = False
        self.db.flush()
