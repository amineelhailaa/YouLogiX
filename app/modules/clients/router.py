"""HTTP routes for clients."""

from fastapi import APIRouter, status

from app.core.pagination import Page, PageQuery
from app.modules.auth.dependencies import ManagerOnly
from app.modules.auth.schemas import AccountCreate
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.clients.mapper import to_client_read
from app.modules.clients.schemas import ClientCreate, ClientRead, ClientUpdate

router = APIRouter(prefix="/clients", tags=["clients"], dependencies=[ManagerOnly])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_client(data: ClientCreate, service: ClientServiceDep) -> ClientRead:
    """Create a client without an account."""
    return to_client_read(service.create(data))


@router.get("")
def list_clients(page: PageQuery, service: ClientServiceDep) -> Page[ClientRead]:
    """List clients, sorted by last name."""
    clients, total = service.list(page.offset, page.limit)
    return Page(
        items=[to_client_read(client) for client in clients],
        total=total,
        offset=page.offset,
        limit=page.limit,
    )


@router.get("/{client_id}")
def get_client(client_id: int, service: ClientServiceDep) -> ClientRead:
    """Return one client."""
    return to_client_read(service.get(client_id))


@router.patch("/{client_id}")
def update_client(client_id: int, data: ClientUpdate, service: ClientServiceDep) -> ClientRead:
    """Change only the fields that are sent."""
    return to_client_read(service.update(client_id, data))


@router.post("/{client_id}/account", status_code=status.HTTP_201_CREATED)
def create_client_account(
    client_id: int, data: AccountCreate, service: ClientServiceDep
) -> ClientRead:
    """Create the client's login. The role is always SENDER."""
    client = service.create_account(client_id, data.email, data.password.get_secret_value())
    return to_client_read(client)
