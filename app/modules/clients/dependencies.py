"""FastAPI dependencies of the clients module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.modules.auth.dependencies import AuthServiceDep, CurrentUser
from app.modules.auth.enums import UserRole
from app.modules.clients.service import ClientService


def get_client_service(db: DbSession, auth_service: AuthServiceDep) -> ClientService:
    """Build the service with the session of the current request."""
    return ClientService(db, auth_service)


# Shortcut for route parameters: def route(service: ClientServiceDep)
ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]


def get_accessible_client_id(
    client_id: int, user: CurrentUser, service: ClientServiceDep
) -> int:
    """Return the client_id of the URL if the logged-in user may use it.

    A manager may use any client. A sender may only use their own: any other
    gives 404, as if the client did not exist. Couriers get 403.
    """
    if user.role == UserRole.MANAGER:
        return client_id
    if user.role != UserRole.SENDER:
        raise PermissionDeniedError("You are not allowed to do this")
    client = service.get_by_user_id(user.id)
    if client is None or client.id != client_id:
        raise NotFoundError(f"Client {client_id} not found")
    return client_id


# For routes under /clients/{client_id}: def route(client_id: AccessibleClientId)
AccessibleClientId = Annotated[int, Depends(get_accessible_client_id)]
