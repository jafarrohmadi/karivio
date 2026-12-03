"""Regression tests for bugs found in the per-feature code review."""
import json
from datetime import datetime

import pytest

from application.usecases.admin.console import SetUserTier
from core.cv_parser import _clean_entry, _regex_parse_cv
from core.cv_tailor import analyze_and_tailor_cv as tailor_cv_for_job
from core.recap_exporter import spreadsheet_safe
from domain.billing import OFFICIAL_PRICES, PLAN_TIERS, TIER_RANK_AND_PRICE, quote_plan
from domain.bot import cap_daily_quota
from domain.entities.application import Application
from domain.entitlements import normalize_tier
from domain.exceptions import InvalidPlanError, ValidationFailedError
from domain.jobs import compute_match
from domain.tracker import find_matching_application, next_status
from services.hr_message import parse_hr_message
from tests.unit.auth.fakes import FakeActivity


# ---- billing -----------------------------------------------------------------------------------
def test_every_plan_name_grants_the_tier_its_price_pays_for():
    assert set(OFFICIAL_PRICES) == set(PLAN_TIERS)
    for name, price in OFFICIAL_PRICES.items():
        assert TIER_RANK_AND_PRICE[PLAN_TIERS[name]][1] == price, name


def test_cheap_plan_name_cannot_buy_platinum():
    with pytest.raises(InvalidPlanError):
        quote_plan("Pro Autopilot", "STANDAR")


# ---- admin -------------------------------------------------------------------------------------
class _Users:
    def __init__(self):
        self.calls = []

    def set_tier(self, user_id, tier, expires_at):
        self.calls.append((user_id, tier))
        return True


@pytest.mark.parametrize("raw", [None, "", "GOLD", "typo"])
def test_admin_tier_change_rejects_empty_or_unknown_tier_instead_of_wiping_the_plan(raw):
    users = _Users()
    with pytest.raises(ValidationFailedError):
        SetUserTier(users, FakeActivity(), normalize_tier).execute("u1", raw)
    assert users.calls == []


# ---- Shield quota ------------------------------------------------------------------------------
def test_daily_quota_setting_never_exceeds_the_plan():
    assert cap_daily_quota(1, 3) == 3
    assert cap_daily_quota(10, 3) == 3
    assert cap_daily_quota(1, 20) == 5


# ---- matching ----------------------------------------------------------------------------------
def test_match_score_counts_whole_words_only():
    res = compute_match(["Excel", "Git", "ERP"], "excellent digital interpersonal", "Staff", lambda k: k)
    assert res["matched"] == [] and res["score"] == 42


def test_tailor_does_not_invent_years_of_experience():
    out = tailor_cv_for_job({"personal_info": {"headline": ""}, "skills": ["Python"]}, "Data Analyst", "PT X", "Python SQL")
    text = json.dumps(out, ensure_ascii=False)
    assert "Tahun Pengalaman" not in text and "3+" not in text


def test_tailor_survives_model_output_with_null_and_list_fields():
    profile = {"experiences": [{"title": "Dev", "company": None, "description": ["a", "b"]}], "education": ["S1 UI"], "skills": "Python, SQL"}
    out = tailor_cv_for_job(profile, "Developer", "PT X", "Python")
    assert out


# ---- CV parser ---------------------------------------------------------------------------------
def test_cv_name_keeps_non_ascii_letters():
    assert _regex_parse_cv("José Ñúñez García\njose@mail.com")["personal_info"]["full_name"] == "José Ñúñez García"


def test_ai_entries_are_coerced_to_strings():
    assert _clean_entry({"company": None, "description": ["a", "b"], "is_current": 1}) == {"company": "", "description": "a\nb", "is_current": True}


# ---- HR message --------------------------------------------------------------------------------
def test_plain_acknowledgement_is_not_an_interview():
    assert parse_hr_message("Terima kasih telah melamar di PT Maju Jaya. Kami akan menghubungi.")["status"] == "APPLIED"


def test_application_received_is_not_an_offer():
    assert parse_hr_message("Selamat siang, lamaran Anda sudah diterima oleh tim kami.")["status"] != "OFFER"


def test_written_date_wins_over_iso_send_date_and_zone_is_kept():
    p = parse_hr_message("Interview 3 Juni 2026 pukul 10.00 WITA. Email dikirim 2026-05-28")
    assert (p["date"], p["time"], p["tz"]) == ("2026-06-03", "10:00", "WITA")


def test_gpa_is_not_read_as_a_time_and_dotted_dates_parse():
    p = parse_hr_message("Interview 15.06.2026 pukul 09.30 WIB, IPK minimal 3.50")
    assert (p["date"], p["time"]) == ("2026-06-15", "09:30")
    assert parse_hr_message("Interview, IPK minimal 3.50")["time"] == ""


def test_invalid_calendar_date_is_dropped():
    assert parse_hr_message("Interview 31 Februari 2026")["date"] == ""


def test_lookalike_meeting_domain_is_ignored_and_schemeless_meet_link_is_found():
    assert parse_hr_message("Link: https://evil-zoom.us/j/1")["meeting_link"] == ""
    assert parse_hr_message("Interview di meet.google.com/abc-defg-hij")["meeting_link"] == "https://meet.google.com/abc-defg-hij"


def test_status_never_moves_backwards():
    assert next_status("OFFER", "INTERVIEW") == "OFFER"
    assert next_status("APPLIED", "INTERVIEW") == "INTERVIEW"
    assert next_status("INTERVIEW", "REJECTED") == "REJECTED"
    assert next_status("REJECTED", "SCREENING") == "REJECTED"


def _app(company):
    return Application.from_row({"job_id": company, "company": company, "title": "x", "status": "APPLIED", "platform": "JobStreet"})


def test_placeholder_company_and_partial_words_do_not_match_hr_messages():
    apps = [_app("Perusahaan"), _app("PT ABC")]
    assert find_matching_application(apps, "PT Maju Jaya, perusahaan kami mengundang Anda") is None
    assert find_matching_application(apps, "Undangan dari PT ABCD Logistik") is None
    assert find_matching_application(apps, "Undangan dari PT ABC hari ini").job_id == "PT ABC"


# ---- exports -----------------------------------------------------------------------------------
def test_spreadsheet_cells_cannot_start_a_formula():
    assert spreadsheet_safe('=HYPERLINK("http://x")') == "'=HYPERLINK(\"http://x\")"
    assert spreadsheet_safe("-") == "-" and spreadsheet_safe(5) == 5
