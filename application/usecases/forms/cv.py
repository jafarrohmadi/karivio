"""
application/usecases/forms/cv.py
CV tailoring, ATS PDF export, one-click tailor, latest PDF, and multi-CV variants.
"""
import base64
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Dict, List, Mapping, Optional

from application.interfaces.forms import (
    AiKeys,
    CvEngine,
    CvVariantStore,
    DocumentProfiles,
    FormFiles,
    GeneratedForms,
    PdfRenderer,
    RateLimiter,
)
from domain.entitlements import ensure_feature, get_tier_policy
from domain.exceptions import FeatureNotInPlanError, NotFoundError, ServiceFailureError, ValidationFailedError
from domain.forms import ats_pdf_name

log = logging.getLogger(__name__)


def _gemini_key(user: Mapping[str, Any], keys: AiKeys) -> str:
    return keys.gemini_key() if get_tier_policy(user).get("can_gemini_ai") else ""


class TailorCv:
    def __init__(self, profiles: DocumentProfiles, engine: CvEngine, keys: AiKeys):
        self._profiles, self._engine, self._keys = profiles, engine, keys

    def execute(self, user: Mapping[str, Any], job_title: str, company: str, job_description: str,
                template: str, extra_keywords: Optional[List[str]]) -> Dict[str, Any]:
        profile = self._profiles.stored(user)
        template = (template or "resume_com").strip().lower()
        result = self._engine.tailor(profile, job_title.strip(), company.strip(), job_description.strip(),
                                     extra_keywords or [], _gemini_key(user, self._keys))
        return {"status": "ok", **result, "template": template,
                "preview_html": self._engine.render_html(profile, result["tailored"], template)}


@dataclass(frozen=True)
class ExportedPdf:
    filename: str
    path: str


class ExportCvPdf:
    def __init__(self, profiles: DocumentProfiles, engine: CvEngine, renderer: PdfRenderer, files: FormFiles,
                 forms: GeneratedForms, limiter: RateLimiter, now: Callable[[], datetime] = datetime.now,
                 feature_name: str = "Ekspor PDF CV ATS"):
        self._profiles, self._engine, self._renderer, self._files, self._forms = profiles, engine, renderer, files, forms
        self._limiter, self._now, self._feature_name = limiter, now, feature_name

    def execute(self, user: Mapping[str, Any], template: str = "", tailored: Optional[Dict[str, Any]] = None,
                job_title: str = "", company: str = "", job_description: str = "",
                extra_keywords: Optional[List[str]] = None) -> ExportedPdf:
        ensure_feature(get_tier_policy(user), "can_export_pdf", self._feature_name)
        uid = user["id"]
        self._limiter.hit("pdf_export", uid, limit=10, window_sec=300,
                          message="Batas ekspor PDF sementara tercapai (maks 10x per 5 menit). Mohon tunggu sebentar.")
        profile = self._profiles.stored(user)
        template = (template or "resume_com").strip().lower()
        if not tailored:
            tailored = self._engine.tailor(profile, job_title.strip(), company.strip(), job_description.strip(),
                                           extra_keywords or [], None)["tailored"]
        html = self._engine.render_html(profile, tailored, template)
        name = (profile.get("personal_info", {}) or {}).get("full_name") or profile.get("full_name") or user.get("full_name") or "Kandidat"
        filename = ats_pdf_name(name, self._now().strftime("%Y%m%d_%H%M%S"))
        path = self._files.output_path(filename)
        try:
            self._renderer.render(html, path)
        except Exception:
            log.exception("ATS PDF render failed")
            raise ServiceFailureError("Gagal merender PDF ATS. Silakan coba lagi.")
        try:  # ownership record keeps the file protected by the anti-IDOR download check
            self._forms.record(uid, f"CV_ATS_{template}.pdf", filename, path, 0, [])
        except Exception:
            log.exception("could not record PDF ownership")
        return ExportedPdf(filename, path)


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

    def execute(self, user: Mapping[str, Any], job_title: str, company: str, job_description: str, template: str) -> QuickTailorResult:
        ensure_feature(get_tier_policy(user), "can_export_pdf", "1-Klik Tailor CV PDF")
        profile = self._profiles.stored(user)
        title, comp, jd = job_title.strip(), company.strip(), job_description.strip()
        analyzed = self._engine.tailor(profile, title, comp, jd, [], None)
        exported = self._export.execute(
            user, template=(template or "executive").strip().lower(), tailored=analyzed["tailored"],
            job_title=title, company=comp, job_description=jd,
        )
        encoded = ""
        if self._files.exists(exported.path):
            encoded = base64.b64encode(self._files.read(exported.path)).decode("ascii")
        return QuickTailorResult(exported.filename, analyzed.get("match_score", analyzed.get("after_score", 0)), analyzed.get("matched_keywords", [])[:8], encoded)


class LatestCvPdf:
    """The user's newest saved PDF, or a freshly rendered one when none exists (extension auto-upload)."""

    def __init__(self, forms: GeneratedForms, files: FormFiles, export: ExportCvPdf):
        self._forms, self._files, self._export = forms, files, export

    def execute(self, user: Mapping[str, Any]) -> ExportedPdf:
        for form in self._forms.list(user["id"], 30):
            name, path = form.get("output_filename") or "", form.get("file_path") or ""
            if name.lower().endswith(".pdf") and path and self._files.exists(path):
                return ExportedPdf(name, path)
        exported = self._export.execute(user, template="executive")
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
