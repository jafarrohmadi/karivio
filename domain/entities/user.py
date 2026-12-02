"""
domain/entities/user.py
User entity mirroring the `users` table. `to_public_dict()` is what may be sent to a client:
it never includes the password hash.
"""
from dataclasses import asdict, dataclass, fields
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class User:
    id: str
    email: str
    full_name: str
    password_hash: str = ""
    whatsapp: str = ""
    tier: str = "UNPAID"
    status: str = "ACTIVE"
    created_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    subscription_expires_at: Optional[datetime] = None
    referral_code: Optional[str] = None
    referred_by: Optional[str] = None
    referral_bonus_quota: Optional[int] = 0

    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> "User":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in dict(row).items() if k in names})

    def to_dict(self) -> Dict[str, Any]:
        """Full record including the password hash. For server-side use only."""
        return asdict(self)

    def to_public_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data.pop("password_hash", None)
        return data
