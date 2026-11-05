"""Reject pending proposals in the request cancellation transaction."""

from sqlalchemy.orm import Session

from app.modules.proposals.repository import reject_open
from app.shared.events import RequestCancelled, subscribe


def request_cancelled(db: Session, event: RequestCancelled) -> None:
    reject_open(db, event.request_id)


def register_handlers() -> None:
    subscribe(RequestCancelled, request_cancelled)
