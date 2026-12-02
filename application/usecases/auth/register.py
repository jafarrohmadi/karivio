"""
application/usecases/auth/register.py
Create an account (tier UNPAID until a payment is confirmed), seed starter data, apply an
invitation code and open a session.
"""
import logging
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Callable

from application.interfaces.auth import (
    PasswordHasher,
    ProfileInitializer,
    ReferralRepository,
    SessionRepository,
    StarterAnswers,
    UserRepository,
)
from application.interfaces.common import ActivityLog
from domain.auth import SESSION_LIFETIME_DAYS, STARTER_ANSWERS, normalize_email, validate_registration
from domain.entities.user import User
from domain.exceptions import EmailAlreadyRegisteredError, RegistrationFailedError

log = logging.getLogger(__name__)
_DUPLICATE_MESSAGE = "Email ini sudah terdaftar. Silakan gunakan menu Masuk."


@dataclass(frozen=True)
class RegisterCommand:
    email: str
    full_name: str
    whatsapp: str
    password: str
    referral_code: str = ""


@dataclass(frozen=True)
class RegisterResult:
    user: User
    token: str


def _default_user_id() -> str:
    return f"usr_{int(time.time() * 1000)}"


class Register:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionRepository,
        hasher: PasswordHasher,
        profiles: ProfileInitializer,
        starters: StarterAnswers,
        referrals: ReferralRepository,
        activity: ActivityLog,
        new_token: Callable[[], str],
        new_user_id: Callable[[], str] = _default_user_id,
        now: Callable[[], datetime] = datetime.now,
    ):
        self._users, self._sessions, self._hasher = users, sessions, hasher
        self._profiles, self._starters, self._referrals = profiles, starters, referrals
        self._activity, self._new_token = activity, new_token
        self._new_user_id, self._now = new_user_id, now

    def execute(self, cmd: RegisterCommand) -> RegisterResult:
        email = normalize_email(cmd.email)
        full_name = (cmd.full_name or "").strip()
        whatsapp = (cmd.whatsapp or "").strip()
        validate_registration(email, full_name, cmd.password)

        if self._users.get_by_email(email):
            raise EmailAlreadyRegisteredError(_DUPLICATE_MESSAGE)

        user_id = self._new_user_id()
        try:
            user = self._users.create(user_id, email, full_name, self._hasher.hash(cmd.password), whatsapp, "UNPAID")
        except Exception as err:  # race on the unique email index, or a real failure
            if "unique" in str(err).lower() or "duplicate" in str(err).lower():
                raise EmailAlreadyRegisteredError(_DUPLICATE_MESSAGE)
            log.exception("registration failed for %s", email)
            raise RegistrationFailedError("Gagal memproses pendaftaran akun. Silakan coba lagi.")

        self._profiles.initialize(user)
        for category, question, answer in STARTER_ANSWERS:
            self._starters.add(user_id, category, question, answer)

        user = replace(user, referral_code=self._referrals.ensure_code(user_id, full_name))
        incoming = (cmd.referral_code or "").strip().upper()
        if incoming:
            self._referrals.apply_signup(user_id, full_name, incoming)

        token = self._new_token()
        self._sessions.create(token, user_id, (self._now() + timedelta(days=SESSION_LIFETIME_DAYS)).isoformat())
        self._activity.record("auth", "REGISTER_SUCCESS", f"Pendaftaran user baru: {full_name} ({email})", user_id=user_id)
        return RegisterResult(user=user, token=token)
