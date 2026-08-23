"""SSRF / egress URL guard for connectors ([08 §A.4], ADR-0019 M3).

Real connectors that fetch external content MUST route every candidate URL through
``validate_url`` before any network call. It fails closed: only ``http``/``https``,
never a host that resolves to a private/loopback/link-local/reserved/metadata
address. The M1.2 stub connectors do not fetch, so this is the guard the M3 HTTP
connectors are built on (and it is unit-tested standalone here).
"""

from __future__ import annotations

import ipaddress
import socket
from collections.abc import Callable
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from app.safety.errors import SsrfError

ALLOWED_SCHEMES = frozenset({"http", "https"})
_BLOCKED_HOSTNAMES = frozenset({"localhost", "ip6-localhost", "ip6-loopback"})
# Cloud instance-metadata endpoints (also caught by link-local, listed for clarity).
_METADATA_IPS = frozenset({"169.254.169.254", "fd00:ec2::254"})

# (host, port) -> list of resolved IP strings.
Resolver = Callable[[str, int], list[str]]


@dataclass(frozen=True)
class FetchPolicy:
    """Limits a safe fetch must enforce (used by M3 HTTP connectors)."""

    timeout_seconds: float = 10.0
    max_bytes: int = 5_000_000
    max_redirects: int = 3
    allowed_content_types: frozenset[str] = field(
        default_factory=lambda: frozenset(
            {"text/html", "text/plain", "application/json", "application/xml", "text/xml"}
        )
    )


def is_blocked_ip(ip_str: str) -> bool:
    """True if the IP is private / loopback / link-local / reserved / metadata."""
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        return True  # unparseable -> block
    if ip_str in _METADATA_IPS:
        return True
    return bool(
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    )


def _default_resolver(host: str, port: int) -> list[str]:
    infos = socket.getaddrinfo(host, port, proto=socket.IPPROTO_TCP)
    return [str(info[4][0]) for info in infos]


def validate_url(url: str, *, resolver: Resolver = _default_resolver) -> str:
    """Validate a fetch URL, resolving every address. Raises ``SsrfError`` if unsafe.

    Returns the URL unchanged when safe so callers can ``url = validate_url(url)``.
    """
    parts = urlsplit(url)
    if parts.scheme not in ALLOWED_SCHEMES:
        raise SsrfError(f"scheme {parts.scheme!r} not allowed (only http/https)")
    host = parts.hostname
    if not host:
        raise SsrfError("URL has no host")
    if host.lower() in _BLOCKED_HOSTNAMES:
        raise SsrfError(f"host {host!r} is not allowed")

    # A literal IP host must itself be public.
    try:
        ipaddress.ip_address(host)
        if is_blocked_ip(host):
            raise SsrfError(f"host IP {host!r} is in a blocked range")
        return url
    except ValueError:
        pass  # hostname, not a literal IP -> resolve below

    port = parts.port or (443 if parts.scheme == "https" else 80)
    try:
        addresses = resolver(host, port)
    except OSError as exc:
        raise SsrfError(f"could not resolve host {host!r}") from exc
    if not addresses:
        raise SsrfError(f"host {host!r} did not resolve")
    for addr in addresses:
        if is_blocked_ip(addr):
            raise SsrfError(f"host {host!r} resolves to blocked address {addr}")
    return url
