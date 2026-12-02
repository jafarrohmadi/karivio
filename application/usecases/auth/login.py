"""
application/usecases/auth/login.py
Email + password login with brute-force throttling per (ip, email) and per ip.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable

from application.interfaces.auth import LoginThrottle, PasswordHasher, SessionRepository, UserRepository
from application.interfaces.common import ActivityLog
from domain.auth import SESSION_LIFETIME_DAYS, normalize_email
from domain.entities.user import User
from domain.exceptions import InvalidCredentialsError, MissingCredentialsError


@dataclass(frozen=True)
class LoginCommand:
    email: str
    password: str
    client_ip: str


@dataclass(frozen=True)
class LoginResult:
    user: User
    token: str


class Login:
    def __init__(
        self,
        users: UserRepository,
        sessions: SessionRepository,
        hasher: PasswordHasher,
        throttle: LoginThrottle,
        activity: ActivityLog,
        new_token: Callable[[], str],
        now: Callable[[], datetime] = datetime.now,
    ):
        self._users, self._sessions, self._hasher = users, sessions, hasher
        self._throttle, self._activity = throttle, activity
        self._new_token, self._now = new_token, now

    def execute(self, cmd: LoginCommand) -> LoginResult:
        email = normalize_email(cmd.email)
        if not email or not cmd.password:
            raise MissingCredentialsError("Email dan kata sandi wajib diisi.")

        keys = (f"{cmd.client_ip}:{email}", cmd.client_ip)
        for key in keys:
            self._throttle.check(key)

        user = self._users.get_by_email(email)
        # Same message for unknown email and wrong password: no account enumeration.
        if not user or not self._hasher.verify(cmd.password, user.password_hash or ""):
            for key in keys:
                self._throttle.record_failure(key)
            raise InvalidCredentialsError("Email atau kata sandi tidak sesuai.")

        for key in keys:
            self._throttle.reset(key)
        self._users.touch_last_login(user.id)
        token = self._new_token()
        self._sessions.create(token, user.id, (self._now() + timedelta(days=SESSION_LIFETIME_DAYS)).isoformat())
        self._activity.record("auth", "LOGIN_SUCCESS", f"User {user.full_name} ({email}) berhasil masuk.", user_id=user.id)
        return LoginResult(user=user, token=token)
