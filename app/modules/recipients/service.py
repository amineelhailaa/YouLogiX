"""Business rules for recipients."""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.service import BaseService
from app.modules.clients.service import ClientService
from app.modules.recipients.models import Recipient
from app.modules.recipients.repository import RecipientRepository
from app.modules.recipients.schemas import RecipientCreate, RecipientUpdate


class RecipientService(BaseService):
    """Operations on recipients, who are private to one client.

    Every method takes the client's id, so a recipient can never be reached
    through another client.
    """

    def __init__(self, db: Session, client_service: ClientService) -> None:
        super().__init__(db)
        self.recipients = RecipientRepository(db)
        self.client_service = client_service

    def get(self, client_id: int, recipient_id: int) -> Recipient:
        """Return the client's recipient, or raise NotFoundError.

        A recipient of another client gives the same error as one that does not
        exist, so the answer reveals nothing about other clients.
        """
        recipient = self.recipients.get_by_id(recipient_id)
        if recipient is None or recipient.owner_client_id != client_id:
            raise NotFoundError(f"Recipient {recipient_id} not found")
        return recipient

    def list(self, client_id: int, offset: int, limit: int) -> tuple[Sequence[Recipient], int]:
        """Return one page of the client's recipients and how many they have."""
        self.client_service.get(client_id)
        return (
            self.recipients.list_by_owner(client_id, offset, limit),
            self.recipients.count_by_owner(client_id),
        )

    def create(self, client_id: int, data: RecipientCreate) -> Recipient:
        """Add a recipient to the client's contacts.

        Raises ConflictError if the client already has one with this email.
        """
        self.client_service.get(client_id)
        self._check_email_is_free(client_id, data.email)
        recipient = Recipient(**data.model_dump(), owner_client_id=client_id)
        self.db.add(recipient)
        self._commit("You already have a recipient with this email")
        return recipient

    def update(self, client_id: int, recipient_id: int, data: RecipientUpdate) -> Recipient:
        """Change only the fields that were sent.

        Raises ConflictError if another recipient of the client has the new email.
        """
        recipient = self.get(client_id, recipient_id)
        self._check_email_is_free(client_id, data.email, ignored_recipient_id=recipient.id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(recipient, field, value)
        self._commit("You already have a recipient with this email")
        return recipient

    def _check_email_is_free(
        self, client_id: int, email: str | None, ignored_recipient_id: int | None = None
    ) -> None:
        """Raise ConflictError if another recipient of this client has the email."""
        if email is None:
            return
        existing = self.recipients.get_by_owner_and_email(client_id, email)
        if existing is not None and existing.id != ignored_recipient_id:
            raise ConflictError(f"You already have a recipient with the email {email}")
