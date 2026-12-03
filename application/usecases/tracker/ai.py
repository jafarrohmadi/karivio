"""
application/usecases/tracker/ai.py
AI helpers of the tracker: draft an answer to a screening question, and sync an HR email/WhatsApp
message into the CRM with an auto-generated reply.
"""
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.tracker import (
    AnswerDrafter,
    ApplicationRepository,
    CandidateProfiles,
    HrMessageAnalyzer,
    QABankRepository,
)
from domain.career_guard import validate_career_domain
from domain.entities.application import Application
from domain.exceptions import ValidationFailedError
from domain.tracker import (
    next_status,
    append_note,
    build_sync_note,
    downgrade_to_screening_if_questionnaire,
    find_matching_application,
)

MAX_QUESTION_LENGTH = 600
MAX_HR_TEXT_LENGTH = 4000
MAX_HR_SUBJECT_LENGTH = 200


class DraftAnswer:
    def __init__(self, profiles: CandidateProfiles, drafter: AnswerDrafter):
        self._profiles, self._drafter = profiles, drafter

    def execute(self, user: Mapping[str, Any], question: str, options: Optional[List[Any]], api_key: str) -> Dict[str, Any]:
        question = question.strip()[:MAX_QUESTION_LENGTH]
        if not question:
            raise ValidationFailedError("Pertanyaan tidak boleh kosong.")
        validate_career_domain(question, allow_short_screening=True)
        return self._drafter.draft(question, options or [], self._profiles.load(user), api_key, user["id"])


@dataclass(frozen=True)
class SyncHrMessageCommand:
    user: Mapping[str, Any]          # session user (id, ...)
    tier: str                        # normalised tier of that user
    can_use_gemini: bool
    vault_key: Optional[str]
    raw_text: str
    subject: str = ""
    company_hint: str = ""
    role_hint: str = ""
    birth_date: str = ""
    gemini_api_key: str = ""


@dataclass(frozen=True)
class SyncHrMessageResult:
    action: str                      # "updated" | "created"
    parsed: Dict[str, Any]
    job: Dict[str, Any]
    reply: Dict[str, Any]


class SyncHrMessage:
    def __init__(
        self,
        apps: ApplicationRepository,
        qa: QABankRepository,
        profiles: CandidateProfiles,
        analyzer: HrMessageAnalyzer,
        activity: ActivityLog,
        new_job_id: Callable[[], str] = lambda: f"hrsync_{uuid.uuid4().hex}",
    ):
        self._apps, self._qa, self._profiles = apps, qa, profiles
        self._analyzer, self._activity, self._new_job_id = analyzer, activity, new_job_id

    def execute(self, cmd: SyncHrMessageCommand) -> SyncHrMessageResult:
        uid = cmd.user["id"]
        raw_text = (cmd.raw_text or "").strip()[:MAX_HR_TEXT_LENGTH]
        subject = (cmd.subject or "").strip()[:MAX_HR_SUBJECT_LENGTH]
        company_hint, role_hint = (cmd.company_hint or "").strip(), (cmd.role_hint or "").strip()
        if not raw_text and not subject:
            raise ValidationFailedError("Tempel isi email atau pesan WhatsApp HRD terlebih dahulu.")
        validate_career_domain(f"{subject}\n{raw_text}", allow_short_screening=False)

        parsed = self._analyzer.parse(raw_text, subject, company_hint, role_hint)
        profile = self._profile_with_birth_date(cmd)
        reply = self._analyzer.reply(
            raw_text, profile, parsed, self._qa.list(uid),
            user_id=uid, tier=cmd.tier if cmd.can_use_gemini else "FREE", gemini_api_key=cmd.gemini_api_key,
        )
        downgrade_to_screening_if_questionnaire(parsed, reply["detected_questions"])

        listing = self._apps.list(uid, 500, None, None, None)
        applications = [Application.from_row(a) for a in listing.get("jobs", [])]
        matched = find_matching_application(applications, f"{subject} {raw_text} {company_hint}")
        note = build_sync_note(parsed)

        if matched:
            action, job_id = "updated", matched.job_id
            new_status = next_status(matched.status, parsed["status"])
            self._apps.update_status(uid, job_id, new_status, append_note(matched.notes, note), parsed["date"] or None)
            job = {"job_id": job_id, "title": matched.title, "company": matched.company, "status": new_status}
        else:
            action, job_id = "created", self._new_job_id()
            title = parsed["role"] or (subject[:60] if subject else "Posisi dari Email HRD")
            company = parsed["company"] or "Perusahaan (Sync HRD)"
            self._apps.record(
                uid, job_id=job_id, platform="Email/WA HRD", title=title, company=company, location="",
                url=parsed["meeting_link"] or "", status=parsed["status"], notes=note,
            )
            job = {"job_id": job_id, "title": title, "company": company, "status": parsed["status"]}

        self._activity.record(
            "user", "HR_EMAIL_SYNC",
            f"Sync HRD ({action}): {job['company']} -> {parsed['status']}" + (f" ({parsed['date']})" if parsed["date"] else ""),
            user_id=uid,
        )
        return SyncHrMessageResult(action=action, parsed=parsed, job=job, reply=reply)

    def _profile_with_birth_date(self, cmd: SyncHrMessageCommand) -> Dict[str, Any]:
        profile = self._profiles.load(cmd.user, cmd.vault_key)
        if cmd.birth_date:
            profile = dict(profile)
            personal = dict(profile.get("personal_info") or {})
            personal.setdefault("birth_date", str(cmd.birth_date).strip())
            profile["personal_info"] = personal
        return profile
