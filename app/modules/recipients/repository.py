"""Database access for recipients."""

from collections.abc import Sequence

from sqlalchemy import func, select

from app.core.repository import BaseRepository
from app.modules.recipients.models import Recipient


class RecipientRepository(BaseRepository[Recipient]):
    """Queries on the recipients table. Never commits: the service does.

    There is deliberately no list of all recipients: they are private to the
    client who owns them.
    """

    model = Recipient

    def list_by_owner(
        self, owner_client_id: int, offset: int, limit: int
    ) -> Sequence[Recipient]:
        """Return one page of a client's contacts, sorted by last name, then first name."""
        query = (
            select(Recipient)
            .where(Recipient.owner_client_id == owner_client_id)
            .order_by(Recipient.last_name, Recipient.first_name, Recipient.id)
            .offset(offset)
            .limit(limit)
        )
        return self.db.scalars(query).all()

    def count_by_owner(self, owner_client_id: int) -> int:
        """Return how many contacts a client has."""
        query = (
            select(func.count())
            .select_from(Recipient)
            .where(Recipient.owner_client_id == owner_client_id)
        )
        return self.db.scalar(query) or 0

    def get_by_owner_and_email(self, owner_client_id: int, email: str) -> Recipient | None:
        """Return the client's contact with this email, or None."""
        query = select(Recipient).where(
            Recipient.owner_client_id == owner_client_id, Recipient.email == email
        )
        return self.db.scalar(query)
