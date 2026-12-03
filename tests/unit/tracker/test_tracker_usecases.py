import pytest

from application.usecases.tracker.ai import DraftAnswer, SyncHrMessage, SyncHrMessageCommand
from application.usecases.tracker.applications import (
    CheckJobApplied,
    CreateApplication,
    CreateApplicationCommand,
    DeleteApplication,
    GetFollowupTemplates,
    ListApplications,
    UpdateApplicationDetails,
    UpdateApplicationStatus,
)
from application.usecases.tracker.qa_bank import (
    AnswerPendingQuestion,
    CreateQuestion,
    DeleteQuestion,
    ListPendingQuestions,
    ListQuestions,
    UpdateQuestion,
)
from domain.exceptions import NotFoundError, OffTopicRequestError, ValidationFailedError
from tests.unit.tracker.fakes import (
    FakeActivity,
    FakeAnalyzer,
    FakeApplications,
    FakeDrafter,
    FakeProfiles,
    FakeQABank,
    FakeTemplates,
)

USER = {"id": "u1", "tier": "PRO", "full_name": "Budi"}


# ---- Q&A bank ----------------------------------------------------------------------------------

def test_create_question_trims_input_stores_it_and_logs_for_the_user():
    qa, act = FakeQABank(), FakeActivity()
    new_id = CreateQuestion(qa, act).execute("u1", "  Gaji?  ", " 8 juta ", " Gaji ")
    assert qa.rows == [{"id": new_id, "user_id": "u1", "question": "Gaji?", "answer": "8 juta", "category": "Gaji"}]
    assert act.events[0][1] == "QA_ADD" and act.events[0][3] == "u1"


@pytest.mark.parametrize("question,answer", [("", "x"), ("x", ""), ("  ", "x")])
def test_question_and_answer_are_both_required(question, answer):
    qa = FakeQABank()
    with pytest.raises(ValidationFailedError):
        CreateQuestion(qa, FakeActivity()).execute("u1", question, answer, "Umum")
    with pytest.raises(ValidationFailedError):
        UpdateQuestion(qa, FakeActivity()).execute("u1", 1, question, answer, "Umum")
    assert qa.rows == []


def test_user_cannot_update_or_delete_someone_elses_answer():
    qa = FakeQABank()
    qa_id = CreateQuestion(qa, FakeActivity()).execute("owner", "Q", "A", "Umum")
    with pytest.raises(NotFoundError):
        UpdateQuestion(qa, FakeActivity()).execute("intruder", qa_id, "Q", "hacked", "Umum")
    with pytest.raises(NotFoundError):
        DeleteQuestion(qa).execute("intruder", qa_id)
    assert qa.rows[0]["answer"] == "A"
    DeleteQuestion(qa).execute("owner", qa_id)
    assert qa.rows == []


def test_list_questions_groups_pending_and_answered():
    qa = FakeQABank()
    qa.pending_rows = [{"id": 1, "user_id": "u1", "status": "PENDING"}, {"id": 2, "user_id": "u1", "status": "ANSWERED"},
                       {"id": 3, "user_id": "u2", "status": "PENDING"}]
    CreateQuestion(qa, FakeActivity()).execute("u1", "Q", "A", "Umum")
    out = ListQuestions(qa).execute("u1")
    assert out["total"] == 1 and [p["id"] for p in out["pending"]] == [1] and [p["id"] for p in out["answered"]] == [2]
    assert [p["id"] for p in ListPendingQuestions(qa).execute("u1")] == [1]


def test_answering_a_pending_question_also_saves_it_to_the_bank():
    qa, act = FakeQABank(), FakeActivity()
    qa.pending_rows = [{"id": 7, "user_id": "u1", "status": "PENDING", "question_text": "Bisa lembur?"}]
    AnswerPendingQuestion(qa, act).execute("u1", 7, " Bisa ")
    assert qa.pending_rows[0]["status"] == "ANSWERED"
    assert qa.rows[0]["question"] == "Bisa lembur?" and qa.rows[0]["answer"] == "Bisa" and qa.rows[0]["category"] == "Konfirmasi Rekruter"
    assert act.events[0][1] == "QUESTION_ANSWERED"


def test_answering_requires_text_and_an_owned_question():
    qa = FakeQABank()
    qa.pending_rows = [{"id": 7, "user_id": "u1", "status": "PENDING", "question_text": "Q"}]
    with pytest.raises(ValidationFailedError):
        AnswerPendingQuestion(qa, FakeActivity()).execute("u1", 7, "   ")
    with pytest.raises(NotFoundError):
        AnswerPendingQuestion(qa, FakeActivity()).execute("u2", 7, "ok")
    assert qa.rows == []


# ---- applications ------------------------------------------------------------------------------

def cmd(**kw):
    base = dict(user_id="u1", job_id="", title="Finance Staff", company="PT Alpha", platform="Jobstreet", location="Jakarta",
                salary_range="", url="", status="APPLIED", notes="")
    return CreateApplicationCommand(**{**base, **kw})


def make_create(rows=()):
    apps, act = FakeApplications(rows), FakeActivity()
    return CreateApplication(apps, act, clock=lambda: 1_700_000_000.123, new_id=lambda: "fixedid"), apps, act


def test_create_application_generates_ids_urls_and_logs():
    uc, apps, act = make_create()
    res = uc.execute(cmd())
    assert res.created and res.job_id == "app-fixedid"
    assert apps.recorded[0]["url"] == "https://id.jobstreet.com/job-1700000000" and apps.recorded[0]["platform"] == "Jobstreet"
    assert act.events[0][:2] == ("user", "APPLY_RECORDED")


def test_blank_title_and_company_fall_back_to_defaults():
    uc, apps, _ = make_create()
    uc.execute(cmd(title="   ", company=""))
    assert (apps.recorded[0]["title"], apps.recorded[0]["company"]) == ("Lowongan Pekerjaan", "Perusahaan")


def test_extension_ids_are_attributed_to_the_extension():
    uc, _, act = make_create()
    uc.execute(cmd(job_id="ext_123"))
    assert act.events[0][0] == "extension"


def test_duplicate_is_reported_and_not_recorded_unless_allowed():
    existing = [{"user_id": "u1", "job_id": "j1", "title": "Finance Staff", "company": "PT Alpha", "status": "INTERVIEW"}]
    uc, apps, act = make_create(existing)
    res = uc.execute(cmd())
    assert (res.created, res.job_id, res.existing["status"]) == (False, "j1", "INTERVIEW")
    assert apps.recorded == [] and act.events == []
    assert uc.execute(cmd(allow_duplicate=True)).created is True


def test_duplicates_are_per_user():
    uc, _, _ = make_create([{"user_id": "other", "job_id": "j1", "title": "Finance Staff", "company": "PT Alpha", "status": "APPLIED"}])
    assert uc.execute(cmd()).created is True


def test_list_applications_adds_the_counts():
    apps = FakeApplications([{"user_id": "u1", "job_id": "a"}])
    out = ListApplications(apps).execute("u1", 10, None, None, None)
    assert out["total"] == 1 and out["platform_counts"] == {"JobStreet": 1}


def test_check_job_applied_returns_the_match_or_none():
    apps = FakeApplications([{"user_id": "u1", "job_id": "j1", "title": "T", "company": "C", "status": "APPLIED"}])
    uc = CheckJobApplied(apps)
    assert uc.execute("u1", "j1", "", "", "")["job_id"] == "j1"
    assert uc.execute("u2", "j1", "", "", "") is None


def test_update_and_delete_application_are_scoped_to_the_owner():
    apps, act = FakeApplications([{"user_id": "u1", "job_id": "j1", "notes": ""}]), FakeActivity()
    with pytest.raises(NotFoundError):
        UpdateApplicationDetails(apps, act).execute("u2", "j1", {"notes": "x"})
    with pytest.raises(NotFoundError):
        DeleteApplication(apps, act).execute("u2", "j1")
    UpdateApplicationDetails(apps, act).execute("u1", "j1", {"notes": "call HR"})
    assert apps.rows[0]["notes"] == "call HR"
    DeleteApplication(apps, act).execute("u1", "j1")
    assert apps.rows == [] and [e[1] for e in act.events] == ["UPDATE_DETAILS", "DELETE_JOB"]


def test_status_update_defaults_to_applied_and_never_raises():
    apps = FakeApplications()
    UpdateApplicationStatus(apps).execute("u1", "missing", "", None, None)
    assert apps.status_updates == [("u1", "missing", "APPLIED", None, None)]


def test_followup_requires_an_owned_application():
    apps = FakeApplications([{"user_id": "u1", "job_id": "j1", "company": "PT X"}])
    uc = GetFollowupTemplates(apps, FakeProfiles(), FakeTemplates())
    assert uc.execute({"id": "u1"}, "j1") == {"wa": "Follow up PT X"}
    with pytest.raises(NotFoundError):
        uc.execute({"id": "u2"}, "j1")


# ---- AI ----------------------------------------------------------------------------------------

def test_draft_answer_trims_and_limits_the_question_and_passes_the_key():
    drafter = FakeDrafter()
    DraftAnswer(FakeProfiles(), drafter).execute(USER, " Berapa gaji yang Anda harapkan? " + "x" * 700, [], "KEY")
    q, options, key, uid = drafter.calls[0]
    assert len(q) == 600 and q.startswith("Berapa gaji") and options == [] and key == "KEY" and uid == "u1"


def test_draft_answer_rejects_empty_and_off_topic_questions_without_calling_the_ai():
    drafter = FakeDrafter()
    uc = DraftAnswer(FakeProfiles(), drafter)
    with pytest.raises(ValidationFailedError):
        uc.execute(USER, "   ", None, "")
    with pytest.raises(OffTopicRequestError):
        uc.execute(USER, "buatkan kode python untuk sorting", None, "")
    assert drafter.calls == []


def sync_cmd(**kw):
    base = dict(user=USER, tier="PRO", can_use_gemini=True, vault_key="vk", raw_text="Undangan interview di PT Maju hari Senin",
                subject="Interview", gemini_api_key="GK")
    return SyncHrMessageCommand(**{**base, **kw})


def make_sync(rows=(), analyzer=None):
    apps, qa, act = FakeApplications(rows), FakeQABank(), FakeActivity()
    uc = SyncHrMessage(apps, qa, FakeProfiles(), analyzer or FakeAnalyzer(), act, new_job_id=lambda: "hrsync_test")
    return uc, apps, qa, act


def test_sync_creates_a_new_application_when_no_company_matches():
    uc, apps, _, act = make_sync()
    res = uc.execute(sync_cmd())
    assert res.action == "created" and res.job["job_id"] == "hrsync_test"
    rec = apps.recorded[0]
    assert (rec["platform"], rec["title"], rec["company"], rec["status"]) == ("Email/WA HRD", "Staff", "PT Maju", "INTERVIEW")
    assert "Jadwal: 2026-01-12 10:00 WIB" in rec["notes"] and rec["url"] == "https://zoom.us/j/1"
    assert act.events[0][1] == "HR_EMAIL_SYNC" and "created" in act.events[0][2] and act.events[0][3] == "u1"


def test_sync_updates_the_application_of_a_company_named_in_the_message():
    rows = [{"user_id": "u1", "job_id": "j9", "platform": "JobStreet", "title": "Analyst", "company": "PT Maju", "notes": "catatan lama", "status": "APPLIED"}]
    uc, apps, _, _ = make_sync(rows)
    res = uc.execute(sync_cmd())
    assert res.action == "updated" and res.job == {"job_id": "j9", "title": "Analyst", "company": "PT Maju", "status": "INTERVIEW"}
    user, job_id, status, notes, date = apps.status_updates[0]
    assert (job_id, status, date) == ("j9", "INTERVIEW", "2026-01-12")
    assert notes.startswith("catatan lama\n[Sync HRD")
    assert apps.recorded == []


def test_sync_downgrades_a_questionnaire_to_screening():
    analyzer = FakeAnalyzer(parsed={"status": "INTERVIEW", "status_label": "x", "date": "", "time": "", "meeting_link": "", "company": "", "role": ""},
                            detected=4)
    uc, apps, _, _ = make_sync(analyzer=analyzer)
    res = uc.execute(sync_cmd())
    assert res.parsed["status"] == "SCREENING" and apps.recorded[0]["status"] == "SCREENING"
    assert apps.recorded[0]["company"] == "Perusahaan (Sync HRD)" and apps.recorded[0]["title"] == "Interview"


def test_sync_feeds_the_users_qa_bank_and_birth_date_into_the_reply():
    analyzer = FakeAnalyzer()
    uc, _, qa, _ = make_sync(analyzer=analyzer)
    qa.add("u1", "Lembur?", "Bisa", "Umum")
    uc.execute(sync_cmd(birth_date=" 1999-05-04 "))
    call = analyzer.reply_calls[0]
    assert call["qa"][0]["question"] == "Lembur?"
    assert call["profile"]["personal_info"]["birth_date"] == "1999-05-04"
    assert call["tier"] == "PRO" and call["key"] == "GK"


def test_free_users_never_get_the_ai_tier_or_key_benefits():
    analyzer = FakeAnalyzer()
    uc, _, _, _ = make_sync(analyzer=analyzer)
    uc.execute(sync_cmd(can_use_gemini=False))
    assert analyzer.reply_calls[0]["tier"] == "FREE"


def test_sync_requires_text_and_career_content():
    uc, apps, _, _ = make_sync()
    with pytest.raises(ValidationFailedError):
        uc.execute(sync_cmd(raw_text="  ", subject=""))
    with pytest.raises(OffTopicRequestError):
        uc.execute(sync_cmd(raw_text="halo apa kabar hari ini", subject=""))
    assert apps.recorded == [] and apps.status_updates == []
