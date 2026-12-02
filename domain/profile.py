"""
domain/profile.py
Candidate profile rules: the API view of a profile, merging a parsed CV into it, and CV upload limits.
Pure functions; reading and storing the profile is the store's job.
"""
from dataclasses import dataclass
from typing import Any, Dict, Tuple

from domain.exceptions import ValidationFailedError

MAX_CV_BYTES = 5 * 1024 * 1024
MIN_CV_TEXT_LENGTH = 30
ALLOWED_CV_EXTENSIONS = ("pdf", "docx")


def profile_view(profile: Dict[str, Any]) -> Dict[str, Any]:
    """Shape returned by GET /api/profile."""
    p_info = profile.get("personal_info", {})
    return {
        "profile": profile,
        "personal_info": p_info,
        "education": profile.get("education", []),
        "experiences": profile.get("experiences", []),
        "skills": profile.get("skills", []),
        "summary": profile.get("summary", ""),
        "expected_salary": profile.get("expected_salary", "8000000"),
        "vault_security": profile.get("vault_security", {"enabled": False, "locked": False, "unlocked": False}),
        "search_settings": {
            "keywords": profile.get("target_keywords", []),
            "blacklist_keywords": profile.get("blacklist_keywords", []),
            "location": p_info.get("city", "Jakarta"),
            "limit_per_session": 5,
        },
        "answers_mapping": {
            "expected_salary": profile.get("expected_salary", "8000000"),
            "experience_years": str(max(1, len(profile.get("experiences", [])) * 2)),
        },
    }


@dataclass(frozen=True)
class CvUpload:
    filename: str
    extension: str


def validate_cv_upload(filename: str, size: int) -> CvUpload:
    name = (filename or "cv.pdf").strip()
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if ext not in ALLOWED_CV_EXTENSIONS:
        raise ValidationFailedError("Format file tidak didukung. Unggah CV berformat .pdf atau .docx.")
    if size == 0:
        raise ValidationFailedError("Berkas CV kosong.")
    if size > MAX_CV_BYTES:
        raise ValidationFailedError("Ukuran berkas CV maksimal 5 MB.")
    return CvUpload(filename=name, extension=ext)


def validate_cv_text(raw_text: str) -> None:
    if not raw_text or len(raw_text.strip()) < MIN_CV_TEXT_LENGTH:
        raise ValidationFailedError(
            "Teks CV tidak terbaca (kemungkinan PDF hasil scan gambar). Gunakan CV PDF berbasis teks atau DOCX."
        )


def merge_imported_cv(existing: Dict[str, Any], parsed: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    """Overlay parsed CV data on the stored profile; returns (merged profile, personal fields filled)."""
    merged = dict(existing)
    personal = dict(existing.get("personal_info") or {})
    filled = 0
    for key, value in (parsed.get("personal_info") or {}).items():
        if value and str(value).strip():
            personal[key] = str(value).strip()
            filled += 1
    merged["personal_info"] = personal
    if personal.get("full_name"):
        merged["full_name"] = personal["full_name"]
    if personal.get("city"):
        merged["city"] = personal["city"]
    if personal.get("about"):
        merged["summary"] = personal["about"]
    for section in ("education", "experiences", "skills", "target_keywords"):
        if parsed.get(section):
            merged[section] = parsed[section]
    return merged, filled


def safe_file_label(full_name: str) -> str:
    """Letters and digits only, for use inside generated file names."""
    label = "".join(c if c.isalnum() else "_" for c in (full_name or "Kandidat")).strip("_")
    return label or "Kandidat"


def describe_profile(profile: Dict[str, Any], fallback_name: str, combine_first_last: bool = True) -> Tuple[str, str]:
    """(display name, headline) used by the profile picker."""
    info = profile.get("personal_info", {})
    combined = f"{info.get('first_name', '')} {info.get('last_name', '')}".strip() if combine_first_last else ""
    name = info.get("full_name") or combined or fallback_name
    return name, info.get("headline") or "Profesional"
