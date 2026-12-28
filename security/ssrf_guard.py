"""SSRF protection for outbound HTTP diagnostics and browser reproduction."""
import ipaddress
import socket
from typing import Iterable, Optional
from urllib.parse import urlparse


class SSRFBlockedError(ValueError):
    """Raised when a target URL violates SSRF safety rules."""


BLOCKED_HOSTS = {
    "169.254.169.254",  # AWS/GCP/Azure link-local metadata
    "metadata.google.internal",
    "metadata",
}


def validate_target_url(
    url: str,
    allowed_domains: Optional[Iterable[str]] = None,
    allow_localhost: bool = False,
) -> str:
    """Validate that a URL is safe to fetch (no SSRF, private IPs, or disallowed schemes)."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise SSRFBlockedError(f"Disallowed URL scheme: {parsed.scheme!r}")

    hostname = (parsed.hostname or "").lower()
    if not hostname:
        raise SSRFBlockedError("URL is missing a hostname")

    if hostname in BLOCKED_HOSTS:
        raise SSRFBlockedError(f"Blocked metadata host: {hostname}")

    allowed_set = {d.lower().strip() for d in (allowed_domains or []) if d.strip()}
    if allowed_set and hostname not in allowed_set:
        if not any(hostname.endswith("." + d) for d in allowed_set):
            raise SSRFBlockedError(f"Host {hostname!r} is not in allowed target domains")

    if hostname in {"localhost", "127.0.0.1", "::1"}:
        if not allow_localhost and hostname not in allowed_set:
            raise SSRFBlockedError(f"Loopback host blocked: {hostname}")
        return url

    try:
        ip = ipaddress.ip_address(hostname)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise SSRFBlockedError(f"Private/reserved IP blocked: {ip}")
    except ValueError:
        # Hostname is a domain name; attempt DNS resolution to block DNS rebinding to private IPs
        try:
            infos = socket.getaddrinfo(hostname, None)
            for info in infos:
                resolved = ipaddress.ip_address(info[4][0])
                if resolved.is_private or resolved.is_loopback or resolved.is_link_local or resolved.is_reserved:
                    raise SSRFBlockedError(f"Domain {hostname!r} resolved to private IP {resolved}")
        except socket.gaierror:
            # Allow offline unit tests with allowlisted domains to fail cleanly at HTTP layer
            pass

    return url
