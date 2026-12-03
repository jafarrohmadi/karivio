"""Identifiers that cannot collide or be guessed, file names that two people cannot share, and the JSON store."""
import os
import re
import subprocess
import sys
import textwrap
import threading
from datetime import datetime

import pytest

from application.usecases.auth.register import _default_user_id
from application.usecases.forms.apply_assist import AutofillCommand, AutofillFromLink, RecordEmailApplication
from application.usecases.forms.files import FillSampleForm
from application.usecases.forms.pdf_publisher import PublishPdf
from application.usecases.tracker.applications import CreateApplication, CreateApplicationCommand
from core import multi_cv
from core.auth import generate_invoice_no
from domain.exceptions import ValidationFailedError
from infrastructure.repositories import require_owner
from tests.unit.auth.fakes import FakeActivity
from tests.unit.forms.test_forms_usecases import (
    PRO, FakeFiles, FakeForms, FakeKeys, FakeLinkEngine, FakeProfiles, FakeRenderer, FakeTrackerRecorder,
)
from tests.unit.tracker.test_tracker_usecases import FakeApplications, cmd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOW = lambda: datetime(2030, 1, 2, 3, 4, 5)  # noqa: E731


# ---- identifiers -------------------------------------------------------------------------------------------
def test_new_user_ids_are_random_and_not_derived_from_the_clock():
    ids = {_default_user_id() for _ in range(5000)}
    assert len(ids) == 5000
    assert all(re.fullmatch(r"usr_[0-9a-f]{32}", i) for i in ids)


def test_invoice_numbers_keep_the_readable_shape_but_have_room_for_a_busy_day():
    # 2,000 draws from 16^8 values collide with probability ~0.05%; 20,000 collided ~4.6% of runs (flaky).
    numbers = {generate_invoice_no() for _ in range(2000)}
    assert len(numbers) == 2000                       # the old 4-digit suffix repeated within about 100 invoices
    assert all(re.fullmatch(r"INV-\d{8}-[0-9A-F]{8}", n) for n in numbers)


def test_manual_link_and_email_applications_get_random_job_ids_by_default():
    uc = CreateApplication(FakeApplications(()), FakeActivity())
    first, second = uc.execute(cmd()), uc.execute(cmd(title="Another"))
    assert re.fullmatch(r"app-[0-9a-f]{32}", first.job_id) and first.job_id != second.job_id

    mail = RecordEmailApplication(FakeTrackerRecorder(), FakeActivity())
    assert re.fullmatch(r"email-[0-9a-f]{32}", mail.execute("u1", "hr@x.id", "T", "C", "S", "")["job_id"])

    link = AutofillFromLink(FakeProfiles(), FakeLinkEngine(), FakeKeys(), FakeTrackerRecorder(), FakeActivity())
    out = link.execute(AutofillCommand(user=PRO, vault_key="1", url="https://boards.greenhouse.io/x/jobs/1"))
    assert re.fullmatch(r"link-[0-9a-f]{32}", out.job_id)


def test_two_applications_in_the_same_millisecond_no_longer_share_an_id():
    uc = CreateApplication(FakeApplications(()), FakeActivity(), clock=lambda: 1_700_000_000.123)
    assert uc.execute(cmd()).job_id != uc.execute(cmd(title="Another")).job_id


def test_a_portal_job_id_from_the_client_is_kept_but_must_fit_the_column():
    apps = FakeApplications(())
    uc = CreateApplication(apps, FakeActivity())
    assert uc.execute(cmd(job_id="  76543210  ")).job_id == "76543210"
    with pytest.raises(ValidationFailedError, match="terlalu panjang"):
        uc.execute(cmd(job_id="x" * 101))


# ---- file names --------------------------------------------------------------------------------------------
def test_pdf_names_for_two_people_in_the_same_second_differ_when_a_token_is_supplied():
    tokens = iter(["aaaa", "bbbb"])
    forms = FakeForms()
    publisher = PublishPdf(FakeRenderer(), FakeFiles(), forms, now=NOW, new_token=lambda: next(tokens))
    one = publisher.execute("u1", "<html/>", "Budi Santoso", "CV_ATS_modern.pdf")
    two = publisher.execute("u2", "<html/>", "Budi Santoso", "CV_ATS_modern.pdf")
    assert one.filename == "CV_ATS_Budi_Santoso_20300102_030405_aaaa.pdf"
    assert two.filename == "CV_ATS_Budi_Santoso_20300102_030405_bbbb.pdf" and one.path != two.path


def test_without_a_token_names_are_unchanged():
    publisher = PublishPdf(FakeRenderer(), FakeFiles(), FakeForms(), now=NOW)
    assert publisher.execute("u1", "<html/>", "Budi", "x.pdf").filename == "CV_ATS_Budi_20300102_030405.pdf"


def test_the_sample_form_name_carries_the_token():
    from tests.unit.forms.test_forms_usecases import FakeFiller
    parts = dict(profiles=FakeProfiles(), filler=FakeFiller(), files=FakeFiles(), forms=FakeForms(), act=FakeActivity())
    uc = FillSampleForm(parts["profiles"], parts["filler"], parts["files"], parts["forms"], parts["act"], now=NOW, new_token=lambda: "tok123")
    assert uc.execute(PRO, None).filename == "Terisi_20300102_030405_tok123_Contoh_Biodata_Karivio.xlsx"


def test_production_wiring_supplies_random_file_tokens():
    from core.container import _file_token
    tokens = {_file_token() for _ in range(2000)}
    assert len(tokens) == 2000 and all(re.fullmatch(r"[0-9a-f]{12}", t) for t in tokens)


# ---- owners ------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("bad", [None, "", "   "])
def test_require_owner_rejects_a_missing_id(bad):
    with pytest.raises(ValueError):
        require_owner(bad)


def test_require_owner_returns_the_id_as_text():
    assert require_owner("usr_1") == "usr_1"


# ---- the shared CV store ------------------------------------------------------------------------------------
@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(multi_cv, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(multi_cv, "VARIANTS_FILE", str(tmp_path / "cv_variants.json"))
    monkeypatch.setattr(multi_cv, "LOCK_FILE", str(tmp_path / "cv_variants.lock"))
    return tmp_path


def test_cv_variants_need_an_owner(store):
    for call in (lambda: multi_cv.list_cv_variants(""), lambda: multi_cv.upsert_cv_variant(None, {"name": "x"}),
                 lambda: multi_cv.activate_cv_variant("", "cv"), lambda: multi_cv.delete_cv_variant(None, "cv"),
                 lambda: multi_cv.delete_all_for_user("")):
        with pytest.raises(ValueError):
            call()
    assert not (store / "cv_variants.json").exists()           # nothing was written for "usr_demo"


def test_threads_saving_at_the_same_time_do_not_overwrite_each_other(store):
    users = [f"usr_{i}" for i in range(24)]

    def work(uid):
        multi_cv.list_cv_variants(uid, {"headline": uid})
        for n in range(6):
            multi_cv.upsert_cv_variant(uid, {"name": f"v{n}"}, max_variants=10)

    threads = [threading.Thread(target=work, args=(u,)) for u in users]
    [t.start() for t in threads]
    [t.join() for t in threads]
    saved = multi_cv._load_store()
    assert sorted(saved) == sorted(users)
    assert all(len(saved[u]) == 7 for u in users)              # default + 6, for every user


def test_processes_saving_at_the_same_time_do_not_overwrite_each_other(store):
    script = textwrap.dedent("""
        import sys
        from core import multi_cv
        d = sys.argv[1]
        multi_cv.DATA_DIR = d
        multi_cv.VARIANTS_FILE = d + "/cv_variants.json"
        multi_cv.LOCK_FILE = d + "/cv_variants.lock"
        worker = sys.argv[2]
        for i in range(12):
            uid = f"usr_{worker}_{i}"
            multi_cv.list_cv_variants(uid, {"headline": uid})
            multi_cv.upsert_cv_variant(uid, {"name": "extra"}, max_variants=10)
    """)
    procs = [subprocess.Popen([sys.executable, "-c", script, str(store), str(w)], cwd=ROOT, env={**os.environ, "PYTHONPATH": ROOT}) for w in range(4)]
    assert all(p.wait(timeout=60) == 0 for p in procs)
    saved = multi_cv._load_store()
    assert len(saved) == 48 and all(len(v) == 2 for v in saved.values())
    assert not [f for f in os.listdir(store) if f.endswith(".tmp")]    # no half-written files left behind


def test_deleting_one_users_variants_leaves_the_others_and_pruning_drops_strangers(store):
    for uid in ("usr_a", "usr_b", "usr_c"):
        multi_cv.list_cv_variants(uid, {"headline": uid})
    assert multi_cv.delete_all_for_user("usr_a") is True and multi_cv.delete_all_for_user("usr_a") is False
    assert sorted(multi_cv._load_store()) == ["usr_b", "usr_c"]
    assert multi_cv.prune_to_users({"usr_b"}) == ["usr_c"]
    assert sorted(multi_cv._load_store()) == ["usr_b"]
