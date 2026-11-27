"""Outbound URL rules (Vision Document, Section 6.3): `https` only, and no private, local or
otherwise non-public addresses.

- `require_public_https_url`: the AI provider base URL that a builder saves for the preview
  (ADR-011). `NET_ALLOW_PRIVATE_HOSTS=true` (development only) relaxes its address check.
- `require_public_action_url` and `call_action`: live API actions of hosted agents (feature 009,
  research R1 and R4). No setting relaxes them. The connection goes only to an address that passed
  the check, and the peer address of the socket is verified before anything is sent. These two
  functions and their constants are also copied into the exported `run_agent.py`.
"""

import ipaddress
import json
import socket
import ssl
from collections.abc import Iterable, Iterator
from typing import Any, Literal
from urllib.parse import urlsplit

import httpcore
import httpx

from app.shared.config import get_settings

CONNECT_TIMEOUT_SECONDS = 5.0
READ_TIMEOUT_SECONDS = 10.0
MAX_RESPONSE_BYTES = 5 * 1024 * 1024

Address = ipaddress.IPv4Address | ipaddress.IPv6Address


class UnsafeUrlError(ValueError):
    """The URL breaks an outbound rule; the message says which one and is safe to show."""


class ActionCallError(Exception):
    """A live API action was refused or failed; the agent tells the model it is unavailable."""


def require_public_https_url(url: str) -> None:
    """Raise `UnsafeUrlError` unless `url` uses https and its host resolves only to public
    addresses. `NET_ALLOW_PRIVATE_HOSTS=true` (development only) skips the address check."""
    parts = urlsplit(url)
    if parts.scheme != "https":
        raise UnsafeUrlError("must start with https://")
    if not parts.hostname:
        raise UnsafeUrlError("must contain a host name")
    if parts.username or parts.password:
        raise UnsafeUrlError("must not contain a user name or password")
    if get_settings().net_allow_private_hosts:
        return
    for address in _resolve(parts.hostname, parts.port or 443):
        if not address.is_global:
            raise UnsafeUrlError("must not point to a private or local address")


def require_public_action_url(url: str) -> list[Address]:
    """The addresses of an action URL, resolved once; `ActionCallError` unless the URL uses https,
    has a host name and no user info, and every resolved address is public. No setting relaxes
    this check."""
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ActionCallError("the action URL must start with https:// and contain a host name")
    if parts.username or parts.password:
        raise ActionCallError("the action URL must not contain a user name or password")
    try:
        addresses = _resolve(parts.hostname, parts.port or 443)
    except UnsafeUrlError as exc:
        raise ActionCallError(str(exc)) from exc
    if not addresses or any(not address.is_global for address in addresses):
        raise ActionCallError("the action URL must point only to public addresses")
    return addresses


def call_action(method: Literal["GET", "POST"], url: str, parameters: dict[str, Any]) -> Any:
    """Call a live API action: parameters as query string for GET and as a JSON body for POST.
    Returns the parsed JSON body, or the text when it is not JSON. Raises `ActionCallError` for a
    refused URL, a connection to another address, a redirect, an error status, a timeout or a
    body over `MAX_RESPONSE_BYTES`."""
    address = require_public_action_url(url)[0]
    parts = urlsplit(url)
    timeout = httpx.Timeout(READ_TIMEOUT_SECONDS, connect=CONNECT_TIMEOUT_SECONDS)
    transport = _PinnedTransport(address)
    with httpx.Client(
        transport=transport, timeout=timeout, follow_redirects=False, trust_env=False
    ) as client:
        request = client.build_request(
            method,
            httpx.URL(url).copy_with(host=str(address)),
            headers={"Host": parts.netloc},
            params=parameters if method == "GET" else None,
            json=parameters if method == "POST" else None,
            extensions={"sni_hostname": parts.hostname},
        )
        try:
            response = client.send(request, stream=True)
            try:
                return _read_result(response)
            finally:
                response.close()
        except (
            httpx.HTTPError,
            httpcore.TimeoutException,
            httpcore.NetworkError,
            httpcore.ProtocolError,
            ssl.SSLError,
        ) as exc:
            raise ActionCallError(f"the action call failed: {type(exc).__name__}") from exc


def _read_result(response: httpx.Response) -> Any:
    if not 200 <= response.status_code < 300:
        raise ActionCallError(f"the action answered with status {response.status_code}")
    length = response.headers.get("content-length", "")
    if length.isdigit() and int(length) > MAX_RESPONSE_BYTES:
        raise ActionCallError("the action answer is larger than 5 MB")
    body = bytearray()
    for chunk in response.iter_bytes():
        body += chunk
        if len(body) > MAX_RESPONSE_BYTES:
            raise ActionCallError("the action answer is larger than 5 MB")
    text = body.decode(response.encoding or "utf-8", errors="replace")
    try:
        return json.loads(text)
    except ValueError:
        return text


def _network_backend() -> httpcore.NetworkBackend:
    """The real network; tests replace it."""
    return httpcore.SyncBackend()


class _PinnedNetworkBackend(httpcore.NetworkBackend):
    """Connects only to the checked address and verifies the peer before anything is sent."""

    def __init__(self, address: Address, inner: httpcore.NetworkBackend) -> None:
        self._address = address
        self._inner = inner

    def connect_tcp(
        self,
        host: str,
        port: int,
        timeout: float | None = None,
        local_address: str | None = None,
        socket_options: Iterable[Any] | None = None,
    ) -> httpcore.NetworkStream:
        if _parse_address(host) != self._address:
            raise httpcore.ConnectError("refused a connection to an address that was not checked")
        stream = self._inner.connect_tcp(host, port, timeout, local_address, socket_options)
        peer = stream.get_extra_info("server_addr")
        if not peer or _parse_address(str(peer[0])) != self._address:
            stream.close()
            raise httpcore.ConnectError(
                "the connection reached another address than the checked one"
            )
        return stream

    def connect_unix_socket(
        self,
        path: str,
        timeout: float | None = None,
        socket_options: Iterable[Any] | None = None,
    ) -> httpcore.NetworkStream:
        raise httpcore.ConnectError("unix sockets are not allowed for API actions")

    def sleep(self, seconds: float) -> None:
        self._inner.sleep(seconds)


class _PinnedTransport(httpx.BaseTransport):
    """An httpx transport over an httpcore pool that uses `_PinnedNetworkBackend`."""

    def __init__(self, address: Address) -> None:
        self._pool = httpcore.ConnectionPool(
            ssl_context=ssl.create_default_context(),
            max_connections=1,
            retries=0,
            network_backend=_PinnedNetworkBackend(address, _network_backend()),
        )

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        if not isinstance(request.stream, Iterable):
            raise TypeError("API actions are sent with a synchronous request body")
        core_request = httpcore.Request(
            method=request.method,
            url=httpcore.URL(
                scheme=request.url.raw_scheme,
                host=request.url.raw_host,
                port=request.url.port,
                target=request.url.raw_path,
            ),
            headers=request.headers.raw,
            content=request.stream,
            extensions=request.extensions,
        )
        core_response = self._pool.handle_request(core_request)
        if not isinstance(core_response.stream, Iterable):
            raise TypeError("the connection pool returned an asynchronous response body")
        return httpx.Response(
            status_code=core_response.status,
            headers=core_response.headers,
            stream=_ResponseStream(core_response.stream),
            extensions=core_response.extensions,
        )

    def close(self) -> None:
        self._pool.close()


class _ResponseStream(httpx.SyncByteStream):
    def __init__(self, stream: Iterable[bytes]) -> None:
        self._stream = stream

    def __iter__(self) -> Iterator[bytes]:
        yield from self._stream

    def close(self) -> None:
        close = getattr(self._stream, "close", None)
        if callable(close):
            close()


def _parse_address(value: str) -> Address | None:
    try:
        return ipaddress.ip_address(value.strip("[]").split("%")[0])
    except ValueError:
        return None


def _resolve(host: str, port: int) -> list[Address]:
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except (socket.gaierror, UnicodeError) as exc:
        raise UnsafeUrlError("host name cannot be resolved") from exc
    return [ipaddress.ip_address(info[4][0]) for info in infos]
