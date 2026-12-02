"""
application/interfaces/admin.py
Ports for the admin console use cases.
"""
from typing import Any, Dict, List, Optional, Protocol


class AdminPayments(Protocol):
    def list(self, limit: int) -> List[Dict[str, Any]]: ...

    def confirm(self, invoice_no: str, notes: str) -> bool: ...

    def reject(self, invoice_no: str, notes: str, rejected_at: str) -> bool: ...

    def get(self, invoice_no: str) -> Optional[Dict[str, Any]]: ...


class AdminUsers(Protocol):
    def list(self, limit: int) -> List[Dict[str, Any]]: ...

    def set_tier(self, user_id: str, tier: str, expires_at: Optional[str]) -> bool: ...
