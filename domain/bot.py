"""
domain/bot.py
Web Autopilot rules: platform names, the Karivio Shield daily-limit status, quota capping and which
log lines are worth showing. Pure functions.
"""
import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Tuple

SUPPORTED_PLATFORMS = ("jobstreet", "linkedin", "glints", "all")
PLATFORM_LABELS = {"jobstreet": "JobStreet", "linkedin": "LinkedIn", "glints": "Glints", "all": "Semua Portal"}
MIN_DAILY_QUOTA_SETTING = 5
SALARY_FILTER_FLOOR = 1_000_000
_NOISE_MARKERS = ("Traceback", "File \"/", "playwright._impl", "ERR_NAME_NOT_RESOLVED", "kode keluar: 1", "raise rewrite_error")


def parse_salary_int(raw: Any) -> int:
    """Monthly salary in rupiah. A range ("8.000.000 - 10.000.000") gives its lower end, and "juta"/"jt"
    multiplies: joining every digit used to turn a range into 800000010000000."""
    if isinstance(raw, (int, float)):
        return max(0, int(raw))
    text = str(raw or "").lower()
    m = re.search(r"(\d[\d.,]*)\s*(juta|jt)?", text)
    if not m:
        return 0
    num, unit = m.group(1).rstrip(".,"), m.group(2)
    if unit:
        try:
            return int(round(float(num.replace(",", ".")) * 1_000_000))
        except ValueError:
            return 0
    # A last group of one or two digits is cents ("8.000.000,00" or "8,000,000.00"), not thousands.
    # Found by a property-based test: the cents used to be joined on, giving 100x the salary.
    num = re.sub(r"[.,]\d{1,2}$", "", num)
    digits = re.sub(r"[^0-9]", "", num)
    return int(digits) if digits else 0


def normalize_platform(platform: str) -> Tuple[str, str]:
    """(platform key, display label); unknown platforms fall back to JobStreet."""
    key = (platform or "jobstreet").strip().lower()
    if key not in SUPPORTED_PLATFORMS:
        key = "jobstreet"
    return key, PLATFORM_LABELS.get(key, key.capitalize())


def is_blacklisted(role: str, blacklist: Iterable[str]) -> bool:
    low = role.lower()
    return any(term in low for term in blacklist)


def clean_blacklist(raw: Iterable[str]) -> List[str]:
    return [b.strip().lower() for b in (raw or []) if b.strip()]


def remaining_quota(daily_quota: int, today_applied: int) -> int:
    return max(1, int(daily_quota) - today_applied)


def cap_daily_quota(requested: int, plan_quota: int) -> int:
    # Never above the plan: a 3/day trial used to be raised to the 5/day minimum.
    return min(plan_quota, max(min(MIN_DAILY_QUOTA_SETTING, plan_quota), requested))


def usage_by_portal(by_platform: Dict[str, int]) -> Dict[str, int]:
    usage = {"jobstreet": 0, "linkedin": 0, "glints": 0}
    for name, count in by_platform.items():
        for portal in usage:
            if portal in name:
                usage[portal] += count
                break
    return usage


@dataclass(frozen=True)
class SafetyStatus:
    status: str
    badge_text: str
    badge_class: str
    percentage: int


def safety_status(daily_quota: int, today_applied: int) -> SafetyStatus:
    if daily_quota <= 0:
        return SafetyStatus("LOCKED", "PAKET BELUM AKTIF (🔒)", "bg-slate-100 text-slate-700 border-slate-200", 0)
    pct = min(100, round((today_applied / max(1, daily_quota)) * 100))
    if today_applied >= daily_quota:
        return SafetyStatus("LIMIT_REACHED", "LIMIT TERCAPAI (🔴)", "bg-red-100 text-red-700 border-red-200", pct)
    if today_applied >= int(daily_quota * 0.8):
        return SafetyStatus("WARNING", "MENDEKATI LIMIT (🟡)", "bg-amber-100 text-amber-700 border-amber-200", pct)
    return SafetyStatus("SAFE", "AMAN (🟢)", "bg-emerald-100 text-emerald-700 border-emerald-200", pct)


def status_log_lines(rows: Iterable[Dict[str, Any]]) -> List[str]:
    """Oldest-first `[HH:MM:SS] message` lines from activity rows (newest first), without stack-trace noise."""
    lines = []
    for row in reversed(list(rows)):
        message = row.get("message") or ""
        if any(marker in message for marker in _NOISE_MARKERS):
            continue
        created = row["created_at"]
        stamp = created.strftime("%H:%M:%S") if hasattr(created, "strftime") else str(created)[11:19]
        lines.append(f"[{stamp}] {row['message']}")
    return lines
