"""
application/interfaces/bot.py
Ports for the Web Autopilot use cases.
"""
from typing import Any, Callable, Dict, List, Protocol, Set, Tuple


class BotSession(Protocol):
    """The single in-memory autopilot session shared by the process."""

    def try_start(self, user_id: str, platform: str, keyword: str, location: str) -> bool: ...

    def is_running(self) -> bool: ...

    def finish(self) -> None: ...

    def stop(self, user_id: str, is_admin: bool) -> None: ...   # raises PermissionDeniedError

    def clear_logs(self, user_id: str) -> None: ...

    def view(self, user_id: str) -> Dict[str, Any]: ...

    def log(self, message: str, event_type: str, user_id: str) -> None: ...


class BackgroundRunner(Protocol):
    def spawn(self, fn: Callable[..., Any], *args: Any) -> None: ...


class JobFeed(Protocol):
    def fetch(self, keyword: str, location: str, blacklist: List[str], applied_pairs: Set[Tuple[str, str]],
              applied_ids: Set[str], limit: int, min_salary: int, strict_area: bool = True) -> List[Dict[str, Any]]: ...


class BotApplications(Protocol):
    def today_count(self, user_id: str) -> int: ...

    def today_by_platform(self, user_id: str) -> Dict[str, int]: ...

    def recent(self, user_id: str, limit: int) -> List[Dict[str, Any]]: ...


class ActivityReader(Protocol):
    def recent(self, user_id: str, limit: int) -> List[Dict[str, Any]]: ...

    def clear_bot_logs(self, user_id: str) -> None: ...


class PortalTrials(Protocol):
    def bind(self, user_id: str, platform: str, portal_hash: str) -> Dict[str, Any]: ...
