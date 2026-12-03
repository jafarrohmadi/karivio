"""
application/usecases/auth/extension_link.py
Hands a signed-in dashboard session over to the browser extension, so the user does not sign in twice.
"""
from typing import Any, Callable, Mapping

from application.usecases.auth.session_issuer import SessionIssuer
from domain.exceptions import PermissionDeniedError


class LinkExtension:
    """Issues the extension its own session token (revocable on its own, like a second login)."""

    def __init__(self, issuer: SessionIssuer, record: Callable[[str, str], None] = lambda uid, msg: None):
        self._issuer, self._record = issuer, record

    def execute(self, user: Mapping[str, Any], via_cookie: bool) -> str:
        # Only the dashboard (cookie session) may mint a token; a Bearer token cannot copy itself.
        if not via_cookie:
            raise PermissionDeniedError("Hubungkan ekstensi dari dashboard Karivio.")
        token = self._issuer.issue(user["id"])
        self._record(user["id"], "Ekstensi browser terhubung otomatis dari dashboard.")
        return token
