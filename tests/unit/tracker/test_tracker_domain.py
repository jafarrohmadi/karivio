from domain.entities.application import Application
from domain.tracker import (
    SCREENING_LABEL,
    append_note,
    build_sync_note,
    downgrade_to_screening_if_questionnaire,
    find_matching_application,
)


def app(job_id, company, notes=""):
    return Application(job_id=job_id, platform="JobStreet", title="Staff", company=company, notes=notes)


def test_matches_by_company_name_ignoring_legal_prefix():
    apps = [app("1", "PT Maju Jaya"), app("2", "CV Sentosa")]
    assert find_matching_application(apps, "undangan interview di maju jaya besok").job_id == "1"


def test_longest_company_name_wins_when_several_match():
    apps = [app("1", "PT Maju"), app("2", "PT Maju Jaya Abadi")]
    assert find_matching_application(apps, "pt maju jaya abadi mengundang anda").job_id == "2"


def test_short_or_missing_company_names_never_match():
    apps = [app("1", "PT AB"), app("2", ""), app("3", None)]
    assert find_matching_application(apps, "ab ab ab pt ab") is None


def test_no_match_returns_none():
    assert find_matching_application([app("1", "PT Maju Jaya")], "halo dari perusahaan lain") is None


def test_sync_note_includes_schedule_and_link_when_present():
    parsed = {"status_label": "Interview", "date": "2026-01-12", "time": "10:00", "meeting_link": "https://z.us/1"}
    assert build_sync_note(parsed) == "[Sync HRD • Interview] | Jadwal: 2026-01-12 10:00 WIB | Link: https://z.us/1"
    assert build_sync_note({"status_label": "Screening", "date": "", "time": "", "meeting_link": ""}) == "[Sync HRD • Screening]"


def test_notes_are_appended_not_replaced():
    assert append_note("", "baru") == "baru"
    assert append_note("lama\n", "baru") == "lama\nbaru"


def test_questionnaire_without_schedule_is_screening_not_interview():
    parsed = {"status": "INTERVIEW", "status_label": "x", "date": "", "meeting_link": ""}
    downgrade_to_screening_if_questionnaire(parsed, detected_questions=3)
    assert (parsed["status"], parsed["status_label"]) == ("SCREENING", SCREENING_LABEL)


def test_real_invitations_stay_interviews():
    for extra in ({"date": "2026-01-12", "meeting_link": ""}, {"date": "", "meeting_link": "https://z.us/1"}):
        parsed = {"status": "INTERVIEW", "status_label": "x", **extra}
        downgrade_to_screening_if_questionnaire(parsed, detected_questions=5)
        assert parsed["status"] == "INTERVIEW"


def test_a_single_question_does_not_trigger_screening():
    parsed = {"status": "INTERVIEW", "status_label": "x", "date": "", "meeting_link": ""}
    downgrade_to_screening_if_questionnaire(parsed, detected_questions=1)
    assert parsed["status"] == "INTERVIEW"
