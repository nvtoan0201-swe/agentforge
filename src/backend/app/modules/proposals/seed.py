"""Seed data of `proposals` (data-model.md, Section 6). Filled in by feature 005."""

from sqlalchemy.orm import Session


def seed(db: Session) -> None:
    """Create the module's seed rows. Must be idempotent."""
