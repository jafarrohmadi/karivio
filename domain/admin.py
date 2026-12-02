"""
domain/admin.py
Admin console rules: who counts as paid, the revenue figures, and which tiers an admin may assign.
"""
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from domain.billing import SUBSCRIPTION_DAYS
from domain.exceptions import ValidationFailedError

ASSIGNABLE_TIERS = ("UNPAID", "STANDAR", "PRO", "VIP")
PAID_TIERS = ("STANDAR", "PRO", "VIP")


def _status(payment: Dict[str, Any]) -> str:
    return str(payment.get("status", "")).upper()


def _amount(payment: Dict[str, Any]) -> int:
    return int(payment.get("total_amount") or 0)


def build_overview(payments: List[Dict[str, Any]], users: List[Dict[str, Any]], today_prefix: str, normalize_tier) -> Dict[str, int]:
    """Revenue and user KPIs. `today_prefix` is YYYY-MM-DD; `normalize_tier` maps legacy tier names."""
    confirmed = [p for p in payments if _status(p) == "CONFIRMED"]
    pending = [p for p in payments if _status(p) == "PENDING"]
    today = [p for p in confirmed if str(p.get("confirmed_at") or p.get("created_at") or "").startswith(today_prefix)]
    return {
        "total_revenue": sum(_amount(p) for p in confirmed),
        "confirmed_count": len(confirmed),
        "today_revenue": sum(_amount(p) for p in today),
        "today_confirmed_count": len(today),
        "pending_count": len(pending),
        "pending_revenue": sum(_amount(p) for p in pending),
        "total_users": len(users),
        "paid_users": sum(1 for u in users if normalize_tier(u.get("tier")) in PAID_TIERS),
    }


def validate_assignable_tier(tier: str) -> str:
    if tier not in ASSIGNABLE_TIERS:
        raise ValidationFailedError("Tier tidak valid.")
    return tier


def subscription_expiry(tier: str, now: datetime) -> Optional[str]:
    """ISO expiry for a tier granted by an admin; free (UNPAID) accounts do not expire."""
    return None if tier == "UNPAID" else (now + timedelta(days=SUBSCRIPTION_DAYS)).isoformat()
