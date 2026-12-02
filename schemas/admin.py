"""
schemas/admin.py
Request bodies for admin console actions.
"""
from typing import Optional

from schemas.base import RequestModel


class PaymentNotesRequest(RequestModel):
    notes: Optional[str] = None


class UserTierRequest(RequestModel):
    tier: Optional[str] = None
