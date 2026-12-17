"""Generic repository inherited by the modules' repositories."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import Base


class BaseRepository[Model : Base]:
    """Database operations shared by every module.

    Subclasses set `model` to their ORM class:

        class ZoneRepository(BaseRepository[Zone]):
            model = Zone

    Repositories contain no business rules and never commit: services do.
    """

    model: type[Model]

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, entity_id: int) -> Model | None:
        """Return the entity, or None if it does not exist."""
        return self.db.get(self.model, entity_id)

    def count(self) -> int:
        """Return the total number of rows in the table."""
        return self.db.scalar(select(func.count()).select_from(self.model)) or 0

    def add(self, entity: Model) -> Model:
        """Insert the entity and return it with its generated id.

        flush() sends the SQL without committing the transaction.
        """
        self.db.add(entity)
        self.db.flush()
        return entity

    def delete(self, entity: Model) -> None:
        """Permanently delete the row, without committing.

        Raises IntegrityError if another table still references it.
        """
        self.db.delete(entity)
        self.db.flush()
