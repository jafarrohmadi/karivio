from datetime import datetime

import pytest

from application.usecases.profile.import_cv import ImportCv, ImportCvCommand
from application.usecases.profile.profile import (
    DescribeActiveProfile,
    GetAiSettings,
    LockVault,
    SaveProfile,
    UnlockVault,
)
from domain.exceptions import ValidationFailedError, VaultLockedError, WrongVaultPinError
from domain.profile import (
    MAX_CV_BYTES,
    describe_profile,
    merge_imported_cv,
    profile_view,
    safe_file_label,
    validate_cv_text,
    validate_cv_upload,
)
from domain.vault import validate_pin
from tests.unit.auth.fakes import FakeActivity

USER = {"id": "u1", "full_name": "Budi", "tier": "PRO"}


# ---- fakes -------------------------------------------------------------------------------------

class FakeStore:
    def __init__(self, profile=None, encrypted=False):
        self.profile, self.encrypted, self.saved, self.gets = profile or {"personal_info": {"full_name": "Budi"}}, encrypted, [], []

    def get(self, user=None, vault_key=None, _allow_unencrypted_init=False):
        self.gets.append((vault_key, _allow_unencrypted_init))
        return dict(self.profile, vault_security={"enabled": self.encrypted})

    def save(self, data, user=None, vault_key=None):
        self.saved.append((data, vault_key))

    def is_encrypted(self, record):
        return self.encrypted and bool(record)


class FakeKeyring:
    def __init__(self):
        self.keys = {}

    def get(self, uid):
        return self.keys.get(uid)

    def set(self, uid, pin):
        self.keys[uid] = pin

    def pop(self, uid):
        self.keys.pop(uid, None)


class FakeConfig:
    def __init__(self, cfg=None):
        self.cfg, self.saved = cfg or {}, []

    def load(self):
        return dict(self.cfg)

    def save(self, cfg):
        self.saved.append(cfg)


class FakeRecords:
    def __init__(self, record=None):
        self.record = record

    def find(self, uid):
        return self.record


class FakeCrypto:
    def __init__(self, correct_pin="1234"):
        self.pin = correct_pin

    def decrypt(self, payload, pin):
        return "{}" if pin == self.pin else None


# ---- domain ------------------------------------------------------------------------------------

def test_profile_view_exposes_search_settings_and_experience_years():
    view = profile_view({"personal_info": {"city": "Solo"}, "experiences": [1, 2, 3], "target_keywords": ["finance"]})
    assert view["search_settings"]["location"] == "Solo" and view["search_settings"]["keywords"] == ["finance"]
    assert view["answers_mapping"]["experience_years"] == "6" and view["expected_salary"] == "8000000"


def test_experience_years_is_at_least_one():
    assert profile_view({})["answers_mapping"]["experience_years"] == "1"


@pytest.mark.parametrize("name,size,error", [("cv.txt", 10, "Format file"), ("cv", 10, "Format file"), ("cv.pdf", 0, "kosong"),
                                             ("cv.pdf", MAX_CV_BYTES + 1, "5 MB")])
def test_cv_upload_validation(name, size, error):
    with pytest.raises(ValidationFailedError, match=error):
        validate_cv_upload(name, size)


def test_cv_upload_accepts_pdf_and_docx_case_insensitively():
    assert validate_cv_upload("My CV.DOCX", 100).extension == "docx"
    assert validate_cv_upload("", 100).filename == "cv.pdf"


def test_unreadable_cv_text_is_rejected():
    for text in ("", "   ", "too short"):
        with pytest.raises(ValidationFailedError, match="tidak terbaca"):
            validate_cv_text(text)
    validate_cv_text("x" * 40)


def test_merge_overlays_parsed_values_but_keeps_existing_ones_when_parser_is_empty():
    existing = {"personal_info": {"full_name": "Budi", "phone": "0812", "city": "Solo"}, "skills": ["Excel"], "education": [{"s": 1}]}
    parsed = {"personal_info": {"city": " Bandung ", "email": "b@x.id", "about": "Ringkas", "phone": ""}, "skills": ["Tax"], "experiences": []}
    merged, filled = merge_imported_cv(existing, parsed)
    assert merged["personal_info"] == {"full_name": "Budi", "phone": "0812", "city": "Bandung", "email": "b@x.id", "about": "Ringkas"}
    assert (merged["city"], merged["summary"], merged["skills"], merged["education"]) == ("Bandung", "Ringkas", ["Tax"], [{"s": 1}])
    assert "experiences" not in merged and filled == 3
    assert existing["skills"] == ["Excel"]            # input is not mutated


def test_safe_file_label():
    assert safe_file_label("Budi S. / Santoso") == "Budi_S____Santoso"
    assert safe_file_label("///") == "Kandidat" and safe_file_label("") == "Kandidat"


def test_describe_profile_name_fallbacks():
    assert describe_profile({"personal_info": {"first_name": "A", "last_name": "B"}}, "Akun")[0] == "A B"
    assert describe_profile({"personal_info": {"first_name": "A", "last_name": "B"}}, "Akun", combine_first_last=False)[0] == "Akun"
    assert describe_profile({}, "Akun") == ("Akun", "Profesional")


def test_pin_must_have_four_characters_after_trimming():
    assert validate_pin("  1234 ") == "1234"
    for bad in ("", "123", "   12  ", None):
        with pytest.raises(ValidationFailedError):
            validate_pin(bad)


# ---- save / vault ------------------------------------------------------------------------------

def test_save_profile_remembers_the_pin_and_reports_vault_state():
    store, keys, act = FakeStore(), FakeKeyring(), FakeActivity()
    uc = SaveProfile(store, keys, FakeConfig(), act)
    assert uc.execute(USER, {"vault_key": " 1234 ", "profile": {"personal_info": {"full_name": "Budi S"}}}, None) is True
    assert keys.keys == {"u1": "1234"} and store.saved[0][1] == "1234"  # same PIN the keyring keeps
    assert act.events[0][1] == "PROFILE_UPDATE" and "Budi S" in act.events[0][2] and act.events[0][3] == "u1"


def test_save_profile_falls_back_to_the_header_pin_and_copies_the_blacklist():
    store, keys = FakeStore(), FakeKeyring()
    payload = {"personal_info": {"city": "Solo"}, "search_settings": {"blacklist_keywords": ["magang"]}}
    assert SaveProfile(store, keys, FakeConfig(), FakeActivity()).execute(USER, payload, "9999") is True
    assert store.saved[0][0]["blacklist_keywords"] == ["magang"] and keys.keys["u1"] == "9999"


def test_save_without_any_pin_reports_no_vault():
    assert SaveProfile(FakeStore(), FakeKeyring(), FakeConfig(), FakeActivity()).execute(USER, {"personal_info": {}}, None) is False


def test_only_demo_accounts_write_settings_to_the_config_file():
    cfg = FakeConfig({"x": 1})
    uc = SaveProfile(FakeStore(), FakeKeyring(), cfg, FakeActivity())
    uc.execute(USER, {"personal_info": {}, "search_settings": {"a": 1}}, None)
    assert cfg.saved == []
    uc.execute({"id": "usr_demo"}, {"personal_info": {}, "search_settings": {"a": 1}, "answers_mapping": {"b": 2}}, None)
    assert cfg.saved == [{"x": 1, "search_settings": {"a": 1}, "answers_mapping": {"b": 2}}]


def make_unlock(encrypted, pin="1234", record=None):
    store, keys, act = FakeStore(encrypted=encrypted), FakeKeyring(), FakeActivity()
    uc = UnlockVault(store, keys, FakeRecords(record if record is not None else {"phone": "ENCv1$x", "personal_info_extra": {"_vault_blob": "ENCv1$b"}}),
                     FakeCrypto(pin), act)
    return uc, store, keys, act


def test_unlock_with_the_right_pin_keeps_the_key_in_memory_and_logs():
    uc, store, keys, act = make_unlock(encrypted=True)
    opened = uc.execute(USER, "1234")
    assert opened.created is False and keys.keys == {"u1": "1234"} and act.events[0][1] == "VAULT_DECODED"


def test_unlock_with_a_wrong_pin_changes_nothing():
    uc, store, keys, act = make_unlock(encrypted=True)
    with pytest.raises(WrongVaultPinError):
        uc.execute(USER, "0000")
    assert keys.keys == {} and act.events == [] and store.saved == []


def test_first_pin_migrates_the_plaintext_profile_into_the_vault():
    uc, store, keys, act = make_unlock(encrypted=False)
    opened = uc.execute(USER, "4321")
    assert opened.created is True and keys.keys == {"u1": "4321"}
    assert store.saved[0][1] == "4321" and (None, True) in store.gets          # legacy read, then save with the PIN
    assert act.events[0][1] == "VAULT_ENABLED"


def test_short_pin_is_rejected_before_anything_is_read():
    uc, store, keys, _ = make_unlock(encrypted=True)
    with pytest.raises(ValidationFailedError):
        uc.execute(USER, "12")
    assert store.gets == [] and keys.keys == {}


def test_lock_drops_the_key_and_returns_the_masked_profile():
    store, keys = FakeStore(), FakeKeyring()
    keys.set("u1", "1234")
    LockVault(store, keys).execute(USER)
    assert keys.keys == {} and store.gets == [("", False)]


def test_active_profile_uses_the_account_name_as_fallback():
    assert DescribeActiveProfile(FakeStore({"personal_info": {}})).execute(USER) == {"id": "u1", "name": "Budi", "role": "Profesional"}


def test_ai_settings_reports_whether_a_usable_key_exists():
    env = {"GEMINI_MODEL": "m1"}.get
    no_key = GetAiSettings(FakeConfig(), env=lambda k, d="": env(k, d)).execute()
    assert (no_key["has_gemini_key"], no_key["model"]) == (False, "local-qa-engine")
    short = GetAiSettings(FakeConfig({"ai_settings": {"gemini_api_key": "short"}}), env=lambda k, d="": env(k, d)).execute()
    assert short["has_gemini_key"] is False
    ok = GetAiSettings(FakeConfig({"ai_settings": {"gemini_api_key": "a-long-enough-key"}}), env=lambda k, d="": env(k, d)).execute()
    assert (ok["has_gemini_key"], ok["model"]) == (True, "m1")


# ---- import CV ---------------------------------------------------------------------------------

class FakeDocuments:
    def __init__(self, text="Nama: Budi Santoso, pengalaman finance " * 3, parsed=None, extract_error=None):
        self.text, self.extract_error = text, extract_error
        self.parsed = parsed or {"personal_info": {"full_name": "Budi Santoso", "city": "Solo"}, "skills": ["Excel"], "experiences": [{"t": 1}], "education": []}
        self.parse_calls = []

    def extract_text(self, raw, filename):
        if self.extract_error:
            raise self.extract_error
        return self.text

    def parse(self, raw_text, api_key, user_id, tier):
        self.parse_calls.append((api_key, user_id, tier))
        return self.parsed


class FakePdf:
    def __init__(self, fail=False):
        self.fail, self.rendered = fail, []

    def render(self, profile, output_path):
        if self.fail:
            raise RuntimeError("chromium missing")
        self.rendered.append(output_path)


class FakeFiles:
    def __init__(self, record_fails=False):
        self.written, self.records, self.record_fails = {}, [], record_fails

    def path_for(self, name):
        return f"/out/{name}"

    def write(self, name, content):
        self.written[name] = content
        return self.path_for(name)

    def record(self, uid, original, output, path, matched):
        if self.record_fails:
            raise RuntimeError("db down")
        self.records.append((uid, original, output, matched))


def make_import(documents=None, pdf=None, files=None, store=None):
    parts = dict(store=store or FakeStore(), documents=documents or FakeDocuments(), pdf=pdf or FakePdf(), files=files or FakeFiles(), act=FakeActivity())
    uc = ImportCv(parts["store"], parts["documents"], parts["pdf"], parts["files"], parts["act"], now=lambda: datetime(2030, 1, 2, 3, 4, 5))
    return uc, parts


def cv(**kw):
    base = dict(user=USER, tier="PRO", can_use_ai=True, gemini_api_key="KEY", vault_key="1234", filename="cv.pdf", content=b"%PDF data")
    return ImportCvCommand(**{**base, **kw})


def test_import_fills_the_profile_renders_an_ats_pdf_and_logs():
    uc, p = make_import()
    res = uc.execute(cv())
    merged, pin = p["store"].saved[0]
    assert pin == "1234" and merged["personal_info"]["city"] == "Solo" and merged["skills"] == ["Excel"]
    assert res.ats_pdf_filename == "CV_ATS_Karivio_Budi_Santoso_20300102_030405.pdf"
    assert res.ats_pdf_url == f"/api/forms/download/{res.ats_pdf_filename}" and res.saved_pdf_filename == res.ats_pdf_filename
    assert res.counts == {"personal_fields": 2, "experiences": 1, "education": 0, "skills": 1}
    assert p["files"].records[0][1] == "CV_ATS_From_cv.pdf" and p["act"].events[0][1] == "CV_IMPORT"


def test_import_passes_the_ai_key_only_to_plans_that_include_ai():
    uc, p = make_import()
    uc.execute(cv(can_use_ai=False))
    assert p["documents"].parse_calls[0][0] == ""
    uc.execute(cv())
    assert p["documents"].parse_calls[1][0] == "KEY"


def test_import_requires_the_vault_pin_before_storing_personal_data():
    uc, p = make_import()
    with pytest.raises(VaultLockedError, match="Brankas Data Pribadi"):
        uc.execute(cv(vault_key=None))
    assert p["store"].saved == [] and p["files"].records == []


def test_when_rendering_fails_the_uploaded_pdf_becomes_the_active_cv():
    uc, p = make_import(pdf=FakePdf(fail=True))
    res = uc.execute(cv())
    assert res.ats_pdf_filename == "" and res.saved_pdf_filename == "CV_Upload_Budi_Santoso_20300102_030405.pdf"
    assert p["files"].written[res.saved_pdf_filename] == b"%PDF data" and res.ats_pdf_url.endswith(res.saved_pdf_filename)


def test_a_failed_render_of_a_docx_leaves_no_pdf_but_still_saves_the_profile():
    uc, p = make_import(pdf=FakePdf(fail=True))
    res = uc.execute(cv(filename="cv.docx"))
    assert res.saved_pdf_filename == "" and res.ats_pdf_url == "" and len(p["store"].saved) == 1


def test_a_logging_failure_does_not_lose_the_uploaded_cv():
    uc, p = make_import(pdf=FakePdf(fail=True), files=FakeFiles(record_fails=True))
    res = uc.execute(cv())
    assert res.saved_pdf_filename and res.ats_pdf_url == ""


@pytest.mark.parametrize("kw,error", [
    (dict(filename="cv.exe"), "Format file"), (dict(content=b""), "kosong"),
])
def test_import_rejects_bad_uploads_before_reading_them(kw, error):
    uc, p = make_import()
    with pytest.raises(ValidationFailedError, match=error):
        uc.execute(cv(**kw))
    assert p["documents"].parse_calls == []


def test_import_reports_unreadable_documents():
    with pytest.raises(ValidationFailedError, match="password"):
        make_import(documents=FakeDocuments(extract_error=ValueError("PDF dilindungi password")))[0].execute(cv())
    with pytest.raises(ValidationFailedError, match="Gagal membaca"):
        make_import(documents=FakeDocuments(extract_error=RuntimeError("boom")))[0].execute(cv())
    with pytest.raises(ValidationFailedError, match="tidak terbaca"):
        make_import(documents=FakeDocuments(text="  "))[0].execute(cv())
