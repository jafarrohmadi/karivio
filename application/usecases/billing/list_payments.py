"""
application/usecases/billing/list_payments.py
A user's recent invoices.
"""
from typing import List

from application.interfaces.billing import PaymentRepository
from domain.entities.payment import Payment


class ListPayments:
    def __init__(self, payments: PaymentRepository):
        self._payments = payments

    def execute(self, user_id: str, limit: int = 30) -> List[Payment]:
        return self._payments.list_for_user(user_id, limit)
