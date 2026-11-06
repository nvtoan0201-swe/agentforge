"""API tests for the seven `requests` endpoints (docs/test/003-requests-tests.md)."""

from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import (
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
    STUB_PENDING_BUILDER_ID,
)
from app.modules.requests import repository as requests_repository
from app.modules.requests import service as requests_service
from app.modules.requests.models import Request
from app.shared.ai import ChatMessage, ChatResult
from app.shared.ai.fake import FAKE_BRIEF, FakeChatModel
from app.shared.ai.protocol import ResponseFormat
from app.shared.auth import create_access_token
from app.shared.errors import AppError
from app.shared.events import RequestCancelled, clear_subscribers, subscribe
from tests.modules.requests.helpers import (
    BRIEF,
    DESCRIPTION,
    complete_draft_values,
    count_requests,
    create_request,
    future_deadline,
    read_request,
)

AuthHeaders = Callable[..., dict[str, str]]

PREFIX = "/api/v1/requests"


def _create(
    client: TestClient,
    auth_headers: AuthHeaders,
    description: str = DESCRIPTION,
) -> dict[str, Any]:
    response = client.post(PREFIX, json={"description": description}, headers=auth_headers())
    assert response.status_code == 201, response.text
    data: dict[str, Any] = response.json()["data"]
    return data


def _answer(
    client: TestClient,
    auth_headers: AuthHeaders,
    request_id: str,
    answers: Sequence[str | None],
) -> Any:
    return client.post(
        f"{PREFIX}/{request_id}/answers",
        json={"answers": answers},
        headers=auth_headers(),
    )


def _other_client_headers() -> dict[str, str]:
    token = create_access_token(STUB_CLIENT_OTHER_ID, "CLIENT").token
    return {"Authorization": f"Bearer {token}"}


def _pending_builder_headers() -> dict[str, str]:
    token = create_access_token(STUB_PENDING_BUILDER_ID, "BUILDER").token
    return {"Authorization": f"Bearer {token}"}


class _FixedModel:
    """A ChatModel double that returns one fixed JSON object."""

    def __init__(self, data: dict[str, Any] | None) -> None:
        self._data = data

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        return ChatResult(content="{}", data=self._data)


class _FailingModel:
    def __init__(self, code: str) -> None:
        self._code = code

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        raise AppError(self._code)


class _FlakyModel:
    """Fail the first call, then behave like the deterministic fake model."""

    def __init__(self) -> None:
        self.calls = 0
        self._fake = FakeChatModel()

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.calls += 1
        if self.calls == 1:
            raise AppError("AI_PROVIDER_ERROR")
        return self._fake.complete(messages, response_format=response_format)


# ------------------------------------------------------------------ create


@pytest.mark.parametrize(
    ("length", "expected_status"),
    [(19, 400), (20, 201), (5_000, 201), (5_001, 400)],
    ids=["too-short", "minimum", "maximum", "too-long"],
)
def test_create_request_accepts_only_descriptions_of_20_to_5000_characters(
    client: TestClient,
    auth_headers: AuthHeaders,
    length: int,
    expected_status: int,
) -> None:
    response = client.post(
        PREFIX,
        json={"description": "a" * length},
        headers=auth_headers(),
    )

    assert response.status_code == expected_status
    if expected_status == 400:
        assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    else:
        data = response.json()["data"]
        assert data["status"] == "DRAFT"
        assert data["client"]["id"] == str(STUB_CLIENT_ID)
        assert data["client"]["displayName"] == "Client One"
        assert data["title"] is None
        assert data["brief"] is None
        assert data["budgetCents"] is None
        assert data["deadline"] is None
        assert data["proposalCount"] == 0
        assert 2 <= len(data["followUp"]) <= 3
        assert all(item["answer"] is None for item in data["followUp"])


def test_only_a_client_can_create_a_request(client: TestClient, auth_headers: AuthHeaders) -> None:
    response = client.post(
        PREFIX,
        json={"description": DESCRIPTION},
        headers=auth_headers("BUILDER"),
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


# ------------------------------------------------------------------ answers


def test_answer_questions_rejects_an_unanswered_question(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)

    response = _answer(
        client,
        auth_headers,
        draft["id"],
        ["Customers", None, "When legal advice is requested"],
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REQUEST_QUESTIONS_UNANSWERED"
    detail = client.get(f"{PREFIX}/{draft['id']}", headers=auth_headers()).json()["data"]
    assert detail["brief"] is None
    assert detail["title"] is None
    assert all(item["answer"] is None for item in detail["followUp"])


def test_answer_questions_generates_the_brief(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)
    answers = [
        "Customers visiting our website",
        "The price list and opening hours",
        "When someone asks for legal advice",
    ]

    response = _answer(client, auth_headers, draft["id"], answers)

    assert response.status_code == 200
    data = response.json()["data"]
    assert data["status"] == "DRAFT"
    assert data["title"] == "Customer support assistant"
    assert data["brief"] == FAKE_BRIEF
    assert [item["answer"] for item in data["followUp"]] == answers


def test_answer_questions_is_draft_only(client: TestClient, auth_headers: AuthHeaders) -> None:
    request = create_request(status="PUBLISHED")

    response = _answer(client, auth_headers, str(request.id), ["a", "b", "c"])

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REQUEST_NOT_EDITABLE"


def test_answer_questions_does_not_let_another_client_regenerate_the_brief(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)

    response = client.post(
        f"{PREFIX}/{draft['id']}/answers",
        json={"answers": ["a", "b", "c"]},
        headers=_other_client_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_malformed_follow_up_output_does_not_create_a_request(
    client: TestClient,
    auth_headers: AuthHeaders,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        requests_service,
        "get_chat_model",
        lambda: _FixedModel({"questions": ["only one question"]}),
    )

    response = client.post(
        PREFIX,
        json={"description": DESCRIPTION},
        headers=auth_headers(),
    )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "AI_PROVIDER_ERROR"
    assert count_requests() == 0


def test_malformed_brief_output_preserves_the_draft(
    client: TestClient,
    auth_headers: AuthHeaders,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    draft = _create(client, auth_headers)
    monkeypatch.setattr(
        requests_service,
        "get_chat_model",
        lambda: _FixedModel(
            {
                "suggestedTitle": "Broken brief",
                "brief": {**BRIEF, "sampleQuestions": []},
            }
        ),
    )

    response = _answer(
        client,
        auth_headers,
        draft["id"],
        ["Customers", "Price list", "Legal questions"],
    )

    assert response.status_code == 502
    assert response.json()["error"]["code"] == "AI_PROVIDER_ERROR"
    stored = read_request(UUID(draft["id"]))
    assert stored is not None
    assert stored.brief is None
    assert all(item["answer"] is None for item in stored.follow_up)


def test_ai_timeout_preserves_the_draft(
    client: TestClient,
    auth_headers: AuthHeaders,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    draft = _create(client, auth_headers)
    monkeypatch.setattr(
        requests_service,
        "get_chat_model",
        lambda: _FailingModel("AI_PROVIDER_TIMEOUT"),
    )

    response = _answer(
        client,
        auth_headers,
        draft["id"],
        ["Customers", "Price list", "Legal questions"],
    )

    assert response.status_code == 504
    assert response.json()["error"]["code"] == "AI_PROVIDER_TIMEOUT"
    stored = read_request(UUID(draft["id"]))
    assert stored is not None
    assert stored.brief is None


# ------------------------------------------------------------------ edit


def test_owner_updates_a_draft(client: TestClient, auth_headers: AuthHeaders) -> None:
    draft = _create(client, auth_headers)
    deadline = future_deadline()

    response = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={
            "title": "Bakery support assistant",
            "brief": BRIEF,
            "budgetCents": 250_000,
            "deadline": deadline.isoformat(),
        },
        headers=auth_headers(),
    )

    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["title"] == "Bakery support assistant"
    assert data["brief"] == BRIEF
    assert data["budgetCents"] == 250_000
    assert data["deadline"] == deadline.isoformat()
    assert data["status"] == "DRAFT"


def test_published_request_cannot_be_edited(client: TestClient, auth_headers: AuthHeaders) -> None:
    request = create_request(status="PUBLISHED", title="Original title")

    response = client.patch(
        f"{PREFIX}/{request.id}",
        json={"title": "Changed title"},
        headers=auth_headers(),
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REQUEST_NOT_EDITABLE"
    stored = read_request(request.id)
    assert stored is not None
    assert stored.title == "Original title"


def test_update_rejects_a_deadline_before_tomorrow_utc(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)
    today = datetime.now(UTC).date()

    response = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"deadline": today.isoformat()},
        headers=auth_headers(),
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert response.json()["error"]["details"][0]["field"] == "deadline"


def test_empty_update_is_rejected_and_changes_nothing(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)
    client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"title": "Kept title"},
        headers=auth_headers(),
    )

    response = client.patch(f"{PREFIX}/{draft['id']}", json={}, headers=auth_headers())

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    stored = read_request(UUID(draft["id"]))
    assert stored is not None
    assert stored.title == "Kept title"


def test_null_clears_title_budget_and_deadline(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)
    client.patch(
        f"{PREFIX}/{draft['id']}",
        json={
            "title": "Old title",
            "budgetCents": 1_000,
            "deadline": future_deadline().isoformat(),
        },
        headers=auth_headers(),
    )

    response = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"title": None, "budgetCents": None, "deadline": None},
        headers=auth_headers(),
    )

    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert (data["title"], data["budgetCents"], data["deadline"]) == (None, None, None)
    stored = read_request(UUID(draft["id"]))
    assert stored is not None
    assert (stored.title, stored.budget_cents, stored.deadline) == (None, None, None)


def test_null_brief_and_unknown_fields_are_rejected(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)

    null_response = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"brief": None},
        headers=auth_headers(),
    )
    unknown_response = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"status": "PUBLISHED"},
        headers=auth_headers(),
    )

    assert null_response.status_code == 400
    assert null_response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert unknown_response.status_code == 400
    assert unknown_response.json()["error"]["code"] == "VALIDATION_FAILED"


# ------------------------------------------------------------------ publish


@pytest.mark.parametrize(
    "overrides",
    [
        {"title": None},
        {"budget_cents": None},
        {"deadline": None},
        {"brief": None},
        {"brief": {**BRIEF, "goal": ""}},
        {"brief": {**BRIEF, "scope": "   "}},
        {"brief": {**BRIEF, "sampleQuestions": []}},
    ],
    ids=[
        "no-title",
        "no-budget",
        "no-deadline",
        "no-brief",
        "empty-goal",
        "empty-scope",
        "no-sample-questions",
    ],
)
def test_publish_rejects_an_incomplete_draft(
    client: TestClient, auth_headers: AuthHeaders, overrides: dict[str, Any]
) -> None:
    values = {**complete_draft_values(), **overrides}
    request = create_request(status="DRAFT", **values)

    response = client.post(f"{PREFIX}/{request.id}/publish", headers=auth_headers())

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REQUEST_INCOMPLETE"
    stored = read_request(request.id)
    assert stored is not None
    assert stored.status == "DRAFT"


def test_publish_rejects_a_deadline_equal_to_today_utc(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    today = datetime.now(UTC).date()
    request = create_request(
        status="DRAFT",
        **{**complete_draft_values(), "deadline": today},
    )

    response = client.post(f"{PREFIX}/{request.id}/publish", headers=auth_headers())

    assert response.status_code == 409
    assert response.json()["error"]["code"] in {
        "REQUEST_INCOMPLETE",
        "VALIDATION_FAILED",
    }
    stored = read_request(request.id)
    assert stored is not None
    assert stored.status == "DRAFT"


def test_publish_sets_published_at_once(client: TestClient, auth_headers: AuthHeaders) -> None:
    request = create_request(status="DRAFT", **complete_draft_values())

    first = client.post(f"{PREFIX}/{request.id}/publish", headers=auth_headers())
    assert first.status_code == 200, first.text
    data = first.json()["data"]
    assert data["status"] == "PUBLISHED"
    assert data["publishedAt"] is not None
    published_at = data["publishedAt"]

    second = client.post(f"{PREFIX}/{request.id}/publish", headers=auth_headers())
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "REQUEST_NOT_EDITABLE"

    after = client.get(f"{PREFIX}/{request.id}", headers=auth_headers()).json()["data"]
    assert after["publishedAt"] == published_at


def test_cannot_publish_another_clients_draft(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    request = create_request(status="DRAFT", **complete_draft_values())

    response = client.post(f"{PREFIX}/{request.id}/publish", headers=_other_client_headers())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


# ------------------------------------------------------------------ cancel and events


def test_cancel_draft_and_published_requests_publishes_one_event_each(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = create_request(status="DRAFT", **complete_draft_values())
    published = create_request(status="PUBLISHED")
    events: list[RequestCancelled] = []

    def record_event(_: Any, event: RequestCancelled) -> None:
        events.append(event)

    subscribe(RequestCancelled, record_event)
    try:
        draft_response = client.post(f"{PREFIX}/{draft.id}/cancel", headers=auth_headers())
        published_response = client.post(f"{PREFIX}/{published.id}/cancel", headers=auth_headers())

        assert draft_response.status_code == 200, draft_response.text
        assert published_response.status_code == 200, published_response.text
        assert draft_response.json()["data"]["status"] == "CANCELLED"
        assert published_response.json()["data"]["status"] == "CANCELLED"
        assert [event.request_id for event in events] == [draft.id, published.id]

        repeat = client.post(f"{PREFIX}/{draft.id}/cancel", headers=auth_headers())
        assert repeat.status_code == 409
        assert repeat.json()["error"]["code"] == "REQUEST_NOT_EDITABLE"
        assert len(events) == 2
    finally:
        clear_subscribers()


def test_cancel_rejects_assigned_requests_without_an_event(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    request = create_request(status="ASSIGNED")
    events: list[RequestCancelled] = []

    def record_event(_: Any, event: RequestCancelled) -> None:
        events.append(event)

    subscribe(RequestCancelled, record_event)
    try:
        response = client.post(f"{PREFIX}/{request.id}/cancel", headers=auth_headers())
    finally:
        clear_subscribers()

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REQUEST_NOT_EDITABLE"
    assert events == []
    stored = read_request(request.id)
    assert stored is not None
    assert stored.status == "ASSIGNED"


def test_cannot_cancel_another_clients_request(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    request = create_request(status="DRAFT")

    response = client.post(f"{PREFIX}/{request.id}/cancel", headers=_other_client_headers())

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


# ------------------------------------------------------------------ list and filters


def _seed_list_requests() -> tuple[Request, Request, Request, Request]:
    now = datetime.now(UTC)
    bakery = create_request(
        status="PUBLISHED",
        title="Bakery assistant",
        brief={**BRIEF, "goal": "Answer bakery questions from the owner's documents."},
        budget_cents=1_000,
        deadline=future_deadline(20),
        published_at=now - timedelta(days=3),
    )
    clinic = create_request(
        status="PUBLISHED",
        title="Dental clinic assistant",
        brief={**BRIEF, "goal": "Answer dental clinic questions about appointments."},
        budget_cents=2_000,
        deadline=future_deadline(10),
        published_at=now - timedelta(days=2),
    )
    law = create_request(
        status="PUBLISHED",
        title="Law firm assistant",
        brief={**BRIEF, "goal": "Answer legal questions from the firm's documents."},
        budget_cents=3_000,
        deadline=future_deadline(5),
        published_at=now - timedelta(days=1),
    )
    draft = create_request(
        status="DRAFT",
        title="Draft bakery plan",
        brief={**BRIEF, "goal": "Answer bakery questions."},
    )
    return bakery, clinic, law, draft


def test_builder_lists_only_published_requests_in_documented_order(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    bakery, clinic, law, _ = _seed_list_requests()

    response = client.get(PREFIX, headers=auth_headers("BUILDER"))

    assert response.status_code == 200, response.text
    body = response.json()
    assert [item["id"] for item in body["data"]] == [
        str(law.id),
        str(clinic.id),
        str(bakery.id),
    ]
    assert body["meta"] == {
        "page": 1,
        "pageSize": 20,
        "totalItems": 3,
        "totalPages": 1,
    }


def test_builder_filters_by_keyword_and_budget(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    _, clinic, _, _ = _seed_list_requests()

    keyword = client.get(f"{PREFIX}?q=CLINIC", headers=auth_headers("BUILDER"))
    budget = client.get(
        f"{PREFIX}?minBudgetCents=1500&maxBudgetCents=2500",
        headers=auth_headers("BUILDER"),
    )
    outside = client.get(f"{PREFIX}?minBudgetCents=5000", headers=auth_headers("BUILDER"))

    assert [item["id"] for item in keyword.json()["data"]] == [str(clinic.id)]
    assert [item["id"] for item in budget.json()["data"]] == [str(clinic.id)]
    assert outside.json()["data"] == []
    assert outside.json()["meta"]["totalItems"] == 0


def test_builder_can_sort_and_page_by_budget(client: TestClient, auth_headers: AuthHeaders) -> None:
    bakery, clinic, law, _ = _seed_list_requests()

    response = client.get(
        f"{PREFIX}?sort=budgetCents&page=2&pageSize=1",
        headers=auth_headers("BUILDER"),
    )

    assert response.status_code == 200, response.text
    body = response.json()
    assert [item["id"] for item in body["data"]] == [str(clinic.id)]
    assert body["meta"] == {
        "page": 2,
        "pageSize": 1,
        "totalItems": 3,
        "totalPages": 3,
    }

    descending = client.get(f"{PREFIX}?sort=-budgetCents", headers=auth_headers("BUILDER"))
    assert [item["id"] for item in descending.json()["data"]] == [
        str(law.id),
        str(clinic.id),
        str(bakery.id),
    ]


def test_builder_cannot_filter_to_a_non_published_status(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    _seed_list_requests()

    response = client.get(f"{PREFIX}?status=DRAFT", headers=auth_headers("BUILDER"))

    assert response.status_code == 200
    assert response.json()["data"] == []
    assert response.json()["meta"]["totalItems"] == 0


def test_client_lists_only_their_own_requests(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    own = create_request(status="DRAFT", title="Mine")
    create_request(status="PUBLISHED", client_id=STUB_CLIENT_OTHER_ID, title="Not mine")

    response = client.get(PREFIX, headers=auth_headers())
    other = client.get(PREFIX, headers=_other_client_headers())

    assert [item["id"] for item in response.json()["data"]] == [str(own.id)]
    assert [item["title"] for item in other.json()["data"]] == ["Not mine"]


def test_admin_lists_every_request(client: TestClient, auth_headers: AuthHeaders) -> None:
    first = create_request(status="DRAFT", title="Mine")
    second = create_request(status="PUBLISHED", client_id=STUB_CLIENT_OTHER_ID, title="Not mine")

    response = client.get(PREFIX, headers=auth_headers("ADMIN"))

    assert response.status_code == 200
    assert {item["id"] for item in response.json()["data"]} == {
        str(first.id),
        str(second.id),
    }


def test_pending_builder_cannot_list_requests(
    client: TestClient,
) -> None:
    response = client.get(PREFIX, headers=_pending_builder_headers())

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BUILDER_NOT_APPROVED"


def test_min_budget_greater_than_max_is_rejected_before_querying(
    client: TestClient,
    auth_headers: AuthHeaders,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_if_called(*args: Any, **kwargs: Any) -> None:
        pytest.fail("repository.list_requests must not run for an invalid budget range")

    monkeypatch.setattr(requests_repository, "list_requests", fail_if_called)

    response = client.get(
        f"{PREFIX}?minBudgetCents=200&maxBudgetCents=100",
        headers=auth_headers(),
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert response.json()["error"]["details"][0]["field"] == "minBudgetCents"


def test_deadline_before_filter_and_keyword_in_brief_goal(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    bakery = create_request(
        status="PUBLISHED",
        title="Bakery assistant",
        brief={**BRIEF, "goal": "Answer questions about sourdough bread."},
        deadline=future_deadline(3),
    )
    clinic = create_request(
        status="PUBLISHED",
        title="Clinic assistant",
        brief={**BRIEF, "goal": "Answer questions about appointments."},
        deadline=future_deadline(30),
    )
    before = (datetime.now(UTC).date() + timedelta(days=6)).isoformat()

    deadline_response = client.get(
        f"{PREFIX}?deadlineBefore={before}", headers=auth_headers("BUILDER")
    )
    keyword_response = client.get(f"{PREFIX}?q=sourdough", headers=auth_headers("BUILDER"))

    assert [item["id"] for item in deadline_response.json()["data"]] == [str(bakery.id)]
    assert [item["id"] for item in keyword_response.json()["data"]] == [str(bakery.id)]
    assert clinic.id != bakery.id


# ------------------------------------------------------------------ detail and permissions


def test_detail_visibility(client: TestClient, auth_headers: AuthHeaders) -> None:
    draft = create_request(status="DRAFT", title="Draft")
    published = create_request(status="PUBLISHED", title="Published")
    assigned = create_request(status="ASSIGNED", title="Assigned")
    assigned_to_other = create_request(
        status="ASSIGNED", title="Assigned to another builder", assigned_builder_id=uuid4()
    )
    other_published = create_request(
        status="PUBLISHED", client_id=STUB_CLIENT_OTHER_ID, title="Other"
    )

    owner = client.get(f"{PREFIX}/{draft.id}", headers=auth_headers())
    other_client = client.get(f"{PREFIX}/{draft.id}", headers=_other_client_headers())
    other_clients_published = client.get(
        f"{PREFIX}/{published.id}", headers=_other_client_headers()
    )
    admin = client.get(f"{PREFIX}/{draft.id}", headers=auth_headers("ADMIN"))
    builder_published = client.get(f"{PREFIX}/{published.id}", headers=auth_headers("BUILDER"))
    builder_other = client.get(f"{PREFIX}/{other_published.id}", headers=auth_headers("BUILDER"))
    builder_draft = client.get(f"{PREFIX}/{draft.id}", headers=auth_headers("BUILDER"))
    builder_assigned = client.get(f"{PREFIX}/{assigned.id}", headers=auth_headers("BUILDER"))
    builder_not_assigned = client.get(
        f"{PREFIX}/{assigned_to_other.id}", headers=auth_headers("BUILDER")
    )

    assert owner.status_code == 200
    assert other_client.status_code == 404
    assert other_clients_published.status_code == 404
    assert admin.status_code == 200
    assert builder_published.status_code == 200
    assert builder_other.status_code == 200
    assert builder_draft.status_code == 404
    assert builder_assigned.status_code == 200
    assert builder_not_assigned.status_code == 404
    assert other_client.json()["error"]["code"] == "NOT_FOUND"


def test_missing_request_returns_not_found(client: TestClient, auth_headers: AuthHeaders) -> None:
    response = client.get(
        f"{PREFIX}/00000000-0000-4000-8000-0000000000ff",
        headers=auth_headers(),
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_pending_builder_cannot_open_a_request(
    client: TestClient,
) -> None:
    published = create_request(status="PUBLISHED")

    response = client.get(f"{PREFIX}/{published.id}", headers=_pending_builder_headers())

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BUILDER_NOT_APPROVED"


# ------------------------------------------------------------------ limits and retries


def test_create_requests_are_rate_limited_without_a_partial_row(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    headers = auth_headers()
    statuses = [
        client.post(PREFIX, json={"description": DESCRIPTION}, headers=headers).status_code
        for _ in range(21)
    ]
    limited = client.post(PREFIX, json={"description": DESCRIPTION}, headers=headers)

    assert statuses == [201] * 20 + [429]
    assert limited.status_code == 429
    assert limited.json()["error"]["code"] == "RATE_LIMITED"
    assert "Retry-After" in limited.headers
    assert count_requests() == 20


def test_retry_after_an_ai_failure_creates_only_one_request(
    client: TestClient,
    auth_headers: AuthHeaders,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    model = _FlakyModel()
    monkeypatch.setattr(requests_service, "get_chat_model", lambda: model)

    failed = client.post(PREFIX, json={"description": DESCRIPTION}, headers=auth_headers())
    assert failed.status_code == 502
    assert failed.json()["error"]["code"] == "AI_PROVIDER_ERROR"
    assert count_requests() == 0

    retried = client.post(PREFIX, json={"description": DESCRIPTION}, headers=auth_headers())
    assert retried.status_code == 201
    assert count_requests() == 1
    assert model.calls == 2


def test_regenerating_the_brief_keeps_the_client_edited_title(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    draft = _create(client, auth_headers)
    first = _answer(
        client,
        auth_headers,
        draft["id"],
        ["Customers", "Price list", "Legal questions"],
    )
    assert first.status_code == 200

    edited = client.patch(
        f"{PREFIX}/{draft['id']}",
        json={"title": "My bakery helper"},
        headers=auth_headers(),
    )
    assert edited.status_code == 200

    regenerated = _answer(
        client,
        auth_headers,
        draft["id"],
        ["Website visitors", "Opening hours", "A human request"],
    )

    assert regenerated.status_code == 200
    data = regenerated.json()["data"]
    assert data["title"] == "My bakery helper"
    assert data["brief"] == FAKE_BRIEF
    assert [item["answer"] for item in data["followUp"]] == [
        "Website visitors",
        "Opening hours",
        "A human request",
    ]


def test_list_survives_a_request_whose_client_is_unknown(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    orphan = create_request(status="PUBLISHED", client_id=UUID(int=999), title="Orphan")

    response = client.get(PREFIX, headers=auth_headers("ADMIN"))

    assert response.status_code == 200, response.text
    [item] = response.json()["data"]
    assert item["id"] == str(orphan.id)
    assert item["client"]["id"] == str(UUID(int=999))


def test_client_can_list_newest_drafts_first(client: TestClient, auth_headers: AuthHeaders) -> None:
    published = create_request(status="PUBLISHED", title="Published first")
    draft = create_request(status="DRAFT", title="Draft later")

    default = client.get(PREFIX, headers=auth_headers())
    newest = client.get(f"{PREFIX}?sort=-createdAt", headers=auth_headers())

    assert [item["id"] for item in default.json()["data"]] == [str(published.id), str(draft.id)]
    assert [item["id"] for item in newest.json()["data"]] == [str(draft.id), str(published.id)]


def test_keyword_wildcards_are_not_patterns(client: TestClient, auth_headers: AuthHeaders) -> None:
    create_request(status="PUBLISHED", title="Bakery assistant")

    underscore = client.get(f"{PREFIX}?q=bak_ry", headers=auth_headers("BUILDER"))
    percent = client.get(f"{PREFIX}?q=%25", headers=auth_headers("BUILDER"))

    assert underscore.status_code == 200
    assert underscore.json()["data"] == []
    assert percent.status_code == 200
    assert percent.json()["data"] == []
