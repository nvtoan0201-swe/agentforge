"""Outbound URL rules of `shared/net.py`."""

import socket
from collections.abc import Iterable, Iterator
from typing import Any

import httpcore
import pytest

from app.shared import net
from app.shared.config import get_settings
from app.shared.net import (
    ActionCallError,
    UnsafeUrlError,
    call_action,
    require_public_action_url,
    require_public_https_url,
)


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


# ---------------------------------------------------------------- live API actions (009, R1, R4)


class FakeNetwork(httpcore.NetworkBackend):
    """Records every connection and the bytes sent; answers with a fixed HTTP response."""

    def __init__(
        self,
        response: list[bytes],
        peer: str | None = None,
        fail: Exception | None = None,
        read_fail: Exception | None = None,
    ) -> None:
        self.response = response
        self.peer = peer
        self.fail = fail
        self.read_fail = read_fail
        self.connected: list[tuple[str, int]] = []
        self.sni: list[str | None] = []
        self.written = b""
        self.connect_timeouts: list[float | None] = []
        self.read_timeouts: list[float | None] = []

    def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[Any] | None = None,
    ) -> httpcore.NetworkStream:
        self.connected.append((host, port))
        self.connect_timeouts.append(timeout)
        if self.fail is not None:
            raise self.fail
        return FakeStream(self, (self.peer or host, port))


class FakeStream(httpcore.MockStream):
    def __init__(self, network: FakeNetwork, peer: tuple[str, int]) -> None:
        super().__init__(list(network.response))
        self.network = network
        self.peer = peer

    def read(self, max_bytes: int, timeout: float | None = None) -> bytes:
        self.network.read_timeouts.append(timeout)
        if self.network.read_fail is not None:
            raise self.network.read_fail
        return super().read(max_bytes, timeout)

    def write(self, buffer: bytes, timeout: float | None = None) -> None:
        self.network.written += buffer

    def start_tls(
        self, ssl_context: Any, server_hostname: str | None = None, timeout: float | None = None
    ) -> httpcore.NetworkStream:
        self.network.sni.append(server_hostname)
        return self

    def get_extra_info(self, info: str) -> Any:
        return self.peer if info == "server_addr" else super().get_extra_info(info)


PUBLIC_IP = "93.184.216.34"


def _http(status: str, body: bytes, headers: str = "") -> list[bytes]:
    head = f"HTTP/1.1 {status}\r\nContent-Length: {len(body)}\r\n{headers}\r\n".encode()
    return [head, body]


@pytest.fixture
def resolve_public(monkeypatch: pytest.MonkeyPatch) -> None:
    def resolve(host: str, port: int, **_: object) -> list[tuple[object, ...]]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (PUBLIC_IP, port))]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)


def _use(monkeypatch: pytest.MonkeyPatch, network: FakeNetwork) -> FakeNetwork:
    monkeypatch.setattr(net, "_network_backend", lambda: network)
    return network


@pytest.mark.usefixtures("resolve_public")
def test_get_action_connects_to_the_checked_address_with_the_original_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b'{"slots": ["09:00"]}')))

    result = call_action("GET", "https://api.example.test/slots", {"date": "2026-11-25"})

    assert result == {"slots": ["09:00"]}
    assert network.connected == [(PUBLIC_IP, 443)]
    assert network.sni == ["api.example.test"]
    assert network.written.startswith(b"GET /slots?date=2026-11-25 HTTP/1.1\r\n")
    assert b"Host: api.example.test\r\n" in network.written


@pytest.mark.usefixtures("resolve_public")
def test_post_action_sends_parameters_as_json_and_returns_text(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b"booked")))

    result = call_action("POST", "https://api.example.test/book", {"date": "2026-11-25"})

    assert result == "booked"
    assert network.written.startswith(b"POST /book HTTP/1.1\r\n")
    assert network.written.endswith(b'{"date":"2026-11-25"}')


@pytest.mark.parametrize(
    "url",
    [
        "http://api.example.test/slots",
        "https://localhost/slots",
        "https://127.0.0.1/slots",
        "https://10.0.0.1/slots",
        "https://169.254.169.254/latest/meta-data",
        "https://[::1]/slots",
    ],
)
@pytest.mark.usefixtures("allow_private_hosts")
def test_unsafe_action_urls_are_refused_even_with_the_development_override(
    monkeypatch: pytest.MonkeyPatch, url: str
) -> None:
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b"{}")))

    with pytest.raises(ActionCallError):
        call_action("GET", url, {})

    assert network.connected == []


@pytest.mark.usefixtures("allow_private_hosts")
def test_name_resolving_to_a_private_address_is_refused_with_the_override(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def resolve(host: str, port: int, **_: object) -> list[tuple[object, ...]]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.168.1.5", port))]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)

    with pytest.raises(ActionCallError):
        require_public_action_url("https://rebind.example.test/slots")


def test_a_rebinding_name_cannot_reach_the_private_address(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = iter([PUBLIC_IP, "10.0.0.7", "10.0.0.7"])

    def resolve(host: str, port: int, **_: object) -> list[tuple[object, ...]]:
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (next(answers), port))]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b"{}")))

    call_action("GET", "https://rebind.example.test/slots", {})

    assert network.connected == [(PUBLIC_IP, 443)]


@pytest.mark.usefixtures("resolve_public")
def test_a_connection_to_another_peer_is_stopped_before_sending(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b"{}"), peer="10.0.0.9"))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/slots", {})

    assert network.written == b""


@pytest.mark.usefixtures("resolve_public")
def test_redirects_are_not_followed(monkeypatch: pytest.MonkeyPatch) -> None:
    network = _use(
        monkeypatch,
        FakeNetwork(_http("302 Found", b"", "Location: https://10.0.0.1/admin\r\n")),
    )

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/slots", {})

    assert network.connected == [(PUBLIC_IP, 443)]


@pytest.mark.usefixtures("resolve_public")
def test_a_body_over_5_mb_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    chunk = b"x" * (1024 * 1024)
    head = b"HTTP/1.1 200 OK\r\nConnection: close\r\n\r\n"
    _use(monkeypatch, FakeNetwork([head, *[chunk] * 6]))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/big", {})


@pytest.mark.usefixtures("resolve_public")
def test_an_announced_body_over_5_mb_is_refused_before_reading(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    head = f"HTTP/1.1 200 OK\r\nContent-Length: {6 * 1024 * 1024}\r\n\r\n".encode()
    _use(monkeypatch, FakeNetwork([head]))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/big", {})


@pytest.mark.parametrize("error", [httpcore.ConnectTimeout("slow"), httpcore.ConnectError("down")])
@pytest.mark.usefixtures("resolve_public")
def test_connection_failures_become_action_failures(
    monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    _use(monkeypatch, FakeNetwork([], fail=error))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/slots", {})


@pytest.mark.usefixtures("resolve_public")
def test_an_error_status_is_an_action_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    _use(monkeypatch, FakeNetwork(_http("500 Internal Server Error", b"oops")))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/slots", {})


@pytest.mark.usefixtures("resolve_public")
def test_a_read_timeout_becomes_an_action_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    network = _use(monkeypatch, FakeNetwork([], read_fail=httpcore.ReadTimeout("slow answer")))

    with pytest.raises(ActionCallError):
        call_action("GET", "https://api.example.test/slots", {})

    assert network.written.startswith(b"GET /slots HTTP/1.1\r\n")


@pytest.mark.usefixtures("resolve_public")
def test_calls_use_5_s_to_connect_and_10_s_to_read(monkeypatch: pytest.MonkeyPatch) -> None:
    network = _use(monkeypatch, FakeNetwork(_http("200 OK", b"{}")))

    call_action("GET", "https://api.example.test/slots", {})

    assert network.connect_timeouts == [5.0]
    assert network.read_timeouts and set(network.read_timeouts) == {10.0}
