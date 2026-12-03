"""
application/usecases/auth/register.py
Create an account (tier UNPAID until a payment is confirmed), onboard it and open a session.
"""
import logging
import time
import uuid
from dataclasses import dataclass
from typing import Callable

from application.interfaces.auth import PasswordHasher, UserRepository
from application.interfaces.common import ActivityLog
from application.usecases.auth.onboarding import OnboardNewAccount
from application.usecases.auth.session_issuer import SessionIssuer
from domain.auth import normalize_email, validate_registration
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
    """Random and unguessable. A timestamp collides when two people register in the same millisecond and
    lets anyone predict the ids of accounts created around a known time."""
    return f"usr_{uuid.uuid4().hex}"


class Register:
    def __init__(self, users: UserRepository, hasher: PasswordHasher, onboarding: OnboardNewAccount,
                 sessions: SessionIssuer, activity: ActivityLog,
                 new_user_id: Callable[[], str] = _default_user_id):
        self._users, self._hasher, self._onboarding = users, hasher, onboarding
        self._sessions, self._activity, self._new_user_id = sessions, activity, new_user_id

    def execute(self, cmd: RegisterCommand) -> RegisterResult:
        email = normalize_email(cmd.email)
        full_name = (cmd.full_name or "").strip()
        whatsapp = (cmd.whatsapp or "").strip()
        validate_registration(email, full_name, cmd.password)

        if self._users.get_by_email(email):
            raise EmailAlreadyRegisteredError(_DUPLICATE_MESSAGE)

        try:
            user = self._users.create(self._new_user_id(), email, full_name, self._hasher.hash(cmd.password), whatsapp, "UNPAID")
        except Exception as err:  # race on the unique email index, or a real failure
            if "unique" in str(err).lower() or "duplicate" in str(err).lower():
                raise EmailAlreadyRegisteredError(_DUPLICATE_MESSAGE)
            log.exception("registration failed for %s", email)
            raise RegistrationFailedError("Gagal memproses pendaftaran akun. Silakan coba lagi.")

        user = self._onboarding.execute(user, cmd.referral_code)
        token = self._sessions.issue(user.id)
        self._activity.record("auth", "REGISTER_SUCCESS", f"Pendaftaran user baru: {full_name} ({email})", user_id=user.id)
        return RegisterResult(user=user, token=token)
