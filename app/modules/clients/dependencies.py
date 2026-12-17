"""FastAPI dependencies of the clients module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.clients.service import ClientService


def get_client_service(db: DbSession) -> ClientService:
    """Build the service with the session of the current request."""
    return ClientService(db)


# Shortcut for route parameters: def route(service: ClientServiceDep)
ClientServiceDep = Annotated[ClientService, Depends(get_client_service)]
