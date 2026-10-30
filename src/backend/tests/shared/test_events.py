from collections.abc import Iterator
from typing import cast
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.shared.events import (
    ProjectChangesRequested,
    ProjectClosed,
    RequestCancelled,
    clear_subscribers,
    publish,
    subscribe,
)

FAKE_DB = cast(Session, object())


@pytest.fixture(autouse=True)
def _no_subscribers() -> Iterator[None]:
    clear_subscribers()
    yield
    clear_subscribers()


def test_publish_calls_only_handlers_of_that_event_type_in_order() -> None:
    received: list[str] = []
    subscribe(RequestCancelled, lambda db, event: received.append(f"first {event.request_id}"))
    subscribe(RequestCancelled, lambda db, event: received.append("second"))
    subscribe(ProjectClosed, lambda db, event: received.append("wrong"))
    request_id = uuid4()

    publish(FAKE_DB, RequestCancelled(request_id=request_id))

    assert received == [f"first {request_id}", "second"]


def test_handler_receives_the_publishers_session() -> None:
    sessions: list[Session] = []
    subscribe(ProjectClosed, lambda db, event: sessions.append(db))

    publish(FAKE_DB, ProjectClosed(project_id=uuid4(), outcome="APPROVED"))

    assert sessions == [FAKE_DB]


def test_handler_error_reaches_the_publisher() -> None:
    def failing_handler(db: Session, event: RequestCancelled) -> None:
        raise RuntimeError("handler failed")

    subscribe(RequestCancelled, failing_handler)

    with pytest.raises(RuntimeError):
        publish(FAKE_DB, RequestCancelled(request_id=uuid4()))


def test_subscribing_the_same_handler_twice_calls_it_once() -> None:
    calls: list[RequestCancelled] = []

    def handler(db: Session, event: RequestCancelled) -> None:
        calls.append(event)

    subscribe(RequestCancelled, handler)
    subscribe(RequestCancelled, handler)
    publish(FAKE_DB, RequestCancelled(request_id=uuid4()))

    assert len(calls) == 1


def test_project_changes_requested_carries_the_new_revision_count() -> None:
    received: list[tuple[object, int]] = []
    subscribe(
        ProjectChangesRequested,
        lambda db, event: received.append((db, event.revision_count)),
    )
    project_id = uuid4()

    publish(
        FAKE_DB,
        ProjectChangesRequested(project_id=project_id, revision_count=1),
    )

    assert received == [(FAKE_DB, 1)]
