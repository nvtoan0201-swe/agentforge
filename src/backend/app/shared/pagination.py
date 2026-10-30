"""Pagination of list endpoints (api-conventions.md, Sections 2 and 3)."""

import math
from dataclasses import dataclass
from typing import Annotated

from fastapi import Query

from app.shared.schemas import CamelModel

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


@dataclass(frozen=True)
class PageParams:
    page: int = 1
    page_size: int = DEFAULT_PAGE_SIZE

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size


def page_params(
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(alias="pageSize", ge=1, le=MAX_PAGE_SIZE)] = DEFAULT_PAGE_SIZE,
) -> PageParams:
    """FastAPI dependency: `?page=1&pageSize=20`."""
    return PageParams(page=page, page_size=page_size)


class PageMeta(CamelModel):
    page: int
    page_size: int
    total_items: int
    total_pages: int


class Page[T](CamelModel):
    """A page of items returned by services; routers return it as {"data": [...], "meta": {...}}."""

    data: list[T]
    meta: PageMeta

    @classmethod
    def build(cls, items: list[T], total_items: int, params: PageParams) -> "Page[T]":
        meta = PageMeta(
            page=params.page,
            page_size=params.page_size,
            total_items=total_items,
            total_pages=math.ceil(total_items / params.page_size),
        )
        return cls(data=items, meta=meta)
