"""HTTP routes for the recipients of a client."""

from fastapi import APIRouter, status

from app.core.pagination import Page, PageQuery
from app.modules.clients.dependencies import AccessibleClientId
from app.modules.recipients.dependencies import RecipientServiceDep
from app.modules.recipients.mapper import to_recipient_read
from app.modules.recipients.schemas import RecipientCreate, RecipientRead, RecipientUpdate

# A manager may use any client_id, a sender only their own.
router = APIRouter(prefix="/clients/{client_id}/recipients", tags=["recipients"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_recipient(
    client_id: AccessibleClientId, data: RecipientCreate, service: RecipientServiceDep
) -> RecipientRead:
    """Add a recipient to the client's contacts."""
    return to_recipient_read(service.create(client_id, data))


@router.get("")
def list_recipients(
    client_id: AccessibleClientId, page: PageQuery, service: RecipientServiceDep
) -> Page[RecipientRead]:
    """List the client's recipients, sorted by last name."""
    recipients, total = service.list(client_id, page.offset, page.limit)
    return Page(
        items=[to_recipient_read(recipient) for recipient in recipients],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/{recipient_id}")
def get_recipient(
    client_id: AccessibleClientId, recipient_id: int, service: RecipientServiceDep
) -> RecipientRead:
    """Return one of the client's recipients."""
    return to_recipient_read(service.get(client_id, recipient_id))


@router.patch("/{recipient_id}")
def update_recipient(
    client_id: AccessibleClientId,
    recipient_id: int,
    data: RecipientUpdate,
    service: RecipientServiceDep,
) -> RecipientRead:
    """Change only the fields that are sent."""
    return to_recipient_read(service.update(client_id, recipient_id, data))
