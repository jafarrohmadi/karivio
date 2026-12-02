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


def find_matching_application(applications: Iterable[Application], haystack: str) -> Optional[Application]:
    """The application whose company name appears in `haystack`; the longest name wins."""
    haystack = haystack.lower()
    best, best_len = None, 0
    for app in applications:
        company = str(app.company or "").strip()
        if not company:
            continue
        core = _COMPANY_PREFIX.sub("", company.lower()).strip()
        if len(core) >= MIN_COMPANY_KEYWORD_LENGTH and (company.lower() in haystack or core in haystack):
            if len(core) > best_len:
                best, best_len = app, len(core)
    return best


def downgrade_to_screening_if_questionnaire(parsed: Dict[str, Any], detected_questions: int) -> None:
    """A message that only asks screening questions is not yet an interview invitation (mutates `parsed`)."""
    if detected_questions >= 2 and parsed["status"] == "INTERVIEW" and not parsed["date"] and not parsed["meeting_link"]:
        parsed["status"] = "SCREENING"
        parsed["status_label"] = SCREENING_LABEL


def build_sync_note(parsed: Dict[str, Any]) -> str:
    parts = [f"[Sync HRD • {parsed['status_label']}]"]
    if parsed["date"]:
        parts.append(f"Jadwal: {parsed['date']}" + (f" {parsed['time']} WIB" if parsed["time"] else ""))
    if parsed["meeting_link"]:
        parts.append(f"Link: {parsed['meeting_link']}")
    return " | ".join(parts)


def append_note(old_notes: str, note: str) -> str:
    old = str(old_notes or "").strip()
    return f"{old}\n{note}".strip() if old else note
