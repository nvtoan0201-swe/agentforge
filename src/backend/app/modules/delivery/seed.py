"""Seed data of `delivery` (data-model.md, Section 6). Filled in by feature 009."""

from sqlalchemy.orm import Session


def seed(db: Session) -> None:
    """Create the module's seed rows. Must be idempotent."""
