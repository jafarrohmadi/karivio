"""
application/usecases/admin/console.py
Operator actions: dashboard overview, confirm/reject a bank-transfer payment, set a user's tier.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from application.interfaces.admin import AdminPayments, AdminUsers
from application.interfaces.common import ActivityLog
from domain.admin import build_overview, subscription_expiry, validate_assignable_tier
from domain.exceptions import NotFoundError, ValidationFailedError

DEFAULT_CONFIRM_NOTE = "Dikonfirmasi manual oleh Admin via WhatsApp"
DEFAULT_REJECT_NOTE = "Ditolak oleh Admin"
INVOICE_NOT_FOUND = "Nomor invoice tidak ditemukan."


@dataclass(frozen=True)
class AdminOverview:
    kpis: Dict[str, int]
    payments: List[Dict[str, Any]]
    users: List[Dict[str, Any]]


class GetAdminOverview:
    def __init__(self, payments: AdminPayments, users: AdminUsers, normalize_tier: Callable[[Any], str],
                 now: Callable[[], datetime] = datetime.now):
        self._payments, self._users, self._normalize_tier, self._now = payments, users, normalize_tier, now

    def execute(self) -> AdminOverview:
        payments, users = self._payments.list(100), self._users.list(200)
        kpis = build_overview(payments, users, self._now().strftime("%Y-%m-%d"), self._normalize_tier)
        return AdminOverview(kpis=kpis, payments=payments, users=users)


class ConfirmPayment:
    def __init__(self, payments: AdminPayments, activity: ActivityLog):
        self._payments, self._activity = payments, activity

    def execute(self, invoice_no: str, notes: Optional[str]) -> Dict[str, Any]:
        if not self._payments.confirm(invoice_no, notes if notes is not None else DEFAULT_CONFIRM_NOTE):
            raise NotFoundError(INVOICE_NOT_FOUND)
        order = self._payments.get(invoice_no)
        self._activity.record("admin", "PAYMENT_CONFIRMED", f"Invoice {invoice_no} ({order.get('plan_name')}) berhasil dikonfirmasi.")
        return order


class RejectPayment:
    def __init__(self, payments: AdminPayments, activity: ActivityLog, now: Callable[[], datetime] = datetime.now):
        self._payments, self._activity, self._now = payments, activity, now

    def execute(self, invoice_no: str, notes: Optional[str]) -> None:
        notes = notes if notes is not None else DEFAULT_REJECT_NOTE
        if not self._payments.reject(invoice_no, notes, self._now().isoformat()):
            raise NotFoundError(INVOICE_NOT_FOUND)
        self._activity.record("admin", "PAYMENT_REJECTED", f"Invoice {invoice_no} ditolak oleh Admin.")


@dataclass(frozen=True)
class TierChange:
    tier: str
    expires_at: Optional[str]


class SetUserTier:
    def __init__(self, users: AdminUsers, activity: ActivityLog, normalize_tier: Callable[[Any], str],
                 now: Callable[[], datetime] = datetime.now):
        self._users, self._activity, self._normalize_tier, self._now = users, activity, normalize_tier, now

    def execute(self, user_id: str, requested_tier: Optional[str]) -> TierChange:
        raw = (requested_tier or "").strip().upper()
        if not raw:
            # normalize_tier() maps empty and unknown values to UNPAID, which would silently wipe a plan.
            raise ValidationFailedError("Tier wajib diisi.")
        tier = validate_assignable_tier(self._normalize_tier(raw))
        if tier == "UNPAID" and raw not in ("UNPAID", "FREE"):
            raise ValidationFailedError("Tier tidak valid.")
        expires_at = subscription_expiry(tier, self._now())
        if not self._users.set_tier(user_id, tier, expires_at):
            raise NotFoundError("Pengguna tidak ditemukan.")
        self._activity.record("admin", "TIER_UPDATED", f"Admin mengubah tier user {user_id} menjadi {tier}.")
        return TierChange(tier=tier, expires_at=expires_at)
