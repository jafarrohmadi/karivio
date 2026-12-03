"""
domain/tracker.py
Tracker rules: defaults for manually added applications, matching an HR message to an existing
application, and the notes written back after an HR sync. Pure functions, no I/O.
"""
import re
from typing import Any, Dict, Iterable, Optional

from domain.entities.application import Application

DEFAULT_TITLE = "Lowongan Pekerjaan"
DEFAULT_COMPANY = "Perusahaan"
SCREENING_LABEL = "Seleksi Administrasi / Screening"
MIN_COMPANY_KEYWORD_LENGTH = 3
_COMPANY_PREFIX = re.compile(r"^(pt|cv|tbk|inc|ltd)\.?\s+")


# Names that are defaults, not companies. "perusahaan" appears in almost every Indonesian HR message.
_PLACEHOLDER_COMPANIES = {"perusahaan", "perusahaan (sync hrd)", "anonim", "-", "n/a", "confidential", "rahasia"}

# Kanban stage order. An HR sync only moves a card forward; REJECTED is handled separately.
_STATUS_RANK = {"DRAFT": 0, "APPLIED": 1, "REVIEWED": 2, "SCREENING": 2, "INTERVIEW": 3, "OFFERING": 4, "OFFER": 4}


def next_status(current: str, incoming: str) -> str:
    """Stage after an HR message: never backwards, a rejection always applies, and a rejected card
    only reopens for an interview or offer."""
    cur, new = (current or "APPLIED").upper(), (incoming or "").upper()
    if not new:
        return cur
    if new == "REJECTED":
        return new
    if cur == "REJECTED":
        return new if _STATUS_RANK.get(new, 0) >= _STATUS_RANK["INTERVIEW"] else cur
    return new if _STATUS_RANK.get(new, 0) > _STATUS_RANK.get(cur, 0) else cur


def _contains_name(name: str, haystack: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(name) + r"(?![a-z0-9])", haystack) is not None


def find_matching_application(applications: Iterable[Application], haystack: str) -> Optional[Application]:
    """The application whose company name appears in `haystack` as whole words; the longest name wins."""
    haystack = haystack.lower()
    best, best_len = None, 0
    for app in applications:
        company = str(app.company or "").strip()
        if not company or company.lower() in _PLACEHOLDER_COMPANIES:
            continue
        core = _COMPANY_PREFIX.sub("", company.lower()).strip()
        if core in _PLACEHOLDER_COMPANIES:
            continue
        if len(core) >= MIN_COMPANY_KEYWORD_LENGTH and (_contains_name(company.lower(), haystack) or _contains_name(core, haystack)):
            if len(core) > best_len:
                best, best_len = app, len(core)
    return best


def downgrade_to_screening_if_questionnaire(parsed: Dict[str, Any], detected_questions: int) -> None:
    """A message that only asks screening questions is not yet an interview invitation (mutates `parsed`)."""
    if detected_questions >= 2 and parsed["status"] in ("INTERVIEW", "APPLIED") and not parsed["date"] and not parsed["meeting_link"]:
        parsed["status"] = "SCREENING"
        parsed["status_label"] = SCREENING_LABEL


def build_sync_note(parsed: Dict[str, Any]) -> str:
    parts = [f"[Sync HRD • {parsed['status_label']}]"]
    if parsed["date"]:
        parts.append(f"Jadwal: {parsed['date']}" + (f" {parsed['time']} {parsed.get('tz') or 'WIB'}" if parsed["time"] else ""))
    if parsed["meeting_link"]:
        parts.append(f"Link: {parsed['meeting_link']}")
    return " | ".join(parts)


def append_note(old_notes: str, note: str) -> str:
    old = str(old_notes or "").strip()
    return f"{old}\n{note}".strip() if old else note
