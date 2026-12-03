"""Regression tests for the hardening review: vault safety, zip bombs, crafted Excel files, trial lock.

Each test reproduces a defect that was found in review and fixed (see .kiro/specs/bugfix-*)."""
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
import textwrap
import zipfile

import openpyxl
import pytest

from core.cv_parser import extract_text_from_cv_bytes
from core.excel_filler import _guard_xlsx_archive
from domain.exceptions import VaultLockedError, WrongVaultPinError
from domain.profile import merge_imported_cv
from infrastructure.profile_vault import VaultedProfileStore
from infrastructure.repositories.profiles import ProfileRepository
from tests.unit.xls_builder import build, rec

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ---- vault: an in-memory table behind the real repository and store ----------------------------
class _Cur:
    def __init__(self, table):
        self.t, self.r = table, None

    def execute(self, sql, params=()):
        if sql.strip().upper().startswith("SELECT"):
            self.r = self.t.get(params[0])
        else:
            cols = ("id, full_name, first_name, last_name, headline, email, phone, city, country, about, expected_salary, "
                    "education_json, experiences_json, skills_json, target_keywords_json, personal_info_json, created_at, updated_at").split(", ")
            self.t[params[0]] = dict(zip(cols, params))

    def fetchone(self):
        return self.r


class _Conn:
    def __init__(self, table):
        self.t = table

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def cursor(self):
        return _Cur(self.t)


class _Db:
    def __init__(self):
        self.t = {}

    def get_conn(self):
        return _Conn(self.t)


@pytest.fixture()
def vault(tmp_path):
    db = _Db()
    store = VaultedProfileStore(ProfileRepository(db), {}, str(tmp_path / "p.json"), str(tmp_path / "c.json"))
    return db, store, {"id": "u1", "full_name": "Budi Santoso"}


def _filled(store, user, pin="1234"):
    store.get(user=user)
    store.save({"personal_info": {"full_name": "Budi Santoso", "nik": "3171234567890001", "bank_account": "1234567890"},
                "education": [{"school": "UI"}], "experiences": [{"title": "Dev"}]}, user=user, vault_key=pin)


def test_a_wrong_pin_cannot_rekey_and_destroy_the_vault(vault):
    _db, store, user = vault
    _filled(store, user)
    view = store.get(user=user, vault_key="9999")
    merged, _ = merge_imported_cv(view, {"personal_info": {"email": "b@x.com"}, "skills": ["SQL"]})
    with pytest.raises(WrongVaultPinError):
        store.save(merged, user=user, vault_key="9999")
    assert store.get(user=user, vault_key="1234")["personal_info"]["nik"] == "3171234567890001"


def test_saving_the_locked_view_keeps_education_and_experience(vault):
    db, store, user = vault
    _filled(store, user)
    store.save(store.get(user=user, vault_key=""), user=user, vault_key="")
    assert json.loads(db.t["u1"]["education_json"]) == [{"school": "UI"}]
    assert json.loads(db.t["u1"]["experiences_json"]) == [{"title": "Dev"}]


def test_a_user_without_a_vault_does_not_lose_their_lists_on_save(vault):
    db, store, user = vault
    store.get(user=user)
    store.save({"personal_info": {"full_name": "Budi"}, "education": [{"school": "UI"}], "experiences": [{"title": "Dev"}]}, user=user)
    store.save(store.get(user=user), user=user)
    assert json.loads(db.t["u1"]["education_json"]) == [{"school": "UI"}]


def test_new_personal_data_typed_while_locked_is_refused_not_stored_in_plaintext(vault):
    db, store, user = vault
    _filled(store, user)
    locked = store.get(user=user, vault_key="")
    locked["personal_info"]["npwp"] = "09.254.294.3-407.000"
    with pytest.raises(VaultLockedError):
        store.save(locked, user=user, vault_key="")
    assert "09.254.294" not in db.t["u1"]["personal_info_json"]


# ---- DOCX zip bomb -------------------------------------------------------------------------------
def test_docx_zip_bomb_is_refused_before_it_is_inflated():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("word/document.xml", b"<w:document>" + b"a" * (16 * 1024 * 1024) + b"</w:document>")
    assert len(buf.getvalue()) < 100_000          # tiny on disk, 16 MB inflated
    with pytest.raises(ValueError, match="terlalu besar"):
        extract_text_from_cv_bytes(buf.getvalue(), "cv.docx")


# ---- Excel files that used to exhaust memory or hang the server ---------------------------------
def test_xlsx_with_a_gigantic_merged_range_is_rejected(tmp_path):
    base = tmp_path / "base.xlsx"
    wb = openpyxl.Workbook(); wb.active["A1"] = "Nama Lengkap"; wb.save(base)
    bomb = tmp_path / "bomb.xlsx"
    with zipfile.ZipFile(base) as zin, zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "xl/worksheets/sheet1.xml":
                data = data.replace(b"</sheetData>", b'</sheetData><mergeCells count="1"><mergeCell ref="B2:J100000"/></mergeCells>')
            zout.writestr(item, data)
    with pytest.raises(ValueError, match="gabungan"):
        _guard_xlsx_archive(str(bomb))


def _run_xls_loader(xls_bytes: bytes) -> subprocess.CompletedProcess:
    """Run the loader in a child process with a timeout: a regression must fail the test, not hang the suite."""
    with tempfile.NamedTemporaryFile(suffix=".xls", delete=False) as fh:
        fh.write(xls_bytes)
    code = f"from core.excel_filler import load_biff8_xls_as_openpyxl as l; l({fh.name!r}); print('returned')"
    try:
        return subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=10,
                              env={**os.environ, "PYTHONPATH": ROOT})
    finally:
        os.unlink(fh.name)


def _bof():
    return rec(0x0809, struct.pack("<HH", 0x0600, 0x0005) + bytes(12))


def test_xls_with_a_lone_trailing_utf16_byte_does_not_loop_forever():
    sst = rec(0x00FC, struct.pack("<II", 1, 1) + struct.pack("<H", 5) + b"\x01" + b"A")
    done = _run_xls_loader(build(_bof() + sst + rec(0x000A, b"")))   # TimeoutExpired here means the hang is back
    assert done.returncode in (0, 1)


def test_xls_with_a_cyclic_difat_chain_is_rejected_not_looped():
    done = _run_xls_loader(build(_bof() + rec(0x000A, b""), difat_loop=True))
    assert done.returncode == 1 and "DIFAT" in done.stderr
