"""
application/usecases/forms/apply_assist.py
Application helpers: fill a form from a job link, draft an application email, log an emailed application.
"""
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable, Dict, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.forms import AiKeys, CoverLetterWriter, DocumentProfiles, EmailDrafter, LinkAutofillEngine, RateLimiter
from application.interfaces.tracker import ApplicationRepository
from domain.entitlements import ensure_feature, get_tier_policy
from domain.exceptions import ValidationFailedError, VaultLockedError
from domain.forms import ensure_vault_unlocked
from domain.url_safety import validate_public_http_url


@dataclass(frozen=True)
class AutofillCommand:
    user: Mapping[str, Any]
    vault_key: Optional[str]
    url: str
    title: str = ""
    company: str = ""
    location: str = ""
    record_to_crm: bool = True
    status: str = "APPLIED"


@dataclass(frozen=True)
class AutofillOutcome:
    job_id: str
    result: Dict[str, Any]


class AutofillFromLink:
    def __init__(self, profiles: DocumentProfiles, engine: LinkAutofillEngine, keys: AiKeys, apps: ApplicationRepository,
                 activity: ActivityLog, clock: Callable[[], float] = time.time,
                 new_id: Callable[[], str] = lambda: uuid.uuid4().hex):
        self._profiles, self._engine, self._keys, self._apps, self._activity, self._clock = profiles, engine, keys, apps, activity, clock
        self._new_id = new_id

    def execute(self, cmd: AutofillCommand) -> AutofillOutcome:
        user = cmd.user
        uid = user["id"]
        ensure_feature(get_tier_policy(user), "can_link_autofill", "Isi Lamaran via Link ATS")
        url = (cmd.url or "").strip()
        if not url:
            raise ValidationFailedError("Tautan (URL) lowongan wajib diisi.")
        url = validate_public_http_url(url)
        profile = self._profiles.vaulted(user, cmd.vault_key)
        ensure_vault_unlocked(profile, "mengisi formulir Link ATS")
        try:
            result = self._engine.autofill(url, profile, cmd.title.strip(), cmd.company.strip(), cmd.location.strip(),
                                           self._keys.gemini_key(), uid)
        except ValueError as exc:
            raise ValidationFailedError(str(exc))
        meta = result["meta"]
        job_id = f"link-{self._new_id()}"
        if cmd.record_to_crm:
            status = (cmd.status or "APPLIED").strip().upper()
            self._apps.record(
                uid, job_id=job_id, platform=meta["platform"], title=meta["title"], company=meta["company"],
                location=meta["location"], url=meta["url"], status=status,
                notes=f"Diisi otomatis via Isi Lamaran via Link ({meta['ats_name']}) • {result['filled_count']} field terisi",
                salary_range=meta.get("salary_range", "Rp 9.500.000 - Rp 12.500.000"),
            )
            self._activity.record(
                "link_autofill", "LINK_AUTOFILL",
                f"Formulir tautan {meta['ats_name']} ({meta['title']} - {meta['company']}) berhasil diisi ({result['filled_count']} field) & dicatat ke Tracker ({status}).",
                user_id=uid,
            )
        return AutofillOutcome(job_id, result)


class DraftApplicationEmail:
    def __init__(self, profiles: DocumentProfiles, drafter: EmailDrafter, keys: AiKeys):
        self._profiles, self._drafter, self._keys = profiles, drafter, keys

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str], job_text: str, to_email: str, title: str,
                company: str, language: str) -> Dict[str, Any]:
        policy = ensure_feature(get_tier_policy(user), "can_link_autofill", "AI Email Apply (Gmail)")
        profile = self._profiles.vaulted(user, vault_key)
        if profile.get("vault_security", {}).get("locked"):
            raise VaultLockedError(
                "VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci. Masukkan PIN Pengaman terlebih dahulu sebelum menyusun draft email lamaran."
            )
        try:
            return self._drafter.draft(job_text or "", profile, to_email or "", title or "", company or "", language or "auto",
                                       self._keys.gemini_key(), user["id"], bool(policy.get("can_gemini_ai", False)))
        except ValueError as exc:
            raise ValidationFailedError(str(exc))


class DraftCoverLetter:
    """A cover letter for one job post: Gemini writes the body on plans that include it, a local template otherwise."""

    def __init__(self, profiles: DocumentProfiles, writer: CoverLetterWriter, keys: AiKeys, limiter: RateLimiter):
        self._profiles, self._writer, self._keys, self._limiter = profiles, writer, keys, limiter

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str], job_text: str, title: str, company: str,
                language: str) -> Dict[str, Any]:
        policy = ensure_feature(get_tier_policy(user), "can_link_autofill", "Cover Letter AI per Lowongan")
        self._limiter.hit("cover_letter", user["id"], limit=10, window_sec=300,
                          message="Terlalu banyak permintaan cover letter. Coba lagi dalam beberapa menit.")
        profile = self._profiles.vaulted(user, vault_key)
        ensure_vault_unlocked(profile, "menyusun cover letter")
        try:
            return self._writer.write(job_text or "", profile, title or "", company or "", language or "auto",
                                      self._keys.gemini_key(), user["id"], bool(policy.get("can_gemini_ai", False)),
                                      str(policy.get("tier", "STANDAR")))
        except ValueError as exc:
            raise ValidationFailedError(str(exc))


class RecordEmailApplication:
    def __init__(self, apps: ApplicationRepository, activity: ActivityLog, clock: Callable[[], float] = time.time,
                 new_id: Callable[[], str] = lambda: uuid.uuid4().hex):
        self._apps, self._activity, self._clock, self._new_id = apps, activity, clock, new_id
    def execute(self, user_id: str, to_email: str, title: str, company: str, subject: str, location: str) -> Dict[str, str]:
        to_email = (to_email or "").strip()
        title = (title or "Staff / Specialist").strip()
        company = (company or "Perusahaan Tujuan").strip()
        subject = (subject or "").strip()
        location = (location or "Indonesia").strip()
        job_id = f"email-{self._new_id()}"
        self._apps.record(
            user_id, job_id=job_id, platform="Email HRD", title=title, company=company, location=location,
            url=f"mailto:{to_email}" if to_email else "", status="APPLIED",
            notes=f"AI Email Apply (Gmail) ke {to_email or 'HRD'} • Subjek: {subject[:80]}", salary_range="-",
        )
        self._activity.record(
            "email_apply", "EMAIL_APPLY",
            f"Lamaran Email HRD ({title} - {company}) ke {to_email or 'HRD'} dicatat ke Kanban CRM.", user_id=user_id,
        )
        return {"job_id": job_id, "company": company}
