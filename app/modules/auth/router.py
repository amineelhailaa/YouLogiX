"""HTTP routes for login and user accounts."""

from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.auth.dependencies import AuthServiceDep, CurrentUser, ManagerOnly
from app.modules.auth.mapper import to_user_read
from app.modules.auth.schemas import PasswordChange, Token, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], service: AuthServiceDep
) -> Token:
    """Exchange an email and a password for an access token.

    The form calls the email "username": that is the name the OAuth2 standard
    uses, and the one the Authorize button of /docs sends.
    """
    return Token(access_token=service.login(form.username, form.password))


@router.get("/me")
def read_my_account(user: CurrentUser) -> UserRead:
    """Return the account of the logged-in user."""
    return to_user_read(user)


@router.post("/password", status_code=status.HTTP_204_NO_CONTENT)
def change_my_password(
    data: PasswordChange, user: CurrentUser, service: AuthServiceDep
) -> None:
    """Replace the password of the logged-in user."""
    service.change_password(
        user, data.old_password.get_secret_value(), data.new_password.get_secret_value()
    )


@router.post(
    "/users/{user_id}/turn-off",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[ManagerOnly],
)
def turn_off_account(user_id: int, user: CurrentUser, service: AuthServiceDep) -> None:
    """Block an account: it can no longer log in, and its tokens stop working."""
    service.turn_off(user_id, actor=user)


@router.post("/users/{user_id}/turn-on", dependencies=[ManagerOnly])
def turn_on_account(user_id: int, service: AuthServiceDep) -> UserRead:
    """Unblock an account."""
    return to_user_read(service.turn_on(user_id))
