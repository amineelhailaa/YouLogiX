"""Pagination shared by every route that returns a list."""

from typing import Annotated

from fastapi import Query
from pydantic import BaseModel, Field


class PageParams(BaseModel):
    """Part of the list requested by the client."""

    offset: int = Field(default=0, ge=0, description="Number of items to skip")
    limit: int = Field(default=20, ge=1, le=100, description="Maximum number of items")


class Page[Item](BaseModel):
    """One page of results, with the total number of items."""

    items: list[Item]
    total: int
    offset: int
    limit: int


# Shortcut for route parameters: def route(page: PageQuery)
PageQuery = Annotated[PageParams, Query()]
