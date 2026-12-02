"""
application/interfaces/common.py
Ports shared by several features.
"""
from typing import Protocol


class ActivityLog(Protocol):
    def record(self, source: str, event_type: str, message: str, user_id: str = ...) -> None: ...
