"""Every route commits its transaction before the response is sent (modules.md, Section 7).

A `yield` dependency runs its exit code after the response by default, so a client could read
the old data right after a successful write. `get_db` therefore uses `scope="function"`.
"""

from collections.abc import Iterable, Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute
from starlette.routing import BaseRoute

from app.shared.db import get_db


def api_routes(routes: Iterable[BaseRoute]) -> Iterator[APIRoute]:
    """Every APIRoute, also inside included routers (FastAPI keeps them as nested routers)."""
    for route in routes:
        if isinstance(route, APIRoute):
            yield route
        nested = getattr(route, "original_router", None)
        if nested is not None:
            yield from api_routes(nested.routes)


def _late_sessions(dependant: Dependant) -> bool:
    return any(
        (sub.call is get_db and sub.scope != "function") or _late_sessions(sub)
        for sub in dependant.dependencies
    )


def routes_committing_after_the_response(app: FastAPI) -> list[str]:
    return [
        f"{sorted(route.methods or [])} {route.path}"
        for route in api_routes(app.routes)
        if _late_sessions(route.dependant)
    ]


def test_the_check_sees_the_routes_of_every_module(api_app: FastAPI) -> None:
    assert len(list(api_routes(api_app.routes))) >= 70


def test_every_route_commits_before_the_response(api_app: FastAPI) -> None:
    assert routes_committing_after_the_response(api_app) == []


def test_checker_finds_a_session_committed_after_the_response() -> None:
    app = FastAPI()

    def other() -> Iterator[str]:
        yield "other"

    late_router = APIRouter()

    @late_router.get("/late")
    def late(db: Annotated[object, Depends(get_db)]) -> None:
        return None

    app.include_router(late_router, prefix="/api")

    @app.get("/early")
    def early(db: Annotated[object, Depends(get_db, scope="function")]) -> None:
        return None

    @app.get("/unrelated")
    def unrelated(value: Annotated[str, Depends(other)]) -> None:
        return None

    assert routes_committing_after_the_response(app) == ["['GET'] /late"]
