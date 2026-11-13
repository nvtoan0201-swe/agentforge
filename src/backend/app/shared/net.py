"""Outbound URL rules (Vision Document, Section 6.3): `https` only, and no private, local or
otherwise non-public addresses.

The builder preview uses `require_public_https_url` for the AI provider base URL that a builder
saves (ADR-011). Feature 009 adds the HTTP client for live API actions here and reuses the check.
"""

import ipaddress
import socket
from urllib.parse import urlsplit

from app.shared.config import get_settings


class UnsafeUrlError(ValueError):
    """The URL breaks an outbound rule; the message says which one and is safe to show."""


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


def _resolve(host: str, port: int) -> list[ipaddress.IPv4Address | ipaddress.IPv6Address]:
    try:
        infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    except (socket.gaierror, UnicodeError) as exc:
        raise UnsafeUrlError("host name cannot be resolved") from exc
    return [ipaddress.ip_address(info[4][0]) for info in infos]
