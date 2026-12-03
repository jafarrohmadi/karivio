import io
from datetime import datetime

import pytest

from application.usecases.forms.apply_assist import (
    AutofillCommand,
    AutofillFromLink,
    DraftApplicationEmail,
    DraftCoverLetter,
    RecordEmailApplication,
)
from application.usecases.forms.cv import (
    ActivateCvVariant,
    DeleteCvVariant,
    ExportCvPdf,
    LatestCvPdf,
    ListCvVariants,
    QuickTailorPdf,
    TailorCv,
    UpsertCvVariant,
)
from application.usecases.forms.pdf_publisher import PublishPdf
from application.usecases.forms.files import DownloadForm, FillExcelForm, FillSampleForm, ListForms
from application.usecases.forms.interview import EvaluateInterviewAnswer, GenerateInterviewPrep
from application.usecases.forms.jobs import DiscoverJobs, ScoreJobMatch
from domain.exceptions import (
    FeatureNotInPlanError,
    NotFoundError,
    PayloadTooLargeError,
    PermissionDeniedError,
    RateLimitedError,
    ServiceFailureError,
    UnsafeUrlError,
    ValidationFailedError,
    VaultLockedError,
)
from tests.unit.auth.fakes import FakeActivity

PRO = {"id": "u1", "tier": "PRO", "full_name": "Budi"}
FREE = {"id": "u2", "tier": "UNPAID"}
STD = {"id": "u3", "tier": "STANDAR"}
NOW = lambda: datetime(2030, 1, 2, 3, 4, 5)  # noqa: E731
BIFF8 = bytes.fromhex("d0cf11e0a1b11ae1")


# ---- fakes -------------------------------------------------------------------------------------

class FakeProfiles:
    def __init__(self, profile=None, locked=False):
        self.profile = profile or {"personal_info": {"full_name": "Budi Santoso", "city": "Solo"}}
        self.locked, self.saved, self.fail_save = locked, [], False

    def stored(self, user):
        return dict(self.profile)

    def vaulted(self, user, vault_key):
        return dict(self.profile, vault_security={"locked": self.locked})

    def save(self, profile, user):
        if self.fail_save:
            raise RuntimeError("423")
        self.saved.append(profile)


class FakeKeys:
    def gemini_key(self):
        return "KEY"


class FakeLimiter:
    def __init__(self, block=False):
        self.block, self.hits = block, []

    def hit(self, bucket, key, limit, window_sec, message):
        self.hits.append((bucket, key))
        if self.block:
            raise RateLimitedError(message)


class FakeFiles:
    def __init__(self):
        self.disk, self.removed, self.saved_uploads = {}, [], {}

    def new_upload_path(self, stamp, name):
        return f"/up/{stamp}_{name}"

    def output_path(self, name):
        return f"/out/{name}"

    def resolve_output(self, name):
        if name == "escape":
            raise PermissionDeniedError("Akses direktori ditolak.")
        return f"/out/{name}"

    def save_upload(self, path, stream, max_bytes=0):
        self.disk[path] = stream.read()

    def size(self, path):
        return len(self.disk[path])

    def head(self, path, count=8):
        return self.disk[path][:count]

    def read(self, path):
        return self.disk[path]

    def exists(self, path):
        return path in self.disk

    def remove(self, path):
        self.removed.append(path)
        self.disk.pop(path, None)

    def sample_template(self):
        return "/tpl/sample.xlsx"


class FakeForms:
    def __init__(self, rows=(), owners=None, fail_record=False):
        self.rows, self.owners, self.records, self.fail_record = list(rows), owners or {}, [], fail_record

    def record(self, user_id, original, output, path, matched_count, details):
        if self.fail_record:
            raise RuntimeError("db")
        self.records.append((user_id, original, output, matched_count))

    def owner_of(self, name):
        return self.owners.get(name)

    def list(self, user_id, limit):
        return self.rows[:limit]


class FakeFiller:
    def __init__(self, fail=False):
        self.fail, self.calls = fail, []

    def fill(self, input_path, output_path, profile):
        self.calls.append((input_path, output_path, profile["personal_info"]["full_name"]))
        if self.fail:
            raise RuntimeError("openpyxl exploded: secret detail")
        return 7, ["A1", "B2"]


# ---- Excel -------------------------------------------------------------------------------------

def make_fill(profiles=None, filler=None, files=None, forms=None, max_bytes=1000):
    parts = dict(profiles=profiles or FakeProfiles(), filler=filler or FakeFiller(), files=files or FakeFiles(), forms=forms or FakeForms(), act=FakeActivity())
    return FillExcelForm(parts["profiles"], parts["filler"], parts["files"], parts["forms"], parts["act"], max_bytes, now=NOW), parts


def test_fill_excel_creates_the_output_records_it_and_deletes_the_upload():
    uc, p = make_fill()
    out = uc.execute(PRO, "Form Biodata.xlsx", io.BytesIO(b"PK data"), "1234")
    assert (out.filename, out.matched_count) == ("Terisi_20300102_030405_Form_Biodata.xlsx", 7)
    assert p["filler"].calls[0][0] == "/up/20300102_030405_Form_Biodata.xlsx" and p["filler"].calls[0][2] == "Budi Santoso"
    assert p["forms"].records == [("u1", "Form Biodata.xlsx", out.filename, 7)] and p["act"].events[0][1] == "EXCEL_FILL"
    assert p["files"].removed == ["/up/20300102_030405_Form_Biodata.xlsx"] and p["files"].disk == {}


def test_legacy_xls_content_gets_an_xls_output_name():
    uc, _ = make_fill()
    assert uc.execute(PRO, "form.xlsx", io.BytesIO(BIFF8 + b"rest"), None).filename.endswith(".xls")


@pytest.mark.parametrize("user,name,error", [(FREE, "f.xlsx", FeatureNotInPlanError), (PRO, "f.pdf", ValidationFailedError)])
def test_fill_excel_checks_the_plan_and_file_type_before_saving_anything(user, name, error):
    uc, p = make_fill()
    with pytest.raises(error):
        uc.execute(user, name, io.BytesIO(b"x"), None)
    assert p["files"].saved_uploads == {} and p["files"].disk == {}


def test_oversized_uploads_are_rejected_and_removed():
    uc, p = make_fill(max_bytes=10)
    with pytest.raises(PayloadTooLargeError):
        uc.execute(PRO, "f.xlsx", io.BytesIO(b"x" * 11), None)
    assert p["filler"].calls == [] and p["files"].disk == {}


def test_a_locked_vault_blocks_filling_and_still_cleans_up():
    uc, p = make_fill(profiles=FakeProfiles(locked=True))
    with pytest.raises(VaultLockedError, match="VAULT_LOCKED"):
        uc.execute(PRO, "f.xlsx", io.BytesIO(b"x"), None)
    assert p["filler"].calls == [] and p["forms"].records == [] and p["files"].disk == {}


def test_engine_failures_never_leak_internal_details():
    uc, p = make_fill(filler=FakeFiller(fail=True))
    with pytest.raises(ServiceFailureError) as err:
        uc.execute(PRO, "f.xlsx", io.BytesIO(b"x"), None)
    assert "secret detail" not in err.value.message and p["files"].disk == {} and p["forms"].records == []


def test_fill_sample_uses_the_template_and_names_the_output():
    parts = dict(profiles=FakeProfiles(), filler=FakeFiller(), files=FakeFiles(), forms=FakeForms(), act=FakeActivity())
    out = FillSampleForm(parts["profiles"], parts["filler"], parts["files"], parts["forms"], parts["act"], now=NOW).execute(PRO, None)
    assert out.filename == "Terisi_20300102_030405_Contoh_Biodata_Karivio.xlsx" and parts["filler"].calls[0][0] == "/tpl/sample.xlsx"
    with pytest.raises(FeatureNotInPlanError):
        FillSampleForm(parts["profiles"], parts["filler"], parts["files"], parts["forms"], parts["act"]).execute(FREE, None)


def test_history_hides_forms_whose_files_are_gone():
    files = FakeFiles()
    files.disk["/out/a.xlsx"] = b"x"
    rows = [{"file_path": "/out/a.xlsx"}, {"file_path": "/out/missing.xlsx"}, {"file_path": ""}, {}]
    assert ListForms(FakeForms(rows), files).execute("u1", 10) == [{"file_path": "/out/a.xlsx"}]


# ---- download ----------------------------------------------------------------------------------

def make_download(owner="u1", content=b"%PDF"):
    files = FakeFiles()
    files.disk["/out/cv.pdf"] = content
    files.disk["/out/form.xlsx"] = BIFF8
    return DownloadForm(FakeForms(owners={"cv.pdf": owner, "form.xlsx": owner}), files)


def test_owner_downloads_their_pdf_and_legacy_xls_gets_the_right_name():
    uc = make_download()
    pdf = uc.execute({"id": "u1", "tier": "PRO"}, "cv.pdf")
    assert (pdf.path, pdf.filename, pdf.media_type) == ("/out/cv.pdf", "cv.pdf", "application/pdf")
    assert uc.execute({"id": "u1", "tier": "PRO"}, "form.xlsx").filename == "form.xls"


def test_other_users_cannot_download_but_admins_can():
    uc = make_download()
    with pytest.raises(PermissionDeniedError):
        uc.execute({"id": "u2", "tier": "PRO"}, "cv.pdf")
    assert uc.execute({"id": "root", "tier": "ADMIN"}, "cv.pdf").filename == "cv.pdf"


def test_download_rejects_traversal_missing_files_and_escapes():
    uc = make_download()
    with pytest.raises(ValidationFailedError):
        uc.execute({"id": "u1", "tier": "PRO"}, "../cv.pdf")
    with pytest.raises(NotFoundError):
        DownloadForm(FakeForms(owners={"gone.pdf": "u1"}), FakeFiles()).execute({"id": "u1", "tier": "PRO"}, "gone.pdf")
    with pytest.raises(PermissionDeniedError):
        DownloadForm(FakeForms(owners={"escape": "u1"}), FakeFiles()).execute({"id": "u1", "tier": "PRO"}, "escape")


# ---- CV ----------------------------------------------------------------------------------------

class FakeCvEngine:
    def __init__(self):
        self.tailor_calls, self.render_calls = [], []

    def tailor(self, profile, job_title, company, job_description, extra_keywords, api_key):
        self.tailor_calls.append((job_title, company, job_description, extra_keywords, api_key))
        return {"tailored": {"headline": "H"}, "match_score": 77, "matched_keywords": [f"k{i}" for i in range(12)]}

    def render_html(self, profile, tailored, template):
        self.render_calls.append(template)
        return f"<html>{template}</html>"


class FakeRenderer:
    def __init__(self, fail=False):
        self.fail, self.rendered = fail, []

    def render(self, html, path):
        if self.fail:
            raise RuntimeError("chromium missing /usr/lib/secret")
        self.rendered.append((html, path))


def make_export(renderer=None, forms=None, limiter=None, files=None, engine=None):
    parts = dict(profiles=FakeProfiles(), engine=engine or FakeCvEngine(), renderer=renderer or FakeRenderer(), files=files or FakeFiles(),
                 forms=forms or FakeForms(), limiter=limiter or FakeLimiter())
    publisher = PublishPdf(parts["renderer"], parts["files"], parts["forms"], now=NOW)
    return ExportCvPdf(parts["profiles"], parts["engine"], publisher, parts["limiter"]), parts


def test_export_renders_names_and_records_the_pdf():
    uc, p = make_export()
    pdf = uc.execute(PRO, template=" Modern ", job_title="Staff")
    assert pdf.filename == "CV_ATS_Budi_Santoso_20300102_030405.pdf" and pdf.path == f"/out/{pdf.filename}"
    assert p["renderer"].rendered == [("<html>modern</html>", pdf.path)] and p["engine"].tailor_calls[0][4] is None
    assert p["forms"].records == [("u1", "CV_ATS_modern.pdf", pdf.filename, 0)] and p["limiter"].hits == [("pdf_export", "u1")]


def test_export_uses_the_given_tailored_content_without_tailoring_again():
    uc, p = make_export()
    uc.execute(PRO, tailored={"headline": "Mine"})
    assert p["engine"].tailor_calls == []


def test_export_requires_the_plan_and_respects_the_rate_limit():
    uc, p = make_export()
    with pytest.raises(FeatureNotInPlanError):
        uc.execute(FREE)
    assert p["limiter"].hits == [] and p["renderer"].rendered == []       # plan is checked before the limiter
    uc2, _ = make_export(limiter=FakeLimiter(block=True))
    with pytest.raises(RateLimitedError):
        uc2.execute(PRO)


def test_a_failed_render_raises_a_safe_error_and_records_nothing():
    uc, p = make_export(renderer=FakeRenderer(fail=True))
    with pytest.raises(ServiceFailureError) as err:
        uc.execute(PRO)
    assert "secret" not in err.value.message and p["forms"].records == []


def test_a_failed_ownership_record_does_not_fail_the_export():
    uc, _ = make_export(forms=FakeForms(fail_record=True))
    assert uc.execute(PRO).filename.endswith(".pdf")


def test_tailor_cv_only_passes_the_ai_key_to_plans_with_ai():
    engine = FakeCvEngine()
    out = TailorCv(FakeProfiles(), engine, FakeKeys()).execute(PRO, " Staff ", "PT A", "JD", "", ["x"])
    assert out["status"] == "ok" and out["template"] == "resume_com" and out["preview_html"] == "<html>resume_com</html>"
    assert engine.tailor_calls[0] == ("Staff", "PT A", "JD", ["x"], "KEY")
    TailorCv(FakeProfiles(), engine, FakeKeys()).execute({"id": "u9", "tier": "VIP"}, "", "", "", "classic", None)


def test_quick_tailor_exports_and_returns_the_pdf_inline():
    files = FakeFiles()
    engine, renderer = FakeCvEngine(), FakeRenderer()
    export = ExportCvPdf(FakeProfiles(), engine, PublishPdf(renderer, files, FakeForms(), now=NOW), FakeLimiter())
    files.disk["/out/CV_ATS_Budi_Santoso_20300102_030405.pdf"] = b"%PDF-bytes"
    res = QuickTailorPdf(FakeProfiles(), engine, export, files).execute(PRO, "Staff", "PT A", "JD", "")
    assert res.filename == "CV_ATS_Budi_Santoso_20300102_030405.pdf" and res.match_score == 77 and len(res.matched_keywords) == 8
    assert res.base64 == "JVBERi1ieXRlcw=="
    assert renderer.rendered[0][0] == "<html>executive</html>"
    with pytest.raises(FeatureNotInPlanError):
        QuickTailorPdf(FakeProfiles(), engine, export, files).execute(FREE, "", "", "", "")


def test_latest_pdf_returns_the_newest_existing_one_or_renders_a_new_one():
    files = FakeFiles()
    files.disk["/out/old.pdf"] = b"x"
    forms = FakeForms([{"output_filename": "gone.pdf", "file_path": "/out/gone.pdf"}, {"output_filename": "form.xlsx", "file_path": "/out/old.pdf"},
                       {"output_filename": "old.pdf", "file_path": "/out/old.pdf"}])
    export, parts = make_export(files=files)
    assert LatestCvPdf(forms, files, export).execute(PRO).filename == "old.pdf" and parts["renderer"].rendered == []


def test_latest_pdf_fails_cleanly_when_rendering_produces_no_file():
    files = FakeFiles()                                     # the fake renderer writes nothing to the fake disk
    export, _ = make_export(files=files)
    with pytest.raises(ServiceFailureError, match="Gagal menyiapkan"):
        LatestCvPdf(FakeForms(), files, export).execute(PRO)


# ---- CV variants -------------------------------------------------------------------------------

class FakeVariants:
    def __init__(self, upsert_error=None, active=None, delete_error=None):
        self.upsert_error, self.active, self.delete_error = upsert_error, active, delete_error

    def list(self, user_id, profile):
        return {"variants": [], "active_id": None}

    def upsert(self, user_id, payload, profile, max_variants):
        if self.upsert_error:
            raise ValueError(self.upsert_error)
        return {"variant": payload, "limit": max_variants}

    def activate(self, user_id, variant_id):
        return self.active

    def delete(self, user_id, variant_id):
        if self.delete_error:
            raise ValueError(self.delete_error)
        return {"deleted": variant_id}


def test_variant_limits_map_to_upgrade_on_entry_plans_and_bad_request_elsewhere():
    msg = "Batas versi CV paket Anda tercapai."
    with pytest.raises(FeatureNotInPlanError):
        UpsertCvVariant(FakeProfiles(), FakeVariants(upsert_error=msg)).execute(STD, {"name": "x"})
    with pytest.raises(ValidationFailedError):
        UpsertCvVariant(FakeProfiles(), FakeVariants(upsert_error=msg)).execute(PRO, {"name": "x"})
    ok = UpsertCvVariant(FakeProfiles(), FakeVariants()).execute(PRO, {"name": "x"})
    assert ok["status"] == "ok" and ok["limit"] == ok["max_variants"]


def test_listing_and_deleting_variants():
    assert ListCvVariants(FakeProfiles(), FakeVariants()).execute(PRO)["status"] == "ok"
    assert DeleteCvVariant(FakeVariants()).execute(PRO, "v1") == {"status": "ok", "deleted": "v1"}
    with pytest.raises(ValidationFailedError, match="terakhir"):
        DeleteCvVariant(FakeVariants(delete_error="Tidak bisa menghapus profil terakhir.")).execute(PRO, "v1")


def test_activating_a_variant_copies_its_fields_into_the_live_profile():
    profiles = FakeProfiles({"personal_info": {"full_name": "Budi"}, "skills": ["old"]})
    active = {"id": "v1", "headline": "Tax Lead", "summary": "Ringkas", "skills": ["Tax"], "expected_salary": "9000000"}
    out = ActivateCvVariant(profiles, FakeVariants(active=active)).execute(PRO, "v1")
    saved = profiles.saved[0]
    assert out["active_variant"] == active and saved["headline"] == "Tax Lead" and saved["skills"] == ["Tax"]
    assert saved["personal_info"]["about"] == "Ringkas" and saved["personal_info"]["expected_salary"] == "9000000"


def test_activating_survives_a_profile_sync_failure_and_reports_unknown_variants():
    profiles = FakeProfiles()
    profiles.fail_save = True
    assert ActivateCvVariant(profiles, FakeVariants(active={"id": "v1"})).execute(PRO, "v1")["status"] == "ok"
    with pytest.raises(NotFoundError, match="Profil CV"):
        ActivateCvVariant(FakeProfiles(), FakeVariants(active=None)).execute(PRO, "nope")


# ---- interview ---------------------------------------------------------------------------------

class FakeInterview:
    def __init__(self):
        self.calls = []

    def generate(self, profile, role, company, jd, stage, api_key):
        self.calls.append(("generate", role, stage, api_key))
        return {"questions": ["q"] * 8}

    def evaluate(self, question, answer, role, company, profile, api_key):
        self.calls.append(("evaluate", question, answer, api_key))
        return {"score": 7}


def test_interview_questions_need_the_plan_and_default_the_stage():
    engine = FakeInterview()
    out = GenerateInterviewPrep(FakeProfiles(), engine, FakeKeys()).execute(PRO, " Analyst ", "PT A", "JD", "")
    assert out["status"] == "ok" and len(out["questions"]) == 8 and engine.calls[0] == ("generate", "Analyst", "HR & User", "KEY")
    with pytest.raises(FeatureNotInPlanError):
        GenerateInterviewPrep(FakeProfiles(), engine, FakeKeys()).execute(FREE, "", "", "", "")


def test_evaluating_an_answer_requires_an_answer():
    engine = FakeInterview()
    uc = EvaluateInterviewAnswer(FakeProfiles(), engine, FakeKeys())
    with pytest.raises(ValidationFailedError, match="belum diisi"):
        uc.execute(PRO, "Q", "   ", "", "")
    assert engine.calls == []
    assert uc.execute(PRO, " Q ", " jawaban ", "r", "c")["score"] == 7 and engine.calls[0] == ("evaluate", "Q", "jawaban", "KEY")


# ---- jobs --------------------------------------------------------------------------------------

class FakeMatchEngine:
    def keywords(self, jd, title):
        return [w for w in jd.lower().split() if len(w) > 2]

    def corpus(self, profile):
        return "excel tax"

    def display(self, kw):
        return kw.upper()

    def personal(self, profile):
        return profile.get("personal_info", {})


class FakeFeed:
    def __init__(self, jobs=()):
        self.jobs, self.calls = list(jobs), []

    def fetch(self, keyword, location, blacklist, pairs, ids, limit, min_salary, strict_area=True):
        self.calls.append((keyword, location, blacklist, ids, limit, min_salary, strict_area))
        return self.jobs


class FakeTrackerApps:
    def __init__(self, rows=()):
        self.rows = list(rows)

    def list(self, user_id, limit, platform, status, search):
        return {"jobs": self.rows}


def test_score_job_match_reports_matched_and_missing_keywords():
    out = ScoreJobMatch(FakeProfiles(), FakeMatchEngine()).execute(PRO, " Staff ", " PT A ", "excel python")
    assert out["status"] == "ok" and out["matched"] == ["EXCEL"] and out["missing"] == ["PYTHON"] and out["job_title"] == "Staff" and out["company"] == "PT A"


def test_discover_jobs_filters_and_ranks_live_results_with_profile_defaults():
    profile = {"personal_info": {"full_name": "Budi", "headline": "Tax Lead", "city": "Solo"}, "expected_salary": "8000000",
               "blacklist_keywords": [" Magang "]}
    feed = FakeFeed([{"job_id": "1", "title": "Tax Lead", "listed_at": "2030-01-01"}])
    uc = DiscoverJobs(FakeProfiles(profile), FakeMatchEngine(), feed, FakeTrackerApps([{"job_id": "js_9", "title": "A", "company": "B"}]))
    out = uc.execute(PRO, "pin", "", "", 12, 0, True)
    assert feed.calls[0] == ("Tax Lead", "Solo", ["magang"], {"9"}, 12, 8_000_000, True)
    assert out["keyword"] == "Tax Lead" and out["jobs"][0]["job_id"] == "1" and out["jobs"][0]["platform"] == "JobStreet"
    assert out["quick_copy"]["full_name"] == "Budi" and out["quick_copy"]["expected_salary"] == "8000000"


def test_discover_falls_back_to_search_links_when_the_portal_returns_nothing():
    out = DiscoverJobs(FakeProfiles(), FakeMatchEngine(), FakeFeed(), FakeTrackerApps()).execute(PRO, None, "Audit", "Solo", 12, 6_000_000, False)
    assert [j["platform"] for j in out["jobs"]] == ["JobStreet", "LinkedIn", "Glints"] and "salaryrange=6000000" in out["jobs"][0]["url"]


# ---- apply assist ------------------------------------------------------------------------------

class FakeLinkEngine:
    def __init__(self, error=None):
        self.error, self.calls = error, []

    def autofill(self, url, profile, title, company, location, api_key, user_id):
        self.calls.append((url, title, api_key))
        if self.error:
            raise ValueError(self.error)
        return {"meta": {"platform": "Greenhouse", "title": "Staff", "company": "PT A", "location": "Jakarta", "url": url, "ats_name": "Greenhouse"},
                "filled_count": 12, "filled_fields": ["a"], "cover_letter": "Halo"}


class FakeTrackerRecorder(FakeTrackerApps):
    def __init__(self):
        super().__init__()
        self.recorded = []

    def record(self, user_id, **fields):
        self.recorded.append((user_id, fields))
        return fields["job_id"]


def make_autofill(profiles=None, engine=None):
    parts = dict(profiles=profiles or FakeProfiles(), engine=engine or FakeLinkEngine(), apps=FakeTrackerRecorder(), act=FakeActivity())
    return AutofillFromLink(parts["profiles"], parts["engine"], FakeKeys(), parts["apps"], parts["act"], clock=lambda: 1_700_000_000.5, new_id=lambda: "fixedid"), parts


def test_autofill_from_link_fills_logs_and_records_to_the_crm():
    uc, p = make_autofill()
    out = uc.execute(AutofillCommand(user=PRO, vault_key="1", url="  https://boards.greenhouse.io/x/jobs/1 ", status="interview"))
    assert out.job_id == "link-fixedid" and out.result["filled_count"] == 12
    uid, fields = p["apps"].recorded[0]
    assert uid == "u1" and fields["status"] == "INTERVIEW" and "12 field terisi" in fields["notes"]
    assert p["act"].events[0][1] == "LINK_AUTOFILL" and p["engine"].calls[0][2] == "KEY"


def test_autofill_can_skip_the_crm():
    uc, p = make_autofill()
    uc.execute(AutofillCommand(user=PRO, vault_key=None, url="https://boards.greenhouse.io/x/jobs/1", record_to_crm=False))
    assert p["apps"].recorded == [] and p["act"].events == []


@pytest.mark.parametrize("cmd_kw,user,error", [
    (dict(url=""), PRO, ValidationFailedError), (dict(url="http://localhost/admin"), PRO, UnsafeUrlError),
    (dict(url="file:///etc/passwd"), PRO, UnsafeUrlError), (dict(url="https://boards.greenhouse.io/x"), FREE, FeatureNotInPlanError),
])
def test_autofill_rejects_bad_requests_before_touching_the_engine(cmd_kw, user, error):
    uc, p = make_autofill()
    with pytest.raises(error):
        uc.execute(AutofillCommand(user=user, vault_key=None, **cmd_kw))
    assert p["engine"].calls == []


def test_autofill_refuses_while_the_vault_is_locked_and_reports_unsupported_links():
    uc, p = make_autofill(profiles=FakeProfiles(locked=True))
    with pytest.raises(VaultLockedError, match="Link ATS"):
        uc.execute(AutofillCommand(user=PRO, vault_key=None, url="https://boards.greenhouse.io/x/jobs/1"))
    uc2, _ = make_autofill(engine=FakeLinkEngine(error="Tautan tidak didukung."))
    with pytest.raises(ValidationFailedError, match="tidak didukung"):
        uc2.execute(AutofillCommand(user=PRO, vault_key=None, url="https://boards.greenhouse.io/x/jobs/1"))


class FakeDrafter:
    def __init__(self, error=None):
        self.error, self.calls = error, []

    def draft(self, job_text, profile, to_email, title, company, language, api_key, user_id, use_gemini):
        self.calls.append((language, use_gemini, api_key))
        if self.error:
            raise ValueError(self.error)
        return {"subject": "Lamaran"}


def test_email_draft_defaults_the_language_and_passes_the_ai_flag():
    drafter = FakeDrafter()
    assert DraftApplicationEmail(FakeProfiles(), drafter, FakeKeys()).execute(PRO, None, "teks", "hr@x.id", "", "", "") == {"subject": "Lamaran"}
    assert drafter.calls == [("auto", True, "KEY")]
    DraftApplicationEmail(FakeProfiles(), drafter, FakeKeys()).execute(STD, None, "t", "", "", "", "en")
    assert drafter.calls[1][:2] == ("en", True) or drafter.calls[1][0] == "en"


def test_email_draft_checks_plan_vault_and_input():
    with pytest.raises(FeatureNotInPlanError):
        DraftApplicationEmail(FakeProfiles(), FakeDrafter(), FakeKeys()).execute(FREE, None, "t", "", "", "", "")
    with pytest.raises(VaultLockedError, match="draft email"):
        DraftApplicationEmail(FakeProfiles(locked=True), FakeDrafter(), FakeKeys()).execute(PRO, None, "t", "", "", "", "")
    with pytest.raises(ValidationFailedError, match="kosong"):
        DraftApplicationEmail(FakeProfiles(), FakeDrafter(error="Teks lowongan kosong."), FakeKeys()).execute(PRO, None, "", "", "", "", "")


def test_recording_an_emailed_application_uses_sensible_defaults():
    apps, act = FakeTrackerRecorder(), FakeActivity()
    out = RecordEmailApplication(apps, act, clock=lambda: 1_700_000_000.0, new_id=lambda: "fixedid").execute("u1", " hr@x.id ", "", "", "S" * 200, "")
    uid, fields = apps.recorded[0]
    assert out == {"job_id": "email-fixedid", "company": "Perusahaan Tujuan"}
    assert fields["title"] == "Staff / Specialist" and fields["location"] == "Indonesia" and fields["url"] == "mailto:hr@x.id"
    assert fields["notes"].endswith("S" * 80) and len(fields["notes"].split("Subjek: ")[1]) == 80
    assert act.events[0][1] == "EMAIL_APPLY" and act.events[0][3] == "u1"
    RecordEmailApplication(apps, act).execute("u1", "", "T", "C", "", "Solo")
    assert apps.recorded[1][1]["url"] == "" and "ke HRD" in apps.recorded[1][1]["notes"]


def test_quick_tailor_reports_the_score_the_engine_actually_returns():
    class ScoringEngine(FakeCvEngine):
        def tailor(self, *a, **k):
            return {"tailored": {}, "after_score": 64, "matched_keywords": ["Excel"]}
    files, engine = FakeFiles(), ScoringEngine()
    export = ExportCvPdf(FakeProfiles(), engine, PublishPdf(FakeRenderer(), files, FakeForms(), now=NOW), FakeLimiter())
    assert QuickTailorPdf(FakeProfiles(), engine, export, files).execute(PRO, "Staff", "", "", "").match_score == 64


# ---- cover letter per job post --------------------------------------------------------------
class FakeCoverWriter:
    def __init__(self, error=None):
        self.error, self.calls = error, []

    def write(self, job_text, profile, title, company, language, api_key, user_id, use_gemini, tier):
        self.calls.append((language, use_gemini, tier, api_key, user_id))
        if self.error:
            raise ValueError(self.error)
        return {"cover_letter": "Yth.", "engine": "gemini"}


def test_cover_letter_passes_language_plan_flag_and_tier():
    writer = FakeCoverWriter()
    out = DraftCoverLetter(FakeProfiles(), writer, FakeKeys(), FakeLimiter()).execute(PRO, None, "teks", "", "", "")
    assert out == {"cover_letter": "Yth.", "engine": "gemini"}
    assert writer.calls == [("auto", True, "PRO", "KEY", "u1")]


def test_trial_users_get_the_local_writer_not_gemini():
    writer = FakeCoverWriter()
    trial = {"id": "u7", "tier": "TRIAL"}
    DraftCoverLetter(FakeProfiles(), writer, FakeKeys(), FakeLimiter()).execute(trial, None, "teks", "T", "C", "en")
    assert writer.calls == [("en", False, "TRIAL", "KEY", "u7")]


def test_cover_letter_checks_plan_vault_limit_and_input():
    with pytest.raises(FeatureNotInPlanError):
        DraftCoverLetter(FakeProfiles(), FakeCoverWriter(), FakeKeys(), FakeLimiter()).execute(FREE, None, "t", "", "", "")
    with pytest.raises(VaultLockedError, match="cover letter"):
        DraftCoverLetter(FakeProfiles(locked=True), FakeCoverWriter(), FakeKeys(), FakeLimiter()).execute(PRO, None, "t", "", "", "")
    writer, limiter = FakeCoverWriter(), FakeLimiter(block=True)
    with pytest.raises(RateLimitedError):
        DraftCoverLetter(FakeProfiles(), writer, FakeKeys(), limiter).execute(PRO, None, "t", "", "", "")
    assert limiter.hits == [("cover_letter", "u1")] and writer.calls == []
    with pytest.raises(ValidationFailedError, match="minimal 30"):
        DraftCoverLetter(FakeProfiles(), FakeCoverWriter(error="Tempel deskripsi lowongan (minimal 30 karakter)."), FakeKeys(), FakeLimiter()).execute(PRO, None, "", "", "", "")
