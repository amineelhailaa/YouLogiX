"""FastAPI dependencies of the auth module."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.core.database import DbSession
from app.core.exceptions import PermissionDeniedError
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.auth.service import AuthService


def get_auth_service(db: DbSession) -> AuthService:
    """Build the service with the session of the current request."""
    return AuthService(db)


# Shortcut for route parameters: def route(service: AuthServiceDep)
AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

# Reads the token from the Authorization header. tokenUrl is used by /docs.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)], service: AuthServiceDep
) -> User:
    """Return the logged-in user, or answer 401."""
    return service.get_user_from_token(token)


# Shortcut for route parameters: def route(user: CurrentUser)
CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*roles: UserRole) -> Callable[[User], None]:
    """Build a check that answers 403 to users without one of these roles."""

    def check(user: CurrentUser) -> None:
        if user.role not in roles:
            raise PermissionDeniedError("You are not allowed to do this")

    return check


# For routes or routers: dependencies=[ManagerOnly]
ManagerOnly = Depends(require_role(UserRole.MANAGER))
CourierOrManager = Depends(require_role(UserRole.MANAGER, UserRole.COURIER))
SenderOrManager = Depends(require_role(UserRole.MANAGER, UserRole.SENDER))
