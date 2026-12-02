"""
application/interfaces/auth.py
Ports the authentication use cases depend on.
"""
from typing import Any, Dict, Optional, Protocol

from domain.entities.user import User


class UserRepository(Protocol):
    def get_by_email(self, email: str) -> Optional[User]: ...

    def create(self, user_id: str, email: str, full_name: str, password_hash: str, whatsapp: str, tier: str) -> User: ...

    def touch_last_login(self, user_id: str) -> None: ...

    def delete_account(self, user_id: str) -> None: ...


class SessionRepository(Protocol):
    def create(self, token: str, user_id: str, expires_at: str) -> None: ...

    def delete(self, token: str) -> None: ...

    def create_password_reset(self, token: str, user_id: str, expires_at: str) -> None: ...

    def consume_password_reset(self, token: str, new_password_hash: str) -> Optional[str]: ...


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...

    def verify(self, password: str, hashed: str) -> bool: ...


class LoginThrottle(Protocol):
    def check(self, key: str) -> None: ...  # raises RateLimitedError

    def record_failure(self, key: str) -> None: ...

    def reset(self, key: str) -> None: ...


class ProfileInitializer(Protocol):
    def initialize(self, user: User) -> None: ...


class StarterAnswers(Protocol):
    def add(self, user_id: str, category: str, question: str, answer: str) -> None: ...


class ReferralRepository(Protocol):
    def ensure_code(self, user_id: str, full_name: str) -> str: ...

    def apply_signup(self, user_id: str, full_name: str, code: str) -> bool: ...

    def summary(self, user_id: str, full_name: str) -> Dict[str, Any]: ...


class ResetLinkSender(Protocol):
    def send(self, to_email: str, reset_url: str) -> bool: ...
