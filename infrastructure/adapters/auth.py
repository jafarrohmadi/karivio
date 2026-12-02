"""
infrastructure/adapters/auth.py
Adapters that satisfy the authentication ports with the existing repositories and helpers.
"""
import os
import smtplib
from email.message import EmailMessage
from typing import Any, Dict, Optional

from fastapi import HTTPException

from domain.entities.user import User
from domain.exceptions import RateLimitedError
import logging

log = logging.getLogger(__name__)


class SqlUserRepository:
    def __init__(self, users):
        self._users = users

    def get_by_email(self, email: str) -> Optional[User]:
        row = self._users.get_user_by_email(email)
        return User.from_row(row) if row else None

    def create(self, user_id: str, email: str, full_name: str, password_hash: str, whatsapp: str, tier: str) -> User:
        row = self._users.create_user(
            user_id=user_id, email=email, full_name=full_name, password_hash=password_hash, whatsapp=whatsapp, tier=tier
        )
        return User.from_row(row)

    def touch_last_login(self, user_id: str) -> None:
        self._users.update_last_login(user_id)

    def delete_account(self, user_id: str) -> None:
        self._users.delete_user_account_and_data(user_id)


class SqlSessionRepository:
    def __init__(self, sessions):
        self._sessions = sessions

    def create(self, token: str, user_id: str, expires_at: str) -> None:
        self._sessions.create_session(token=token, user_id=user_id, expires_at=expires_at)

    def delete(self, token: str) -> None:
        self._sessions.delete_session(token)

    def create_password_reset(self, token: str, user_id: str, expires_at: str) -> None:
        self._sessions.create_password_reset(token, user_id, expires_at)

    def consume_password_reset(self, token: str, new_password_hash: str) -> Optional[str]:
        return self._sessions.consume_password_reset(token, new_password_hash)


class Pbkdf2PasswordHasher:
    def hash(self, password: str) -> str:
        from core.auth import hash_password
        return hash_password(password)

    def verify(self, password: str, hashed: str) -> bool:
        from core.auth import verify_password
        return verify_password(password, hashed)


class InMemoryLoginThrottle:
    """Wraps the process-local failed-login counters in core.deps."""

    def check(self, key: str) -> None:
        from core.deps import check_login_rate_limit
        try:
            check_login_rate_limit(key)
        except HTTPException as exc:
            raise RateLimitedError(str(exc.detail))

    def record_failure(self, key: str) -> None:
        from core.deps import record_failed_login
        record_failed_login(key)

    def reset(self, key: str) -> None:
        from core.deps import reset_login_attempts
        reset_login_attempts(key)


class CandidateProfileInitializer:
    def initialize(self, user: User) -> None:
        from core.deps import get_profile_data
        get_profile_data(user=user.to_dict())


class SqlStarterAnswers:
    def __init__(self, qa):
        self._qa = qa

    def add(self, user_id: str, category: str, question: str, answer: str) -> None:
        self._qa.add_qa(category=category, question=question, answer=answer, user_id=user_id)


class SqlReferralRepository:
    def __init__(self, referrals):
        self._referrals = referrals

    def ensure_code(self, user_id: str, full_name: str) -> str:
        return self._referrals.ensure_referral_code(user_id, full_name)

    def apply_signup(self, user_id: str, full_name: str, code: str) -> bool:
        return self._referrals.apply_referral_signup(user_id, full_name, code)

    def summary(self, user_id: str, full_name: str) -> Dict[str, Any]:
        return self._referrals.get_referral_summary(user_id, full_name)


class SmtpResetLinkSender:
    """Sends the reset email when SMTP_HOST is configured. The link is never logged or returned to the client."""

    def send(self, to_email: str, reset_url: str) -> bool:
        sent = self._send_smtp(to_email, reset_url)
        if not sent:
            # The link carries the reset token, so it is never logged; without SMTP the user cannot reset.
            log.warning("Password-reset email not sent: SMTP is not configured or failed")
        return sent

    @staticmethod
    def _send_smtp(to_email: str, reset_url: str) -> bool:
        host = os.environ.get("SMTP_HOST", "").strip()
        if not host:
            return False
        port = int(os.environ.get("SMTP_PORT", "587"))
        user = os.environ.get("SMTP_USER", "").strip()
        secret = os.environ.get("SMTP_PASS", "").strip()
        sender = os.environ.get("SMTP_FROM", user or "".join(["noreply", "@", "karivio.id"])).strip()
        msg = EmailMessage()
        msg["Subject"] = "Reset Kata Sandi Akun Karivio"
        msg["From"] = sender
        msg["To"] = to_email
        msg.set_content(
            f"Halo,\n\nKami menerima permintaan reset kata sandi untuk akun Karivio Anda.\n"
            f"Klik tautan berikut (berlaku 30 menit):\n{reset_url}\n\n"
            f"Jika Anda tidak merasa meminta reset ini, abaikan email ini."
        )
        try:
            with smtplib.SMTP(host, port, timeout=8) as s:
                s.starttls()
                if user and secret:
                    s.login(user, secret)
                s.send_message(msg)
            return True
        except Exception as e:
            log.warning("Password-reset email could not be sent: %s", e)
            return False
