"""
domain/forms.py
Rules for uploaded/generated form files: accepted types, safe names, who may download what, and the
vault guard that keeps personal data out of documents while the vault is locked. Pure functions.
"""
import os
from typing import Any, Dict, Tuple

from domain.exceptions import PermissionDeniedError, ValidationFailedError, VaultLockedError

EXCEL_EXTENSIONS = (".xlsx", ".xlsm", ".xls")
BIFF8_MAGIC = bytes.fromhex("d0cf11e0a1b11ae1")   # legacy .xls container
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
XLS_MIME = "application/vnd.ms-excel"
VAULT_LOCKED_PREFIX = "VAULT_LOCKED: Brankas data pribadi Anda sedang terkunci."


def validate_excel_filename(filename: str) -> None:
    if not (filename or "").lower().endswith(EXCEL_EXTENSIONS):
        raise ValidationFailedError("Hanya berkas formulir Excel (.xls / .xlsx / .xlsm) yang didukung.")


def sanitize_upload_name(filename: str) -> str:
    """OWASP A01: keep only the base name and a conservative character set."""
    base = os.path.basename(filename or "form.xlsx").replace(" ", "_")
    return "".join(c for c in base if c.isalnum() or c in "._-")


def excel_output_name(timestamp: str, safe_name: str, is_biff8: bool) -> str:
    stem, ext = os.path.splitext(safe_name)
    out_ext = ".xls" if is_biff8 else (".xlsm" if ext.lower() == ".xlsm" else ".xlsx")
    return f"Terisi_{timestamp}_{stem}{out_ext}"


def ensure_vault_unlocked(profile: Dict[str, Any], action: str) -> None:
    if profile.get("vault_security", {}).get("locked"):
        raise VaultLockedError(f"{VAULT_LOCKED_PREFIX} Masukkan Kode Keamanan / PIN untuk men-decode data sebelum {action}.")


def validate_download_name(filename: str) -> str:
    """OWASP A01: reject anything that is not a bare file name."""
    safe = os.path.basename(filename)
    if not safe or safe != filename or ".." in filename or "/" in filename or "\\" in filename:
        raise ValidationFailedError("Nama berkas tidak valid.")
    return safe


def ensure_can_download(owner_user_id: str, user_id: str, is_admin: bool) -> None:
    """OWASP API1 (BOLA): a file may be downloaded by its owner or an admin only."""
    if not is_admin and (not owner_user_id or owner_user_id != user_id):
        raise PermissionDeniedError("Akses ditolak: Anda tidak memiliki izin untuk mengunduh berkas ini.")


def download_media(safe_name: str, is_biff8: bool) -> Tuple[str, str]:
    """(download name, media type) for a generated spreadsheet or PDF."""
    if safe_name.lower().endswith(".pdf"):
        return safe_name, "application/pdf"
    name = (safe_name[:-5] + ".xls") if (is_biff8 and safe_name.lower().endswith(".xlsx")) else safe_name
    media = XLS_MIME if (is_biff8 or name.lower().endswith(".xls")) else XLSX_MIME
    return name, media


def ats_pdf_name(person_name: str, timestamp: str) -> str:
    label = "".join(c if c.isalnum() else "_" for c in (person_name or "Kandidat")).strip("_") or "Kandidat"
    return f"CV_ATS_{label}_{timestamp}.pdf"
