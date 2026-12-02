"""
application/usecases/health.py
Readiness: can the service reach its database?
"""
from typing import Protocol


class DatabaseProbe(Protocol):
    def ping(self) -> bool: ...


class CheckReadiness:
    def __init__(self, probe: DatabaseProbe):
        self._probe = probe

    def execute(self) -> bool:
        """True when the database answers; any failure (including an exception) means not ready."""
        try:
            return bool(self._probe.ping())
        except Exception:
            return False
