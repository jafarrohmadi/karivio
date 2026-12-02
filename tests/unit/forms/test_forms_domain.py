import pytest

from domain.exceptions import PermissionDeniedError, ValidationFailedError, VaultLockedError
from domain.forms import (
    BIFF8_MAGIC,
    XLS_MIME,
    XLSX_MIME,
    ats_pdf_name,
    download_media,
    ensure_can_download,
    ensure_vault_unlocked,
    excel_output_name,
    sanitize_upload_name,
    validate_download_name,
    validate_excel_filename,
)
from domain.jobs import applied_markers, compute_match, discovery_query, quick_copy


@pytest.mark.parametrize("name", ["form.xlsx", "FORM.XLSM", "old.xls"])
def test_excel_extensions_are_accepted_case_insensitively(name):
    validate_excel_filename(name)


@pytest.mark.parametrize("name", ["form.csv", "form.xlsx.exe", "", None, "xlsx"])
def test_other_files_are_rejected(name):
    with pytest.raises(ValidationFailedError):
        validate_excel_filename(name)


def test_upload_names_are_reduced_to_a_safe_base_name():
    assert sanitize_upload_name("../../etc/passwd.xlsx") == "passwd.xlsx"
    assert sanitize_upload_name("Form Biodata (1).xlsx") == "Form_Biodata_1.xlsx"
    assert sanitize_upload_name("") == "form.xlsx" and sanitize_upload_name(None) == "form.xlsx"


def test_output_name_follows_the_real_file_format_not_the_extension():
    assert excel_output_name("20300101_101010", "form.xlsx", False) == "Terisi_20300101_101010_form.xlsx"
    assert excel_output_name("t", "form.xlsm", False) == "Terisi_t_form.xlsm"
    assert excel_output_name("t", "form.xlsx", True) == "Terisi_t_form.xls"


def test_vault_guard_refuses_to_put_masked_data_into_documents():
    ensure_vault_unlocked({"vault_security": {"locked": False}}, "mengisi formulir Excel")
    ensure_vault_unlocked({}, "mengisi formulir Excel")
    with pytest.raises(VaultLockedError, match="VAULT_LOCKED.*sebelum mengisi formulir Excel"):
        ensure_vault_unlocked({"vault_security": {"locked": True}}, "mengisi formulir Excel")


@pytest.mark.parametrize("name", ["../x.pdf", "a/b.pdf", "a\\b.pdf", "..", "", "a..b/c"])
def test_download_names_must_be_bare_file_names(name):
    with pytest.raises(ValidationFailedError):
        validate_download_name(name)


def test_download_name_passes_through_when_safe():
    assert validate_download_name("CV_ATS_Budi_2030.pdf") == "CV_ATS_Budi_2030.pdf"


def test_only_the_owner_or_an_admin_can_download():
    ensure_can_download("u1", "u1", False)
    ensure_can_download("u1", "admin", True)
    ensure_can_download(None, "admin", True)
    for owner, user in (("u1", "u2"), (None, "u2"), ("", "u2")):
        with pytest.raises(PermissionDeniedError):
            ensure_can_download(owner, user, False)


def test_download_media_types():
    assert download_media("cv.pdf", False) == ("cv.pdf", "application/pdf")
    assert download_media("form.xlsx", False) == ("form.xlsx", XLSX_MIME)
    assert download_media("form.xlsx", True) == ("form.xls", XLS_MIME)       # legacy BIFF8 saved under an .xlsx name
    assert download_media("form.xls", False) == ("form.xls", XLS_MIME)


def test_pdf_names_use_a_safe_person_label():
    assert ats_pdf_name("Budi S/antoso", "20300101_000000") == "CV_ATS_Budi_S_antoso_20300101_000000.pdf"
    assert ats_pdf_name("", "t") == "CV_ATS_Kandidat_t.pdf" and BIFF8_MAGIC.hex() == "d0cf11e0a1b11ae1"


# ---- job match and discovery -------------------------------------------------------------------

def test_match_score_scales_with_keyword_coverage():
    corpus = "excel tax sap"
    full = compute_match(["excel", "tax"], corpus, "Staff", str.upper)
    none = compute_match(["python", "go"], corpus, "Staff", str.upper)
    half = compute_match(["excel", "go"], corpus, "Staff", str.upper)
    assert full["score"] == 98 and full["label"] == "Sangat Cocok" and full["matched"] == ["EXCEL", "TAX"]
    assert none["score"] == 42 and none["label"] == "Perlu Penyesuaian" and none["missing"] == ["PYTHON", "GO"]
    assert none["score"] < half["score"] < full["score"] and half["total_keywords"] == 2


def test_match_falls_back_to_the_job_title_without_keywords():
    assert compute_match([], "finance staff", "Finance Staff", str)["score"] == 90
    assert compute_match([], "x", "Driver Truck", str)["score"] == 55


def test_match_lists_are_capped():
    kws = [f"k{i}" for i in range(30)]
    out = compute_match(kws, " ".join(kws[:15]), "t", str)
    assert len(out["matched"]) == 10 and len(out["missing"]) == 8


def test_discovery_query_fills_gaps_from_the_profile():
    personal = {"headline": "Tax Specialist | Jakarta", "city": "Bandung"}
    q = discovery_query({"expected_salary": "Rp 8.500.000"}, personal, "", "", 0, 0)
    assert (q.keyword, q.location, q.limit, q.min_salary) == ("Tax Specialist", "Bandung", 12, 8_500_000)


def test_discovery_query_respects_explicit_values_and_clamps_the_limit():
    q = discovery_query({}, {}, " Audit ", " Solo ", 99, 5_000_000)
    assert (q.keyword, q.location, q.limit, q.min_salary) == ("Audit", "Solo", 20, 5_000_000)
    assert discovery_query({}, {}, "", "", 1, 0).limit == 4
    q2 = discovery_query({}, {}, "", "", 5, 0)
    assert (q2.keyword, q2.location, q2.min_salary) == ("Finance Accounting", "Jakarta", 0)


def test_applied_markers_ignore_non_dicts_and_strip_the_js_prefix():
    ids, pairs = applied_markers([{"job_id": "js_123", "title": "A", "company": "B"}, "junk", {"job_id": None}])
    assert ids == {"123", ""} and ("a", "b") in pairs


def test_quick_copy_defaults():
    out = quick_copy({}, {}, "Budi", "Finance", "Solo")
    assert out["full_name"] == "Budi" and out["city"] == "Solo" and out["headline"] == "Finance"
    assert out["expected_salary"] == "Sesuai standar perusahaan" and "Finance" in out["summary"]
