"""Database engine, session handling and the base class of all ORM models."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings

# One engine (and connection pool) for the whole application.
# echo=True logs every SQL query: development only.
engine = create_engine(get_settings().database_url, echo=True, pool_pre_ping=True)

# expire_on_commit=False keeps objects readable after commit() without a new query.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """Parent class of every ORM model.

    Alembic reads Base.metadata to generate migrations, so each new model must
    also be imported in app/core/models.py.
    """


def get_db() -> Generator[Session]:
    """Provide one database session per request and close it afterwards.

    This function never commits: services own the transaction. Anything left
    uncommitted is rolled back when the session closes.
    """
    with SessionLocal() as session:
        yield session


# Shortcut for route parameters: def route(db: DbSession)
DbSession = Annotated[Session, Depends(get_db)]
