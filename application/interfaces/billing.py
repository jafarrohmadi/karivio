"""
application/interfaces/billing.py
Ports the billing use cases depend on. Infrastructure supplies the implementations.
"""
from typing import Any, Dict, List, Protocol

from domain.entities.payment import Payment


class PaymentRepository(Protocol):
    def create(self, payment: Payment) -> Payment: ...

    def list_for_user(self, user_id: str, limit: int) -> List[Payment]: ...


class ActivityLog(Protocol):
    def record(self, source: str, event_type: str, message: str, user_id: str = ...) -> None: ...


class TrialRepository(Protocol):
    def activate(self, user_id: str, days: int, whatsapp: str) -> Dict[str, Any]: ...
