"""
infrastructure/adapters/billing.py
Adapters that satisfy the billing ports using the existing SQL repositories.
"""
from typing import Any, Dict, List, Optional

from domain.entities.payment import Payment


class SqlPaymentRepository:
    def __init__(self, payments):
        self._payments = payments

    def create(self, payment: Payment) -> Payment:
        row = self._payments.create_payment(
            invoice_no=payment.invoice_no,
            user_id=payment.user_id,
            user_name=payment.user_name,
            user_email=payment.user_email,
            plan_name=payment.plan_name,
            amount=payment.amount,
            unique_code=payment.unique_code,
            total_amount=payment.total_amount,
            wa_link=payment.wa_link,
            notes=payment.notes,
        )
        return Payment.from_row(row)

    def list_for_user(self, user_id: str, limit: int) -> List[Payment]:
        return [Payment.from_row(r) for r in self._payments.get_payments(user_id=user_id, limit=limit)]


class SqlActivityLog:
    def __init__(self, activity):
        self._activity = activity

    def record(self, source: str, event_type: str, message: str, user_id: Optional[str] = None) -> None:
        self._activity.log_activity(source=source, event_type=event_type, message=message, user_id=user_id)


class SqlTrialRepository:
    def __init__(self, users):
        self._users = users

    def activate(self, user_id: str, days: int, whatsapp: str) -> Dict[str, Any]:
        return self._users.activate_user_trial(user_id, days=days, whatsapp=whatsapp)
