"""Smoke tests of the whole application against the test database."""

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.main import API_PREFIX, MODULES


def test_all_eight_modules_are_registered() -> None:
    names = {router.__name__.split(".")[2] for router, _ in MODULES}

    assert names == {
        "accounts",
        "requests",
        "proposals",
        "agents",
        "testchat",
        "wallet",
        "delivery",
        "admin",
    }


def test_api_documentation_is_served(client: TestClient) -> None:
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").json()["info"]["title"] == "AgentForge API"


def test_unknown_api_route_uses_the_error_format(client: TestClient) -> None:
    response = client.get(f"{API_PREFIX}/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_cors_allows_the_frontend_with_credentials(client: TestClient) -> None:
    response = client.options(
        f"{API_PREFIX}/wallet",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "GET"},
    )

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert response.headers["access-control-allow-credentials"] == "true"


def test_first_migration_enables_pgvector(db: Session) -> None:
    extension = db.execute(text("SELECT extname FROM pg_extension WHERE extname = 'vector'"))

    assert extension.scalar() == "vector"
