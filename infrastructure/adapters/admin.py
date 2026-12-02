"""
infrastructure/adapters/admin.py
Adapters for the admin ports over the SQL repositories.
"""
from typing import Any, Dict, List, Optional


class SqlAdminPayments:
    def __init__(self, payments):
        self._payments = payments

    def list(self, limit: int) -> List[Dict[str, Any]]:
        return self._payments.list_payments_for_admin(limit=limit)

    def confirm(self, invoice_no: str, notes: str) -> bool:
        return self._payments.confirm_payment(invoice_no, notes=notes)

    def reject(self, invoice_no: str, notes: str, rejected_at: str) -> bool:
        return self._payments.reject_payment(invoice_no, notes, rejected_at)

    def get(self, invoice_no: str) -> Optional[Dict[str, Any]]:
        return self._payments.get_payment(invoice_no)


class SqlAdminUsers:
    def __init__(self, users):
        self._users = users

    def list(self, limit: int) -> List[Dict[str, Any]]:
        return self._users.list_users_for_admin(limit=limit)

    def set_tier(self, user_id: str, tier: str, expires_at: Optional[str]) -> bool:
        return self._users.set_user_tier(user_id, tier, expires_at)
