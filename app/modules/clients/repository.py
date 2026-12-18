"""Database access for clients."""

from collections.abc import Sequence

from sqlalchemy import select

from app.core.repository import BaseRepository
from app.modules.clients.models import Client


class ClientRepository(BaseRepository[Client]):
    """Queries on the clients table. Never commits: the service does."""

    model = Client

    def list(self, offset: int, limit: int) -> Sequence[Client]:
        """Return one page of clients, sorted by last name, then first name."""
        query = (
            select(Client)
            .order_by(Client.last_name, Client.first_name, Client.id)
            .offset(offset)
            .limit(limit)
        )
        return self.db.scalars(query).all()

    def get_for_update(self, client_id: int) -> Client | None:
        """Return the client and lock the row until the transaction ends."""
        return self.db.get(Client, client_id, with_for_update=True, populate_existing=True)

    def get_by_user_id(self, user_id: int) -> Client | None:
        """Return the client linked to this account, or None."""
        return self.db.scalar(select(Client).where(Client.user_id == user_id))

    def get_by_email(self, email: str) -> Client | None:
        """Return the client with this contact email, or None."""
        return self.db.scalar(select(Client).where(Client.email == email))
