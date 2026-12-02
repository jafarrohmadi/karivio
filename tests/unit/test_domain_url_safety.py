import socket

import pytest

from domain.exceptions import UnsafeUrlError
from domain.url_safety import validate_public_http_url


def _fake_dns(ip):
    def getaddrinfo(host, port, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, port))]
    return getaddrinfo


@pytest.mark.parametrize("url", [
    "file:///etc/passwd",
    "ftp://example.com/file",
    "javascript:alert(1)",
    "",
    "not a url",
    "http://",
])
def test_non_http_or_malformed_urls_are_rejected(url):
    with pytest.raises(UnsafeUrlError):
        validate_public_http_url(url)


@pytest.mark.parametrize("url", [
    "http://localhost/admin",
    "http://127.0.0.1:8000/",
    "http://0.0.0.0/",
    "http://[::1]/",
    "http://service.local/",
    "http://db.internal/",
])
def test_loopback_and_internal_hostnames_are_rejected(url):
    with pytest.raises(UnsafeUrlError):
        validate_public_http_url(url)


@pytest.mark.parametrize("ip", ["169.254.169.254", "10.0.0.5", "192.168.1.10", "172.16.0.1"])
def test_hostnames_resolving_to_private_or_metadata_ips_are_rejected(monkeypatch, ip):
    monkeypatch.setattr(socket, "getaddrinfo", _fake_dns(ip))
    with pytest.raises(UnsafeUrlError):
        validate_public_http_url("https://rebind.example.com/path")


def test_public_url_is_accepted_and_trimmed(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", _fake_dns("93.184.216.34"))
    assert validate_public_http_url("  https://example.com/job?id=1  ") == "https://example.com/job?id=1"


def test_dns_failure_does_not_block_the_url(monkeypatch):
    def boom(*a, **k):
        raise socket.gaierror("no dns")
    monkeypatch.setattr(socket, "getaddrinfo", boom)
    assert validate_public_http_url("https://example.com") == "https://example.com"
