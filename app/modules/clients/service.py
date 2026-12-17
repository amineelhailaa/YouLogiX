"""Business rules for clients."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.service import BaseService
from app.modules.clients.models import Client
from app.modules.clients.repository import ClientRepository
from app.modules.clients.schemas import ClientCreate, ClientUpdate


class ClientService(BaseService):
    """Operations on clients. Owns the transaction: only services commit."""

    def __init__(self, db: Session) -> None:
        super().__init__(db)
        self.clients = ClientRepository(db)

    def get(self, client_id: int) -> Client:
        """Return the client, or raise NotFoundError."""
        client = self.clients.get_by_id(client_id)
        if client is None:
            raise NotFoundError(f"Client {client_id} not found")
        return client

    def list(self, offset: int, limit: int) -> tuple[Sequence[Client], int]:
        """Return one page of clients and the total number of clients."""
        return self.clients.list(offset, limit), self.clients.count()

    def create(self, data: ClientCreate) -> Client:
        """Create a client without an account.

        Raises ConflictError if the email is already used.
        """
        self._check_email_is_free(data.email)
        client = Client(**data.model_dump())
        self.db.add(client)
        self._commit("A client with this email already exists")
        return client

    def update(self, client_id: int, data: ClientUpdate) -> Client:
        """Change only the fields that were sent.

        Raises ConflictError if the new email belongs to another client.
        """
        client = self.get(client_id)
        self._check_email_is_free(data.email, ignored_client_id=client.id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(client, field, value)
        self._commit("A client with this email already exists")
        return client

    def _check_email_is_free(
        self, email: str | None, ignored_client_id: int | None = None
    ) -> None:
        """Raise ConflictError if another client already uses this email."""
        if email is None:
            return
        existing = self.clients.get_by_email(email)
        if existing is not None and existing.id != ignored_client_id:
            raise ConflictError(f"A client with the email {email} already exists")
