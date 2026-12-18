"""Business rules for user accounts and login."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
    UnauthorizedError,
)
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.core.service import BaseService
from app.modules.auth.enums import UserRole
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository

# Checked when the email is unknown, so that login takes the same time either way.
# Otherwise the response time would reveal which emails have an account.
UNKNOWN_USER_HASH = hash_password("no account has this password")


class AuthService(BaseService):
    """Login and operations on user accounts."""

    def __init__(self, db: Session) -> None:
        super().__init__(db)
        self.users = UserRepository(db)

    def login(self, email: str, password: str) -> str:
        """Return an access token.

        Raises UnauthorizedError with the same message for an unknown email, a
        wrong password or a blocked account, to reveal nothing about the accounts.
        """
        user = self.users.get_by_email(email)
        password_hash = user.password_hash if user is not None else UNKNOWN_USER_HASH
        password_is_correct = verify_password(password, password_hash)
        if user is None or not password_is_correct or not user.is_active:
            raise UnauthorizedError("Incorrect email or password")
        return create_access_token(user.id)

    def get_user_from_token(self, token: str) -> User:
        """Return the user who sent the token.

        The user is loaded on every request, so blocking an account works
        immediately, even if its token has not expired.

        Raises UnauthorizedError if the token is invalid or the account is blocked.
        """
        user = self.users.get_by_id(decode_access_token(token))
        if user is None or not user.is_active:
            raise UnauthorizedError("Invalid or expired token")
        return user

    def get(self, user_id: int) -> User:
        """Return the user, active or not, or raise NotFoundError."""
        user = self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        return user

    def add_user(self, email: str, password: str, role: UserRole) -> User:
        """Create an account.

        Does not commit: the caller saves the account together with the client or
        courier it belongs to.

        Raises ConflictError if the email is already used.
        """
        email = email.lower()
        already_used = f"An account with the email {email} already exists"
        if self.users.get_by_email(email) is not None:
            raise ConflictError(already_used)
        user = User(email=email, password_hash=hash_password(password), role=role)
        try:
            return self.users.add(user)
        except IntegrityError as error:
            # Another request created the same account at the same moment.
            self.db.rollback()
            raise ConflictError(already_used) from error

    def change_password(self, user: User, old_password: str, new_password: str) -> None:
        """Replace the user's password.

        Raises BusinessRuleError if the old password is wrong.
        """
        if not verify_password(old_password, user.password_hash):
            raise BusinessRuleError("The old password is incorrect")
        user.password_hash = hash_password(new_password)
        self.db.commit()

    def turn_off(self, user_id: int, actor: User) -> None:
        """Block an account. The row is kept for the status history.

        Raises BusinessRuleError if the actor tries to block their own account.
        """
        if user_id == actor.id:
            raise BusinessRuleError("You cannot turn off your own account")
        self.users.delete(self.get(user_id))
        self.db.commit()

    def set_active(self, user_id: int, is_active: bool) -> None:
        """Block or unblock an account.

        Does not commit: the caller saves it together with the courier it
        belongs to.
        """
        self.get(user_id).is_active = is_active
        self.db.flush()

    def turn_on(self, user_id: int) -> User:
        """Unblock an account."""
        user = self.get(user_id)
        user.is_active = True
        self.db.commit()
        return user
