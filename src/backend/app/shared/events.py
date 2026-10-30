"""Domain events between modules (modules.md, Section 6).

Events are dispatched synchronously, in the same process and the same database transaction as the
publisher. If a handler raises, the error propagates to the publisher and the whole transaction is
rolled back. Subscribers register their handlers in their own `modules/<module>/events.py`.
"""

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session


@dataclass(frozen=True)
class DomainEvent:
    """Base class of every event."""


@dataclass(frozen=True)
class UserRegistered(DomainEvent):
    user_id: UUID
    role: Literal["CLIENT", "BUILDER", "ADMIN"]


@dataclass(frozen=True)
class RequestCancelled(DomainEvent):
    request_id: UUID


@dataclass(frozen=True)
class AgentVersionSubmitted(DomainEvent):
    project_id: UUID
    version_id: UUID
    version_no: int


@dataclass(frozen=True)
class ProjectApproved(DomainEvent):
    project_id: UUID
    client_id: UUID
    builder_id: UUID


@dataclass(frozen=True)
class ProjectChangesRequested(DomainEvent):
    project_id: UUID
    revision_count: int


@dataclass(frozen=True)
class ProjectClosed(DomainEvent):
    project_id: UUID
    outcome: Literal["APPROVED", "CANCELLED"]


type EventHandler[E: DomainEvent] = Callable[[Session, E], None]

_handlers: defaultdict[type[DomainEvent], list[EventHandler[DomainEvent]]] = defaultdict(list)


def subscribe[E: DomainEvent](event_type: type[E], handler: EventHandler[E]) -> None:
    """Register `handler(db, event)` for `event_type`; registering a handler twice is a no-op."""
    handlers = _handlers[event_type]
    if handler not in handlers:
        handlers.append(handler)  # type: ignore[arg-type]  # keyed by the event's own type


def publish(db: Session, event: DomainEvent) -> None:
    """Call every handler of the event's type, in registration order, inside `db`'s transaction."""
    for handler in list(_handlers[type(event)]):
        handler(db, event)


def clear_subscribers() -> None:
    """Remove every handler. Used by tests."""
    _handlers.clear()
