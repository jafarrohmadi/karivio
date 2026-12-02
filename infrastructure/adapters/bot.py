"""
infrastructure/adapters/bot.py
Adapters for the autopilot ports: the in-memory session, a thread runner, the JobStreet feed and SQL readers.
"""
import threading
from datetime import datetime
from typing import Any, Callable, Dict, List, Set, Tuple

from domain.exceptions import PermissionDeniedError
from services.job_discovery import fetch_live_jobstreet_jobs


class InMemoryBotSession:
    """One autopilot session per process, held in core.deps.bot_state and guarded by bot_lock."""

    def __init__(self, state: Dict[str, Any], lock: threading.RLock, add_log: Callable[..., None]):
        self._state, self._lock, self._add_log = state, lock, add_log

    def try_start(self, user_id: str, platform: str, keyword: str, location: str) -> bool:
        with self._lock:
            if self._state["is_running"]:
                return False
            self._state.update(
                is_running=True, user_id=user_id, platform=platform, keyword=keyword, location=location,
                started_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), logs=[],
            )
            return True

    def is_running(self) -> bool:
        with self._lock:
            return bool(self._state["is_running"])

    def finish(self) -> None:
        with self._lock:
            self._state["is_running"] = False
            self._state["process"] = None

    def stop(self, user_id: str, is_admin: bool) -> None:
        process = None
        with self._lock:
            owner = self._state.get("user_id")
            if self._state["is_running"] and owner and owner != user_id and not is_admin:
                raise PermissionDeniedError("Anda tidak memiliki izin untuk menghentikan sesi otomasi user lain.")
            self._state["is_running"] = False
            if self._state.get("process"):
                process, self._state["process"] = self._state["process"], None
        if process:
            try:
                process.terminate()
            except Exception:
                try:
                    process.kill()
                except Exception:
                    pass

    def clear_logs(self, user_id: str) -> None:
        with self._lock:
            if self._state.get("user_id") == user_id:
                self._state["logs"] = []

    def view(self, user_id: str) -> Dict[str, Any]:
        with self._lock:
            owner = user_id == self._state.get("user_id")
            return {
                "is_owner": owner,
                "is_running": self._state["is_running"],
                "platform": self._state["platform"],
                "keyword": self._state["keyword"],
                "location": self._state["location"],
                "applied_session": self._state["applied_session"],
                "started_at": self._state["started_at"],
                "logs": list(self._state["logs"][-30:]),
            }

    def log(self, message: str, event_type: str, user_id: str) -> None:
        self._add_log(message, source="bot", event_type=event_type, user_id=user_id)


class ThreadRunner:
    def spawn(self, fn: Callable[..., Any], *args: Any) -> None:
        threading.Thread(target=fn, args=args, daemon=True).start()


class JobStreetFeed:
    def fetch(self, keyword: str, location: str, blacklist: List[str], applied_pairs: Set[Tuple[str, str]],
              applied_ids: Set[str], limit: int, min_salary: int, strict_area: bool = True) -> List[Dict[str, Any]]:
        return fetch_live_jobstreet_jobs(keyword, location, blacklist, applied_pairs, applied_ids, limit=limit,
                                         min_salary=min_salary, strict_area=strict_area)


class SqlBotApplications:
    def __init__(self, applications):
        self._apps = applications

    def today_count(self, user_id: str) -> int:
        return self._apps.get_today_applied_count(user_id=user_id)

    def today_by_platform(self, user_id: str) -> Dict[str, int]:
        return self._apps.get_today_applied_by_platform(user_id)

    def recent(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        listing = self._apps.get_applications(limit=limit, user_id=user_id)
        return listing.get("jobs", []) if isinstance(listing, dict) else []


class SqlActivityReader:
    def __init__(self, activity):
        self._activity = activity

    def recent(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        return self._activity.get_recent_logs(limit=limit, user_id=user_id)

    def clear_bot_logs(self, user_id: str) -> None:
        self._activity.clear_bot_logs(user_id)


class SqlPortalTrials:
    def __init__(self, users):
        self._users = users

    def bind(self, user_id: str, platform: str, portal_hash: str) -> Dict[str, Any]:
        return self._users.bind_or_verify_portal_trial(user_id, platform, portal_hash)
