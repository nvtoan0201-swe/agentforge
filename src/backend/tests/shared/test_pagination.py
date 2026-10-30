from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.shared.errors import register_error_handlers
from app.shared.pagination import Page, PageParams, page_params


def _client() -> TestClient:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/items")
    def list_items(params: Annotated[PageParams, Depends(page_params)]) -> Page[int]:
        items = list(range(57))
        return Page[int].build(
            items[params.offset : params.offset + params.page_size], len(items), params
        )

    return TestClient(app)


def test_defaults_are_page_1_and_size_20() -> None:
    body = _client().get("/items").json()

    assert body["meta"] == {"page": 1, "pageSize": 20, "totalItems": 57, "totalPages": 3}
    assert body["data"] == list(range(20))


def test_last_page_contains_the_remaining_items() -> None:
    body = _client().get("/items", params={"page": 3, "pageSize": 20}).json()

    assert body["data"] == list(range(40, 57))
    assert body["meta"]["page"] == 3


def test_page_size_above_100_is_rejected() -> None:
    response = _client().get("/items", params={"pageSize": 101})

    assert response.status_code == 400
    assert response.json()["error"]["details"][0]["field"] == "pageSize"


def test_page_below_1_is_rejected() -> None:
    response = _client().get("/items", params={"page": 0})

    assert response.status_code == 400


def test_empty_result_has_zero_pages() -> None:
    page = Page[int].build([], 0, PageParams())

    assert page.data == []
    assert page.meta.total_pages == 0
