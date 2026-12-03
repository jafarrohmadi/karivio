from services.hr_message import build_hr_questionnaire_reply, parse_hr_message

INVITE = (
    "Halo kak, undangan interview posisi Staff Admin di PT Maju Jaya, Senin 12 Januari 2026 "
    "jam 10.00 via https://zoom.us/j/123. Mohon isi: Nama lengkap, Domisili."
)
QUESTIONNAIRE = "Mohon konfirmasi kesediaan. Nama lengkap:\nUsia:\nNo HP:\nEkspektasi gaji:"
PROFILE = {"personal_info": {"full_name": "Budi", "city": "Bandung", "email": "b@x.id",
                             "phone": "0812", "birth_date": "1999-05-04"}}


def test_parse_interview_invitation_extracts_schedule_link_and_role():
    parsed = parse_hr_message(INVITE, subject="Undangan Interview")
    assert parsed["status"] == "INTERVIEW"
    assert parsed["date"] == "2026-01-12"
    assert parsed["time"] == "10:00"
    assert parsed["meeting_link"] == "https://zoom.us/j/123"
    assert parsed["role"] == "Staff Admin"


def test_parse_uses_hints_when_message_has_no_company():
    parsed = parse_hr_message("Mohon konfirmasi data.", subject="Seleksi", company_hint="PT Hint", role_hint="Analyst")
    assert parsed["company"] == "PT Hint"
    assert parsed["role"] == "Analyst"


def test_reply_fills_known_fields_from_profile_without_calling_ai():
    parsed = parse_hr_message(QUESTIONNAIRE, subject="Seleksi administrasi")
    reply = build_hr_questionnaire_reply(QUESTIONNAIRE, PROFILE, parsed, [], tier="FREE", gemini_api_key="")
    assert reply["detected_questions"] == 4
    assert reply["ai_powered"] is False
    assert "Budi" in reply["reply_text"]
    assert "0812" in reply["reply_text"]


def test_reply_marks_unknown_answers_for_the_user_to_fill():
    parsed = parse_hr_message(QUESTIONNAIRE, subject="Seleksi administrasi")
    reply = build_hr_questionnaire_reply(QUESTIONNAIRE, PROFILE, parsed, [], tier="FREE")
    assert "[isi" in reply["reply_text"]


def test_message_without_questions_detects_none():
    msg = "Terima kasih sudah melamar."
    reply = build_hr_questionnaire_reply(msg, PROFILE, parse_hr_message(msg), [], tier="FREE")
    assert reply["detected_questions"] == 0


def test_lead_in_line_is_not_treated_as_a_question():
    msg = "Mohon dibantu isi data berikut:\nDomisili saat ini:\nEkspektasi gaji:"
    reply = build_hr_questionnaire_reply(msg, PROFILE, parse_hr_message(msg), [], tier="FREE", gemini_api_key="")
    assert reply["detected_questions"] == 2
    assert "data berikut" not in reply["reply_text"].lower()


def test_off_topic_marker_from_ai_never_reaches_the_reply(monkeypatch):
    import core.ai_drafter as drafter
    monkeypatch.setattr(drafter, "call_gemini_api", lambda *a, **k: '["[Di luar topik lamaran kerja]"]')
    msg = "Ceritakan pengalaman Anda memimpin tim?"
    reply = build_hr_questionnaire_reply(msg, PROFILE, parse_hr_message(msg), [], tier="PRO", gemini_api_key="k")
    assert "di luar topik" not in reply["reply_text"].lower()
