"""Ensure every `accounts` test runs against a migrated, empty database."""

from collections.abc import Iterator

import pytest

from tests.conftest import _empty_all_tables


@pytest.fixture(autouse=True)
def _clean_accounts_tables(migrated_database: None) -> Iterator[None]:
    _empty_all_tables()
    yield
    _empty_all_tables()
