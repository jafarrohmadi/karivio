"""
infrastructure/adapters/forms.py
Adapters for the forms / CV / interview / job-match ports over the existing engines in core/ and the SQL repositories.
"""
import os
import shutil
from typing import Any, BinaryIO, Dict, List, Mapping, Optional, Tuple

from fastapi import HTTPException

from domain.exceptions import PermissionDeniedError, RateLimitedError
from services.biodata_template import ensure_sample_biodata_template


class StoredOrVaultedProfiles:
    def __init__(self, profiles):
        self._profiles = profiles

    def stored(self, user: Mapping[str, Any]) -> Dict[str, Any]:
        from core.deps import get_profile_data
        return self._profiles.get_candidate_profile(user["id"]) or get_profile_data(user=dict(user))

    def vaulted(self, user: Mapping[str, Any], vault_key: Optional[str]) -> Dict[str, Any]:
        from core.deps import get_profile_data
        return get_profile_data(user=dict(user), vault_key=vault_key)

    def save(self, profile: Dict[str, Any], user: Mapping[str, Any]) -> None:
        from core.deps import save_profile_data
        save_profile_data(profile, user=dict(user))


class ConfigOrEnvKeys:
    def gemini_key(self) -> str:
        from core.deps import get_config_data
        return get_config_data().get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")


class MiddlewareRateLimiter:
    def hit(self, bucket: str, key: str, limit: int, window_sec: int, message: str) -> None:
        from core.middleware import check_rate_limit
        try:
            check_rate_limit(bucket, key, limit=limit, window_sec=window_sec, message=message)
        except HTTPException as exc:
            raise RateLimitedError(str(exc.detail))


class DiskFormFiles:
    def __init__(self, upload_dir: str, output_dir: str, base_dir: str):
        self._uploads, self._outputs, self._base = upload_dir, output_dir, base_dir

    def new_upload_path(self, timestamp: str, safe_name: str) -> str:
        return os.path.join(self._uploads, f"{timestamp}_{safe_name}")

    def output_path(self, name: str) -> str:
        return os.path.join(self._outputs, name)

    def resolve_output(self, name: str) -> Optional[str]:
        path = os.path.abspath(os.path.join(self._outputs, name))
        if not path.startswith(os.path.abspath(self._outputs)):
            raise PermissionDeniedError("Akses direktori ditolak.")
        return path

    def save_upload(self, path: str, stream: BinaryIO, max_bytes: int = 0) -> None:
        """Copy in chunks and stop one byte past `max_bytes`, so an oversized upload is never written
        to disk in full; the caller's size check then rejects it."""
        if not max_bytes:
            with open(path, "wb") as buffer:
                shutil.copyfileobj(stream, buffer)
            return
        written = 0
        with open(path, "wb") as buffer:
            while written <= max_bytes:
                chunk = stream.read(min(64 * 1024, max_bytes + 1 - written))
                if not chunk:
                    break
                buffer.write(chunk)
                written += len(chunk)

    def size(self, path: str) -> int:
        return os.path.getsize(path)

    def head(self, path: str, count: int = 8) -> bytes:
        with open(path, "rb") as fh:
            return fh.read(count)

    def read(self, path: str) -> bytes:
        with open(path, "rb") as fh:
            return fh.read()

    def exists(self, path: str) -> bool:
        return os.path.exists(path)

    def remove(self, path: str) -> None:
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass

    def sample_template(self) -> str:
        return ensure_sample_biodata_template(self._base)


class SqlGeneratedForms:
    def __init__(self, forms):
        self._forms = forms

    def record(self, user_id, original_filename, output_filename, path, matched_count, details) -> None:
        self._forms.record_generated_form(
            original_filename=original_filename, output_filename=output_filename, file_path=path,
            matched_count=matched_count, matched_details=details, user_id=user_id,
        )

    def owner_of(self, output_filename: str) -> Optional[str]:
        return self._forms.get_form_owner(output_filename)

    def list(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        return self._forms.get_generated_forms(limit=limit, user_id=user_id)


class ExcelBiodataFiller:
    def fill(self, input_path: str, output_path: str, profile: Dict[str, Any]) -> Tuple[int, List[str]]:
        from core.excel_filler import fill_hr_biodata_excel
        return fill_hr_biodata_excel(input_path, output_path, profile)


class AtsCvEngine:
    def tailor(self, profile, job_title, company, job_description, extra_keywords, api_key) -> Dict[str, Any]:
        from core.cv_tailor import analyze_and_tailor_cv
        kwargs = {"api_key": api_key} if api_key is not None else {}
        return analyze_and_tailor_cv(profile=profile, job_title=job_title, company=company, job_description=job_description,
                                     extra_keywords=extra_keywords, **kwargs)

    def render_html(self, profile, tailored, template) -> str:
        from core.cv_tailor import render_ats_cv_html
        return render_ats_cv_html(profile=profile, tailored=tailored, template=template)


class ChromiumPdfRenderer:
    def render(self, html: str, output_path: str) -> None:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(html, wait_until="load")
            page.pdf(path=output_path, format="A4", print_background=True,
                     margin={"top": "12mm", "bottom": "12mm", "left": "14mm", "right": "14mm"})
            browser.close()


class StarInterviewEngine:
    def generate(self, profile, role, company, job_description, interview_stage, api_key) -> Dict[str, Any]:
        from core.interview_prep import generate_interview_prep
        return generate_interview_prep(profile=profile, role=role, company=company, job_description=job_description,
                                       interview_stage=interview_stage, api_key=api_key)

    def evaluate(self, question, user_answer, role, company, profile, api_key) -> Dict[str, Any]:
        from core.interview_prep import evaluate_interview_answer
        return evaluate_interview_answer(question=question, user_answer=user_answer, role=role, company=company,
                                         profile=profile, api_key=api_key)


class KeywordJobMatchEngine:
    def keywords(self, job_description: str, job_title: str) -> List[str]:
        from core.cv_tailor import extract_jd_keywords
        return extract_jd_keywords(job_description, job_title)

    def corpus(self, profile: Dict[str, Any]) -> str:
        from core.cv_tailor import _profile_corpus
        return _profile_corpus(profile)

    def display(self, keyword: str) -> str:
        from core.cv_tailor import _display_kw
        return _display_kw(keyword)

    def personal(self, profile: Dict[str, Any]) -> Dict[str, Any]:
        from core.cv_tailor import _get_personal
        return _get_personal(profile)


class JsonCvVariants:
    def list(self, user_id, profile) -> Dict[str, Any]:
        from core.multi_cv import list_cv_variants
        return list_cv_variants(user_id, profile)

    def upsert(self, user_id, payload, profile, max_variants) -> Dict[str, Any]:
        from core.multi_cv import upsert_cv_variant
        return upsert_cv_variant(user_id, payload, profile, max_variants=max_variants)

    def activate(self, user_id, variant_id) -> Optional[Dict[str, Any]]:
        from core.multi_cv import activate_cv_variant
        return activate_cv_variant(user_id, variant_id)

    def delete(self, user_id, variant_id) -> Dict[str, Any]:
        from core.multi_cv import delete_cv_variant
        return delete_cv_variant(user_id, variant_id)


class AtsLinkAutofill:
    def autofill(self, url, profile, custom_title, custom_company, custom_location, api_key, user_id) -> Dict[str, Any]:
        from core.link_autofill import autofill_from_job_link
        return autofill_from_job_link(url=url, profile=profile, custom_title=custom_title, custom_company=custom_company,
                                      custom_location=custom_location, api_key=api_key, user_id=user_id)


class AiCoverLetterWriter:
    def write(self, job_text, profile, title, company, language, api_key, user_id, use_gemini, tier) -> Dict[str, Any]:
        from core.cover_letter import draft_cover_letter
        return draft_cover_letter(job_text=job_text, profile=profile, title=title, company=company, language=language,
                                  api_key=api_key, user_id=user_id, use_gemini=use_gemini, tier=tier)


class GmailEmailDrafter:
    def draft(self, job_text, profile, to_email, title, company, language, api_key, user_id, use_gemini) -> Dict[str, Any]:
        from core.email_apply import draft_email_application
        return draft_email_application(job_text=job_text, profile=profile, custom_to_email=to_email, custom_title=title,
                                       custom_company=company, language=language, api_key=api_key, user_id=user_id, use_gemini=use_gemini)
