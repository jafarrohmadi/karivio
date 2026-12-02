"""
domain/entities/payment.py
Payment (invoice) entity. Field order and names mirror the `payments` table so that
`to_dict()` is identical to the row dict the API returned before the entity existed.
"""
from dataclasses import asdict, dataclass, fields
from datetime import datetime
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Payment:
    invoice_no: str
    user_id: str
    user_name: str
    user_email: str
    plan_name: str
    amount: int
    unique_code: int
    total_amount: int
    status: str = "PENDING"
    payment_method: str = "QRIS_MANUAL"
    wa_link: str = ""
    notes: str = ""
    created_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row: Dict[str, Any]) -> "Payment":
        names = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in dict(row).items() if k in names})

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @property
    def is_pending(self) -> bool:
        return str(self.status or "").upper() == "PENDING"
