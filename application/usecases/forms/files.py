"""
application/usecases/forms/files.py
Fill an uploaded (or sample) HR biodata spreadsheet from the profile, list and download generated files.
"""
import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Any, BinaryIO, Callable, Dict, List, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.forms import DocumentProfiles, ExcelFiller, FormFiles, GeneratedForms
from domain.entitlements import ensure_feature, get_tier_policy, normalize_tier
from domain.exceptions import DomainError, NotFoundError, PayloadTooLargeError, ServiceFailureError
from domain.forms import (
    BIFF8_MAGIC,
    download_media,
    ensure_can_download,
    ensure_vault_unlocked,
    excel_output_name,
    sanitize_upload_name,
    validate_download_name,
    validate_excel_filename,
)

log = logging.getLogger(__name__)
SAMPLE_NAME = "Formulir_Biodata_Pelamar_Karivio.xlsx"


@dataclass(frozen=True)
class FilledForm:
    filename: str
    matched_count: int
    matched_details: List[str]


class FillExcelForm:
    def __init__(self, profiles: DocumentProfiles, filler: ExcelFiller, files: FormFiles, forms: GeneratedForms,
                 activity: ActivityLog, max_bytes: int, now: Callable[[], datetime] = datetime.now,
                 new_token: Callable[[], str] = lambda: ""):
        self._profiles, self._filler, self._files, self._forms = profiles, filler, files, forms
        self._activity, self._max_bytes, self._now, self._new_token = activity, max_bytes, now, new_token
    def _stamp(self) -> str:
        """Timestamp plus an optional random token. Names built from the clock alone repeat when two people act
        in the same second, and the second file then replaces the first. Production wiring supplies the token."""
        stamp = self._now().strftime("%Y%m%d_%H%M%S")
        token = self._new_token()
        return f"{stamp}_{token}" if token else stamp

    def execute(self, user: Mapping[str, Any], filename: str, stream: BinaryIO, vault_key: Optional[str]) -> FilledForm:
        ensure_feature(get_tier_policy(user), "can_excel_fill", "Isi Biodata Excel HRD")
        validate_excel_filename(filename)
        stamp = self._stamp()
        safe_name = sanitize_upload_name(filename)
        input_path = self._files.new_upload_path(stamp, safe_name)
        self._files.save_upload(input_path, stream, self._max_bytes)
        try:
            if self._files.size(input_path) > self._max_bytes:
                raise PayloadTooLargeError("Ukuran berkas Excel melebihi batas maksimal 5 MB.")
            output_name = excel_output_name(stamp, safe_name, self._files.head(input_path) == BIFF8_MAGIC)
            output_path = self._files.output_path(output_name)
            try:
                profile = self._profiles.vaulted(user, vault_key)
                ensure_vault_unlocked(profile, "mengisi formulir Excel")
                count, details = self._filler.fill(input_path, output_path, profile)
            except DomainError:
                raise
            except Exception:
                log.exception("excel fill failed")
                raise ServiceFailureError("Gagal memproses file Excel. Pastikan berkas adalah formulir Excel yang valid.")
            self._forms.record(user["id"], filename, output_name, output_path, count, details)
            self._activity.record("excel", "EXCEL_FILL", f"Formulir Excel '{filename}' berhasil diisi otomatis ({count} kolom terisi).", user_id=user["id"])
            return FilledForm(output_name, count, details)
        finally:
            self._files.remove(input_path)


class FillSampleForm:
    def __init__(self, profiles: DocumentProfiles, filler: ExcelFiller, files: FormFiles, forms: GeneratedForms,
                 activity: ActivityLog, now: Callable[[], datetime] = datetime.now,
                 new_token: Callable[[], str] = lambda: ""):
        self._profiles, self._filler, self._files, self._forms = profiles, filler, files, forms
        self._activity, self._now, self._new_token = activity, now, new_token
    def _stamp(self) -> str:
        """Timestamp plus an optional random token. Names built from the clock alone repeat when two people act
        in the same second, and the second file then replaces the first. Production wiring supplies the token."""
        stamp = self._now().strftime("%Y%m%d_%H%M%S")
        token = self._new_token()
        return f"{stamp}_{token}" if token else stamp

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str]) -> FilledForm:
        ensure_feature(get_tier_policy(user), "can_excel_fill", "Isi Biodata Excel HRD")
        template = self._files.sample_template()
        output_name = f"Terisi_{self._stamp()}_Contoh_Biodata_Karivio.xlsx"
        output_path = self._files.output_path(output_name)
        try:
            profile = self._profiles.vaulted(user, vault_key)
            ensure_vault_unlocked(profile, "mengisi formulir Excel")
            count, details = self._filler.fill(template, output_path, profile)
        except DomainError:
            raise
        except Exception:
            log.exception("sample form fill failed")
            raise ServiceFailureError("Gagal memproses template contoh.")
        self._forms.record(user["id"], SAMPLE_NAME, output_name, output_path, count, details)
        self._activity.record("excel", "EXCEL_FILL", f"Formulir sampel '{SAMPLE_NAME}' berhasil diisi otomatis ({count} kolom).", user_id=user["id"])
        return FilledForm(output_name, count, details)


class ListForms:
    def __init__(self, forms: GeneratedForms, files: FormFiles):
        self._forms, self._files = forms, files

    def execute(self, user_id: str, limit: int) -> List[Dict[str, Any]]:
        limit = max(1, min(int(limit or 25), 100))
        rows = self._forms.list(user_id, limit * 2)
        return [f for f in rows if f.get("file_path") and self._files.exists(f["file_path"])][:limit]


@dataclass(frozen=True)
class DownloadTarget:
    path: str
    filename: str
    media_type: str


class DownloadForm:
    def __init__(self, forms: GeneratedForms, files: FormFiles):
        self._forms, self._files = forms, files

    def execute(self, user: Mapping[str, Any], filename: str) -> DownloadTarget:
        safe_name = validate_download_name(filename)
        ensure_can_download(self._forms.owner_of(safe_name), user["id"], normalize_tier(user.get("tier")) == "ADMIN")
        path = self._files.resolve_output(safe_name)
        if not self._files.exists(path):
            raise NotFoundError("File tidak ditemukan.")
        name, media = download_media(safe_name, self._files.head(path) == BIFF8_MAGIC)
        return DownloadTarget(path, name, media)
