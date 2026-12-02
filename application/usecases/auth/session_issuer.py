"""
application/usecases/auth/session_issuer.py
Opens a login session. Shared by Login and Register so the token and lifetime rules live in one place.
"""
from datetime import datetime, timedelta
from typing import Callable

from application.interfaces.auth import SessionRepository
from domain.auth import SESSION_LIFETIME_DAYS


class SessionIssuer:
    def __init__(self, sessions: SessionRepository, new_token: Callable[[], str],
                 now: Callable[[], datetime] = datetime.now):
        self._sessions, self._new_token, self._now = sessions, new_token, now

    def issue(self, user_id: str) -> str:
        """Store a new session for `user_id` valid for SESSION_LIFETIME_DAYS and return its token."""
        token = self._new_token()
        self._sessions.create(token, user_id, (self._now() + timedelta(days=SESSION_LIFETIME_DAYS)).isoformat())
        return token
