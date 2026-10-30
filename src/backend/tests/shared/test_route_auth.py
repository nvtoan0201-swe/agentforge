"""Every non-public route must declare an auth dependency (auth-and-permissions.md, Section 4)."""

from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute

from app.shared.auth import CurrentUser, get_current_user, require_roles

API_PREFIX = "/api/v1"
PUBLIC_PREFIX = f"{API_PREFIX}/public/"
PUBLIC_AUTH_PATHS = {
    f"{API_PREFIX}/auth/register",
    f"{API_PREFIX}/auth/login",
    f"{API_PREFIX}/auth/refresh",
    f"{API_PREFIX}/auth/logout",
    f"{API_PREFIX}/auth/forgot-password",
    f"{API_PREFIX}/auth/reset-password",
}


def _depends_on_current_user(dependant: Dependant) -> bool:
    return any(
        sub.call is get_current_user or _depends_on_current_user(sub)
        for sub in dependant.dependencies
    )


def _is_public(path: str) -> bool:
    return path.startswith(PUBLIC_PREFIX) or path in PUBLIC_AUTH_PATHS


def unprotected_routes(app: FastAPI) -> list[str]:
    return [
        f"{sorted(route.methods or [])} {route.path}"
        for route in app.routes
        if isinstance(route, APIRoute)
        and route.path.startswith(API_PREFIX)
        and not _is_public(route.path)
        and not _depends_on_current_user(route.dependant)
    ]


def test_every_non_public_route_requires_authentication(api_app: FastAPI) -> None:
    assert unprotected_routes(api_app) == []


def test_checker_finds_a_route_without_auth() -> None:
    app = FastAPI()

    @app.get(f"{API_PREFIX}/wallet")
    def open_wallet() -> None:
        return None

    @app.get(f"{API_PREFIX}/requests")
    def protected(user: Annotated[CurrentUser, Depends(require_roles("CLIENT"))]) -> None:
        return None

    @app.get(f"{API_PREFIX}/public/agents/{{publicKey}}")
    def public_agent(publicKey: str) -> None:  # noqa: N803  # path name from the contract
        return None

    @app.post(f"{API_PREFIX}/auth/login")
    def login() -> None:
        return None

    assert unprotected_routes(app) == [f"['GET'] {API_PREFIX}/wallet"]
