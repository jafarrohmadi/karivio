"""
application/usecases/forms/cv.py
CV tailoring, ATS PDF export, one-click tailor, latest PDF, and multi-CV variants.
"""
import base64
import logging
from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional

from application.interfaces.forms import (
    AiKeys,
    CvEngine,
    CvVariantStore,
    DocumentProfiles,
    FormFiles,
    GeneratedForms,
    RateLimiter,
)
from application.usecases.forms.pdf_publisher import ExportedPdf, PublishPdf
from domain.entitlements import ensure_feature, get_tier_policy
from domain.exceptions import FeatureNotInPlanError, NotFoundError, ServiceFailureError, ValidationFailedError
from domain.forms import ensure_vault_unlocked

log = logging.getLogger(__name__)

_VAULT_PREFIX = "ENCv1$"


def document_profile(profiles: DocumentProfiles, user: Mapping[str, Any], vault_key: Optional[str],
                     action: str, require_unlocked: bool) -> Dict[str, Any]:
    """The profile a CV document is rendered from, with vault-encrypted contact data decrypted.

    The stored row keeps email, phone and other personal data encrypted once the vault is set up, so
    rendering it directly printed ciphertext ("ENCv1$...") on the CV. With the vault open the decrypted
    personal data replaces it; with the vault locked a PDF is refused (HTTP 423) and a preview is masked.
    """
    stored = dict(profiles.stored(user))
    opened = profiles.vaulted(user, vault_key)
    security = opened.get("vault_security") or {}
    if not security.get("enabled"):
        return stored
    if security.get("locked") and require_unlocked:
        ensure_vault_unlocked(opened, action)
    for key, value in list(stored.items()):
        if isinstance(value, str) and value.startswith(_VAULT_PREFIX):
            stored[key] = ""
    stored["personal_info"] = dict(opened.get("personal_info") or {})
    if not security.get("locked"):
        for key in ("education", "experiences"):
            if opened.get(key) and not stored.get(key):
                stored[key] = opened[key]
    return stored


def _gemini_key(user: Mapping[str, Any], keys: AiKeys) -> str:
    return keys.gemini_key() if get_tier_policy(user).get("can_gemini_ai") else ""


class TailorCv:
    def __init__(self, profiles: DocumentProfiles, engine: CvEngine, keys: AiKeys):
        self._profiles, self._engine, self._keys = profiles, engine, keys

    def execute(self, user: Mapping[str, Any], job_title: str, company: str, job_description: str,
                template: str, extra_keywords: Optional[List[str]], vault_key: Optional[str] = None) -> Dict[str, Any]:
        profile = document_profile(self._profiles, user, vault_key, "menyesuaikan CV", require_unlocked=False)
        template = (template or "resume_com").strip().lower()
        result = self._engine.tailor(profile, job_title.strip(), company.strip(), job_description.strip(),
                                     extra_keywords or [], _gemini_key(user, self._keys))
        return {"status": "ok", **result, "template": template,
                "preview_html": self._engine.render_html(profile, result["tailored"], template)}


class ExportCvPdf:
    def __init__(self, profiles: DocumentProfiles, engine: CvEngine, publisher: PublishPdf, limiter: RateLimiter):
        self._profiles, self._engine, self._publisher, self._limiter = profiles, engine, publisher, limiter

    def execute(self, user: Mapping[str, Any], template: str = "", tailored: Optional[Dict[str, Any]] = None,
                job_title: str = "", company: str = "", job_description: str = "",
                extra_keywords: Optional[List[str]] = None, vault_key: Optional[str] = None) -> ExportedPdf:
        ensure_feature(get_tier_policy(user), "can_export_pdf", "Ekspor PDF CV ATS")
        uid = user["id"]
        profile = document_profile(self._profiles, user, vault_key, "membuat PDF CV", require_unlocked=True)
        self._limiter.hit("pdf_export", uid, limit=10, window_sec=300,
                          message="Batas ekspor PDF sementara tercapai (maks 10x per 5 menit). Mohon tunggu sebentar.")
        template = (template or "resume_com").strip().lower()
        if not tailored:
            tailored = self._engine.tailor(profile, job_title.strip(), company.strip(), job_description.strip(),
                                           extra_keywords or [], None)["tailored"]
        html = self._engine.render_html(profile, tailored, template)
        name = (profile.get("personal_info", {}) or {}).get("full_name") or profile.get("full_name") or user.get("full_name") or "Kandidat"
        return self._publisher.execute(uid, html, name, f"CV_ATS_{template}.pdf")


@dataclass(frozen=True)
class QuickTailorResult:
    filename: str
    match_score: int
    matched_keywords: List[str]
    base64: str


class QuickTailorPdf:
    """One click from the browser extension: tailor to the job, render the PDF, return it inline."""

    def __init__(self, profiles: DocumentProfiles, engine: CvEngine, export: ExportCvPdf, files: FormFiles):
        self._profiles, self._engine, self._export, self._files = profiles, engine, export, files

    def execute(self, user: Mapping[str, Any], job_title: str, company: str, job_description: str, template: str,
                vault_key: Optional[str] = None) -> QuickTailorResult:
        ensure_feature(get_tier_policy(user), "can_export_pdf", "1-Klik Tailor CV PDF")
        profile = document_profile(self._profiles, user, vault_key, "membuat PDF CV", require_unlocked=True)
        title, comp, jd = job_title.strip(), company.strip(), job_description.strip()
        analyzed = self._engine.tailor(profile, title, comp, jd, [], None)
        exported = self._export.execute(
            user, template=(template or "executive").strip().lower(), tailored=analyzed["tailored"],
            job_title=title, company=comp, job_description=jd, vault_key=vault_key,
        )
        encoded = ""
        if self._files.exists(exported.path):
            encoded = base64.b64encode(self._files.read(exported.path)).decode("ascii")
        return QuickTailorResult(exported.filename, analyzed.get("match_score", analyzed.get("after_score", 0)), analyzed.get("matched_keywords", [])[:8], encoded)


class LatestCvPdf:
    """The user's newest saved PDF, or a freshly rendered one when none exists (extension auto-upload)."""

    def __init__(self, forms: GeneratedForms, files: FormFiles, export: ExportCvPdf):
        self._forms, self._files, self._export = forms, files, export

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str] = None) -> ExportedPdf:
        for form in self._forms.list(user["id"], 30):
            name, path = form.get("output_filename") or "", form.get("file_path") or ""
            if name.lower().endswith(".pdf") and path and self._files.exists(path):
                return ExportedPdf(name, path)
        exported = self._export.execute(user, template="executive", vault_key=vault_key)
        if not self._files.exists(exported.path):
            raise ServiceFailureError("Gagal menyiapkan berkas CV PDF.")
        return exported


# ---- multi-CV variants --------------------------------------------------------------------------

class ListCvVariants:
    def __init__(self, profiles: DocumentProfiles, store: CvVariantStore):
        self._profiles, self._store = profiles, store

    def execute(self, user: Mapping[str, Any]) -> Dict[str, Any]:
        policy = get_tier_policy(user)
        return {"status": "ok", "max_variants": policy["max_cv_variants"], **self._store.list(user["id"], self._profiles.stored(user))}


class UpsertCvVariant:
    def __init__(self, profiles: DocumentProfiles, store: CvVariantStore):
        self._profiles, self._store = profiles, store

    def execute(self, user: Mapping[str, Any], payload: Mapping[str, Any]) -> Dict[str, Any]:
        policy = get_tier_policy(user)
        try:
            result = self._store.upsert(user["id"], payload, self._profiles.stored(user), int(policy["max_cv_variants"]))
        except ValueError as exc:
            # on the entry-level plans a refusal means "upgrade", elsewhere it is a bad request
            raise (FeatureNotInPlanError if policy["tier"] in ("UNPAID", "STANDAR") else ValidationFailedError)(str(exc))
        return {"status": "ok", "max_variants": policy["max_cv_variants"], **result}


class ActivateCvVariant:
    """Makes a variant active and copies its headline, summary, skills and salary into the live profile."""

    def __init__(self, profiles: DocumentProfiles, store: CvVariantStore):
        self._profiles, self._store = profiles, store

    def execute(self, user: Mapping[str, Any], variant_id: str) -> Dict[str, Any]:
        active = self._store.activate(user["id"], variant_id)
        if not active:
            raise NotFoundError("Profil CV tidak ditemukan.")
        try:
            profile = self._profiles.vaulted(user, None)
            personal = profile.get("personal_info") if isinstance(profile.get("personal_info"), dict) else {}
            if active.get("headline"):
                personal["headline"] = profile["headline"] = active["headline"]
            if active.get("summary"):
                personal["about"] = profile["summary"] = active["summary"]
            if active.get("skills"):
                profile["skills"] = active["skills"]
            if active.get("expected_salary"):
                personal["expected_salary"] = profile["expected_salary"] = active["expected_salary"]
            profile["personal_info"] = personal
            self._profiles.save(profile, user)
        except Exception:
            log.exception("multi-CV profile sync failed")
        return {"status": "ok", "active_variant": active}


class DeleteCvVariant:
    def __init__(self, store: CvVariantStore):
        self._store = store

    def execute(self, user: Mapping[str, Any], variant_id: str) -> Dict[str, Any]:
        try:
            return {"status": "ok", **self._store.delete(user["id"], variant_id)}
        except ValueError as exc:
            raise ValidationFailedError(str(exc))
