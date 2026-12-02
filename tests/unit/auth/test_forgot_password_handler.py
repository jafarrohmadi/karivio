"""The forgot-password endpoint must never hand the reset link to the caller, only to the mailbox."""
import dataclasses

import pytest
from starlette.requests import Request

from application.usecases.auth.password_reset import RequestPasswordResetResult
from core.config import settings
from handlers.auth import api_auth_forgot_password
from schemas.auth import ForgotPasswordRequest

RESET_URL = "http://localhost:8001/reset-password?token=" + "a" * 64


class FakeRequestReset:
    def __init__(self, email_sent):
        self.email_sent = email_sent

    def execute(self, email, base_url):
        return RequestPasswordResetResult(reset_url=RESET_URL, email_sent=self.email_sent)


def make_request(ip):
    return Request({"type": "http", "method": "POST", "path": "/api/auth/forgot-password", "headers": [],
                    "query_string": b"", "client": (ip, 5000), "server": ("localhost", 8001), "scheme": "http"})


@pytest.mark.parametrize("ip", ["127.0.0.1", "::1", "203.0.113.9"])
@pytest.mark.parametrize("email_sent", [True, False])
@pytest.mark.parametrize("dev_mode", [True, False])
def test_the_reset_link_is_never_in_the_response(monkeypatch, ip, email_sent, dev_mode):
    monkeypatch.setattr("handlers.auth.settings", dataclasses.replace(settings, dev_mode=dev_mode))
    monkeypatch.setattr("handlers.auth.check_endpoint_rate_limit", lambda *a, **kw: None)
    resp = api_auth_forgot_password(ForgotPasswordRequest(email="budi@example.com"), make_request(ip),
                                    usecase=FakeRequestReset(email_sent))
    assert resp["status"] == "success"
    assert "token=" not in str(resp) and "reset-password" not in str(resp)
