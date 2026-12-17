"""FastAPI dependencies of the recipients module."""

from typing import Annotated

from fastapi import Depends

from app.core.database import DbSession
from app.modules.clients.dependencies import ClientServiceDep
from app.modules.recipients.service import RecipientService


def get_recipient_service(db: DbSession, client_service: ClientServiceDep) -> RecipientService:
    """Build the service. Both services share the session of the request."""
    return RecipientService(db, client_service)


# Shortcut for route parameters: def route(service: RecipientServiceDep)
RecipientServiceDep = Annotated[RecipientService, Depends(get_recipient_service)]
