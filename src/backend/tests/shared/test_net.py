"""Outbound URL rules of `shared/net.py`."""

import socket
from collections.abc import Iterator

import pytest

from app.shared.config import get_settings
from app.shared.net import UnsafeUrlError, require_public_https_url


@pytest.fixture
def allow_private_hosts(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("NET_ALLOW_PRIVATE_HOSTS", "true")
    get_settings.cache_clear()
    yield
    monkeypatch.delenv("NET_ALLOW_PRIVATE_HOSTS")
    get_settings.cache_clear()


def test_public_https_address_is_allowed() -> None:
    require_public_https_url("https://8.8.8.8/v1")


@pytest.mark.parametrize(
    ("url", "reason"),
    [
        ("http://8.8.8.8/v1", "https"),
        ("https:///v1", "host"),
        ("https://user:secret@8.8.8.8/v1", "user name"),
        ("https://127.0.0.1/v1", "private or local"),
        ("https://10.1.2.3/v1", "private or local"),
        ("https://169.254.169.254/latest", "private or local"),
        ("https://[::1]/v1", "private or local"),
    ],
)
def test_unsafe_urls_are_rejected(url: str, reason: str) -> None:
    with pytest.raises(UnsafeUrlError, match=reason):
        require_public_https_url(url)


def test_host_name_resolving_to_a_private_address_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def resolve(host: str, port: int, **_: object) -> list[tuple[object, ...]]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.5", port))]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)

    with pytest.raises(UnsafeUrlError, match="private or local"):
        require_public_https_url("https://rebind.example.test/v1")


def test_unknown_host_name_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    def resolve(host: str, port: int, **_: object) -> list[tuple[object, ...]]:
        raise socket.gaierror("not found")

    monkeypatch.setattr(socket, "getaddrinfo", resolve)

    with pytest.raises(UnsafeUrlError, match="cannot be resolved"):
        require_public_https_url("https://missing.example.test/v1")


@pytest.mark.usefixtures("allow_private_hosts")
def test_development_setting_allows_private_hosts_but_still_requires_https() -> None:
    require_public_https_url("https://127.0.0.1/v1")
    with pytest.raises(UnsafeUrlError, match="https"):
        require_public_https_url("http://127.0.0.1/v1")
