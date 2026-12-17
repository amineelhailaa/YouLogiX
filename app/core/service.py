"""Base class inherited by the modules' services."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError


class BaseService:
    """Holds the session and the transaction handling shared by every service.

    Repositories never commit: only services do.
    """

    def __init__(self, db: Session) -> None:
        self.db = db

    def _commit(self, conflict_message: str) -> None:
        """Save the changes, or raise ConflictError if the database refuses them.

        Use it when a constraint can fail even though the service checked first:
        two simultaneous requests can both pass the check, and the database then
        refuses the second one.
        """
        try:
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(conflict_message) from error
