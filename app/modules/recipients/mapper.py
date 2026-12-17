"""Convert recipient models to API schemas."""

from app.modules.recipients.models import Recipient
from app.modules.recipients.schemas import RecipientRead


def to_recipient_read(recipient: Recipient) -> RecipientRead:
    """Convert a recipient to its API representation."""
    return RecipientRead(
        id=recipient.id,
        owner_client_id=recipient.owner_client_id,
        last_name=recipient.last_name,
        first_name=recipient.first_name,
        email=recipient.email,
        phone=recipient.phone,
    )
