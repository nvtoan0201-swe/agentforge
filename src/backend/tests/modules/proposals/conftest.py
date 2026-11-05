"""Every integration scenario starts with the application subscribers, without leaked test hooks."""

from collections.abc import Iterator

import pytest

from app.main import MODULES
from app.shared.events import clear_subscribers


@pytest.fixture(autouse=True)
def isolated_subscribers() -> Iterator[None]:
    clear_subscribers()
    for _, events in MODULES:
        events.register_handlers()
    yield
    clear_subscribers()
