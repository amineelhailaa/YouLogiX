"""Create a manager account from the terminal.

Run it once to create the first manager, who can then create every other
account through the API:

    uv run python -m app.create_manager
"""

import sys
from getpass import getpass

from pydantic import ValidationError

from app.core import models  # noqa: F401  (loads every table, so foreign keys can be resolved)
from app.core.database import SessionLocal, engine
from app.core.exceptions import ConflictError
from app.modules.auth.enums import UserRole
from app.modules.auth.schemas import UserCreate
from app.modules.auth.service import AuthService


def main() -> int:
    """Ask for an email and a password, then create the manager.

    Returns the exit code: 0 on success, 1 on error.
    """
    # Keep the terminal readable: do not print every SQL query.
    engine.echo = False

    email = input("Email: ")
    password = getpass("Password: ")
    if getpass("Password again: ") != password:
        print("The passwords do not match.")
        return 1

    # The same checks as the API: email format, password length.
    try:
        data = UserCreate(email=email, password=password, role=UserRole.MANAGER)
    except ValidationError as error:
        for problem in error.errors():
            print(f"{problem['loc'][0]}: {problem['msg']}")
        return 1

    with SessionLocal() as db:
        try:
            user = AuthService(db).add_user(
                data.email, data.password.get_secret_value(), data.role
            )
        except ConflictError as error:
            print(error.message)
            return 1
        db.commit()
        print(f"Manager {user.email} created.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
