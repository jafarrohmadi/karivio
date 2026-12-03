"""
application/usecases/profile/import_cv.py
Upload a CV (.pdf/.docx): read it, fill the profile, and produce an ATS-format PDF for auto-upload.
"""
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Dict, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.profile import AtsCvPdf, CvDocuments, GeneratedFiles, ProfileStore
from domain.exceptions import ValidationFailedError, VaultLockedError
from domain.profile import merge_imported_cv, safe_file_label, validate_cv_text, validate_cv_upload

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class ImportCvCommand:
    user: Mapping[str, Any]
    tier: str                   # normalised tier
    can_use_ai: bool            # plan includes Gemini (or the user is an admin)
    gemini_api_key: str         # only used when can_use_ai
    vault_key: Optional[str]
    filename: str
    content: bytes


@dataclass(frozen=True)
class ImportCvResult:
    ai_powered: bool
    saved_pdf_filename: str
    ats_pdf_filename: str
    ats_pdf_url: str
    counts: Dict[str, int]


class ImportCv:
    def __init__(
        self,
        store: ProfileStore,
        documents: CvDocuments,
        ats_pdf: AtsCvPdf,
        files: GeneratedFiles,
        activity: ActivityLog,
        now: Callable[[], datetime] = datetime.now,
        new_token: Callable[[], str] = lambda: "",
    ):
        self._store, self._documents, self._ats_pdf = store, documents, ats_pdf
        self._files, self._activity, self._now, self._new_token = files, activity, now, new_token

    def execute(self, cmd: ImportCvCommand) -> ImportCvResult:
        uid = cmd.user["id"]
        upload = validate_cv_upload(cmd.filename, len(cmd.content))
        try:
            raw_text = self._documents.extract_text(cmd.content, upload.filename)
        except ValueError as exc:
            raise ValidationFailedError(str(exc))
        except Exception as exc:
            raise ValidationFailedError(f"Gagal membaca teks dari berkas CV: {exc}")
        validate_cv_text(raw_text)

        # Personal data may only be stored encrypted, so the vault PIN is required before saving. Check it
        # before parsing so the CV text is not sent to Gemini (and quota spent) for nothing.
        if not cmd.vault_key:
            raise VaultLockedError(
                "🔒 Brankas Data Pribadi sedang terkunci. Buat / masukkan PIN Pengaman Anda terlebih dahulu agar data CV langsung terenkripsi Zero-Knowledge."
            )
        parsed = self._documents.parse(raw_text, cmd.gemini_api_key if cmd.can_use_ai else "", uid, cmd.tier)
        merged, filled = merge_imported_cv(self._store.get(user=cmd.user, vault_key=cmd.vault_key) or {}, parsed)
        self._store.save(merged, user=cmd.user, vault_key=cmd.vault_key)

        person = safe_file_label(merged["personal_info"].get("full_name") or "Kandidat")
        stamp = self._now().strftime("%Y%m%d_%H%M%S")
        token = self._new_token()
        stamp = f"{stamp}_{token}" if token else stamp
        ats_name, ats_url = self._build_ats_pdf(uid, person, stamp, merged, upload.filename, filled)
        saved_name = ats_name
        if not saved_name and upload.extension == "pdf":
            saved_name, ats_url = self._keep_original_pdf(uid, person, stamp, cmd.content, upload.filename, filled)

        counts = {
            "personal_fields": filled,
            "experiences": len(parsed.get("experiences") or []),
            "education": len(parsed.get("education") or []),
            "skills": len(parsed.get("skills") or []),
        }
        self._activity.record(
            "user", "CV_IMPORT",
            f"Import CV ({upload.filename}) + upgrade ke format ATS Karivio ({saved_name}): "
            f"{counts['experiences']} pengalaman, {counts['education']} pendidikan, {counts['skills']} keahlian.",
            user_id=uid,
        )
        return ImportCvResult(bool(parsed.get("ai_powered")), saved_name, ats_name, ats_url, counts)

    def _build_ats_pdf(self, uid, person, stamp, merged, source_name, filled):
        name = f"CV_ATS_Karivio_{person}_{stamp}.pdf"
        path = self._files.path_for(name)
        try:
            self._ats_pdf.render(merged, path)
            self._files.record(uid, f"CV_ATS_From_{source_name[:80]}", name, path, filled)
            return name, f"/api/forms/download/{name}"
        except Exception:
            log.exception("ATS PDF render failed; falling back to the uploaded PDF")
            return "", ""

    def _keep_original_pdf(self, uid, person, stamp, content, source_name, filled):
        name = f"CV_Upload_{person}_{stamp}.pdf"
        path = self._files.write(name, content)
        try:
            self._files.record(uid, source_name[:120], name, path, filled)
            return name, f"/api/forms/download/{name}"
        except Exception:
            log.exception("could not log the uploaded CV")
            return name, ""
