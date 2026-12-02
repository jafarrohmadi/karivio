"""
application/usecases/auth/account.py
Logout, account deletion (UU PDP No. 27/2022) and referral summary.
"""
from typing import Any, Dict, Iterable

from application.interfaces.auth import PasswordHasher, ReferralRepository, SessionRepository, UserRepository
from application.interfaces.common import ActivityLog
from domain.auth import anonymous_reference
from domain.entities.user import User
from domain.exceptions import WrongPasswordError


class RevokeSessions:
    def __init__(self, sessions: SessionRepository):
        self._sessions = sessions

    def execute(self, tokens: Iterable[str]) -> None:
        for token in {t for t in tokens if t}:
            self._sessions.delete(token)


class DeleteAccount:
    def __init__(self, users: UserRepository, hasher: PasswordHasher, activity: ActivityLog):
        self._users, self._hasher, self._activity = users, hasher, activity

    def execute(self, user: User, password: str) -> None:
        if not self._hasher.verify(password, user.password_hash or ""):
            raise WrongPasswordError("Konfirmasi kata sandi salah. Penghapusan akun dibatalkan demi keamanan.")
        self._users.delete_account(user.id)
        # Audit trail without personal data: no name, email or id, only a one-way reference. It is recorded
        # without a user id on purpose, since the account and its own log rows no longer exist.
        self._activity.record(
            "auth", "ACCOUNT_DELETED",
            f"Akun {anonymous_reference(user.id)} dan seluruh data pribadinya telah dihapus permanen (UU PDP).",
        )


class GetReferralSummary:
    def __init__(self, referrals: ReferralRepository):
        self._referrals = referrals

    def execute(self, user_id: str, full_name: str) -> Dict[str, Any]:
        return self._referrals.summary(user_id, full_name)
