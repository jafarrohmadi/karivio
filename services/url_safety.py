"""
services/url_safety.py
OWASP A10 SSRF guard for user-supplied URLs. No HTTP framework dependencies.
"""


class UnsafeUrlError(ValueError):
    """Raised when a URL is malformed or points to an internal/non-public target."""


def validate_public_http_url(raw_url: str) -> str:
    """OWASP A10 (SSRF Guard): Tolak skema non-HTTP(S) & IP internal/loopback/metadata."""
    import ipaddress
    import socket
    from urllib.parse import urlparse

    parsed = urlparse((raw_url or "").strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise UnsafeUrlError("URL harus diawali http:// atau https:// yang valid.")
    host = parsed.hostname.strip().lower()
    if host in ("localhost", "127.0.0.1", "0.0.0.0", "::1") or host.endswith(".local") or host.endswith(".internal"):
        raise UnsafeUrlError("URL jaringan internal tidak diizinkan.")
    try:
        infos = socket.getaddrinfo(host, parsed.port or (443 if parsed.scheme == "https" else 80), type=socket.SOCK_STREAM)
        for info in infos:
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                raise UnsafeUrlError("Alamat IP target internal tidak diizinkan.")
    except UnsafeUrlError:
        raise
    except Exception:
        pass
    return raw_url.strip()
