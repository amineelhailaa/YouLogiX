"""Convert client models to API schemas."""

from app.modules.clients.models import Client
from app.modules.clients.schemas import ClientRead


def to_client_read(client: Client) -> ClientRead:
    """Convert a client to its API representation."""
    return ClientRead(
        id=client.id,
        user_id=client.user_id,
        last_name=client.last_name,
        first_name=client.first_name,
        email=client.email,
        phone=client.phone,
    )
