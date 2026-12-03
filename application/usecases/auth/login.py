"""
application/usecases/auth/login.py
Email + password login with brute-force throttling per (ip, email) and per ip.
"""
from dataclasses import dataclass

from application.interfaces.auth import LoginThrottle, PasswordHasher, UserRepository
from application.interfaces.common import ActivityLog
from application.usecases.auth.session_issuer import SessionIssuer
from domain.auth import normalize_email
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
    def __init__(self, users: UserRepository, hasher: PasswordHasher, throttle: LoginThrottle,
                 sessions: SessionIssuer, activity: ActivityLog):
        self._users, self._hasher, self._throttle = users, hasher, throttle
        self._sessions, self._activity = sessions, activity

    _dummy: str = ""

    def _dummy_hash(self) -> str:
        if not Login._dummy:
            Login._dummy = self._hasher.hash("karivio-timing-equaliser")
        return Login._dummy

    def execute(self, cmd: LoginCommand) -> LoginResult:
        email = normalize_email(cmd.email)
        if not email or not cmd.password:
            raise MissingCredentialsError("Email dan kata sandi wajib diisi.")

        keys = (f"{cmd.client_ip}:{email}", cmd.client_ip)
        for key in keys:
            self._throttle.check(key)

        user = self._users.get_by_email(email)
        # Same message and the same hashing cost for unknown email and wrong password: no account
        # enumeration by message or by response time.
        if user is None:
            self._hasher.verify(cmd.password, self._dummy_hash())
        if not user or not self._hasher.verify(cmd.password, user.password_hash or ""):
            for key in keys:
                self._throttle.record_failure(key)
            raise InvalidCredentialsError("Email atau kata sandi tidak sesuai.")

        for key in keys:
            self._throttle.reset(key)
        self._users.touch_last_login(user.id)
        token = self._sessions.issue(user.id)
        self._activity.record("auth", "LOGIN_SUCCESS", f"User {user.full_name} ({email}) berhasil masuk.", user_id=user.id)
        return LoginResult(user=user, token=token)
