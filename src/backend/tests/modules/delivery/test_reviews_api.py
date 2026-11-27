from collections.abc import Callable
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_OTHER_ID
from app.shared.auth import create_access_token


def test_mutual_reviews(
    client: TestClient, approved: UUID, auth_headers: Callable[..., dict[str, str]]
) -> None:
    path = f"/api/v1/projects/{approved}/reviews"
    profile = f"/api/v1/users/{STUB_BUILDER_ID}/reviews"
    for response in [client.get(path), client.get(profile), client.post(path, json={"rating": 4})]:
        assert response.status_code == 401 and response.json()["error"]["code"] == "UNAUTHENTICATED"
    stranger = {
        "Authorization": "Bearer " + create_access_token(STUB_CLIENT_OTHER_ID, "CLIENT").token
    }
    assert client.get(path, headers=stranger).status_code == 404
    assert client.post(path, headers=stranger, json={"rating": 3}).status_code == 404
    for data in [{"rating": 0}, {"rating": 6}, {"rating": 4, "comment": "x" * 1001}]:
        assert (
            client.post(path, headers=auth_headers(), json=data).json()["error"]["code"]
            == "VALIDATION_FAILED"
        )
    for role, rating in [("CLIENT", 4), ("BUILDER", 3)]:
        response = client.post(
            path, headers=auth_headers(role), json={"rating": rating, "comment": "Good work."}
        )
        assert response.status_code == 201
        assert response.json()["data"]["reviewer"]["role"] == role
        repeated = client.post(path, headers=auth_headers(role), json={"rating": 5})
        assert (
            repeated.status_code == 409
            and repeated.json()["error"]["code"] == "REVIEW_ALREADY_SUBMITTED"
        )
    assert len(client.get(path, headers=auth_headers("ADMIN")).json()["data"]) == 2
    reviews = client.get(profile, headers=auth_headers(), params={"pageSize": 1}).json()
    assert reviews["meta"]["totalItems"] == 1 and reviews["data"][0]["rating"] == 4
    assert client.get(f"/api/v1/users/{uuid4()}/reviews", headers=auth_headers()).status_code == 404
    builder = client.get(f"/api/v1/builders/{STUB_BUILDER_ID}", headers=auth_headers()).json()[
        "data"
    ]
    assert builder["ratingAvg"] == 4 and builder["ratingCount"] == 1
