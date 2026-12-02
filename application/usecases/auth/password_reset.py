"""
application/usecases/auth/password_reset.py
Forgot / reset password. A reset link is valid for 30 minutes and works once.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Optional

from application.interfaces.auth import PasswordHasher, ResetLinkSender, SessionRepository, UserRepository
from domain.auth import (
    MIN_PASSWORD_LENGTH,
    MIN_RESET_TOKEN_LENGTH,
    RESET_TOKEN_LIFETIME_MINUTES,
    normalize_email,
    validate_reset_email,
)
from domain.exceptions import InvalidResetTokenError, WeakPasswordError


@dataclass(frozen=True)
class RequestPasswordResetResult:
    reset_url: Optional[str]  # None when the email is not registered (never revealed to the caller)
    email_sent: bool


class RequestPasswordReset:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionRepository,
        sender: ResetLinkSender,
        new_token: Callable[[], str],
        now: Callable[[], datetime] = datetime.now,
    ):
        self._users, self._sessions, self._sender = users, sessions, sender
        self._new_token, self._now = new_token, now

    def execute(self, email: str, base_url: str) -> RequestPasswordResetResult:
        email = normalize_email(email)
        validate_reset_email(email)
        user = self._users.get_by_email(email)
        if not user:
            return RequestPasswordResetResult(reset_url=None, email_sent=False)
        token = self._new_token()
        expires_at = (self._now() + timedelta(minutes=RESET_TOKEN_LIFETIME_MINUTES)).isoformat()
        self._sessions.create_password_reset(token, user.id, expires_at)
        reset_url = f"{base_url.rstrip('/')}/reset-password?token={token}"
        return RequestPasswordResetResult(reset_url=reset_url, email_sent=self._sender.send(email, reset_url))


class ResetPassword:
    def __init__(self, sessions: SessionRepository, hasher: PasswordHasher):
        self._sessions, self._hasher = sessions, hasher

    def execute(self, token: str, new_password: str) -> str:
        """Returns the id of the user whose password changed."""
        token = (token or "").strip()
        if len(token) < MIN_RESET_TOKEN_LENGTH:
            raise InvalidResetTokenError("Token reset tidak valid.")
        if len(new_password or "") < MIN_PASSWORD_LENGTH:
            raise WeakPasswordError("Kata sandi baru minimal 6 karakter.")
        user_id = self._sessions.consume_password_reset(token, self._hasher.hash(new_password))
        if not user_id:
            raise InvalidResetTokenError("Tautan reset sudah kedaluwarsa atau telah digunakan.")
        return user_id
