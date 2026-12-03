"""Property-based tests (Hypothesis) for the pure rules that parse untrusted text or guard money and quotas.

Each property states what must hold for every input, not one example: Hypothesis generates hundreds of
inputs per run and shrinks any failure to the smallest counter-example.
"""
from datetime import datetime

from hypothesis import assume, given, settings
from hypothesis import strategies as st

from core.recap_exporter import spreadsheet_safe
from domain.billing import OFFICIAL_PRICES, PLAN_TIERS, TIER_RANK_AND_PRICE, quote_plan
from domain.bot import MIN_DAILY_QUOTA_SETTING, cap_daily_quota, parse_salary_int
from domain.exceptions import DomainError
from domain.jobs import compute_match
from domain.tracker import _STATUS_RANK, next_status
from services.hr_message import _parse_message_date, _parse_message_time

settings.register_profile("karivio", max_examples=300, deadline=None)
settings.load_profile("karivio")

RUPIAH = st.integers(min_value=0, max_value=999_999_999)
STATUSES = st.sampled_from(sorted(_STATUS_RANK) + ["REJECTED"])
FORMULA_START = ("=", "+", "-", "@", "\t", "\r")


def rupiah(n: int) -> str:
    return f"{n:,}".replace(",", ".")


# ---- salary parser --------------------------------------------------------------------------------
@given(RUPIAH, st.sampled_from(["", "Rp ", "Rp. ", "IDR "]), st.sampled_from(["", " / bulan", ",-", " nett"]))
def test_formatted_rupiah_parses_back_to_the_same_number(n, prefix, suffix):
    assert parse_salary_int(f"{prefix}{rupiah(n)}{suffix}") == n


@given(RUPIAH, RUPIAH, st.sampled_from([" - ", "-", " – ", " s/d ", " sampai "]))
def test_a_range_gives_its_lower_end(low, high, sep):
    assume(low <= high)
    assert parse_salary_int(f"Rp {rupiah(low)}{sep}Rp {rupiah(high)}") == low


@given(st.integers(min_value=1, max_value=500), st.sampled_from(["juta", "jt", " juta", " jt"]))
def test_juta_multiplies_by_a_million(n, unit):
    assert parse_salary_int(f"{n}{unit}") == n * 1_000_000


@given(st.text(max_size=60))
def test_salary_parser_never_fails_or_goes_negative(text):
    assert parse_salary_int(text) >= 0


# ---- Shield daily quota -------------------------------------------------------------------------
@given(st.integers(min_value=-10, max_value=500), st.integers(min_value=1, max_value=200))
def test_daily_quota_setting_stays_within_the_plan(requested, plan):
    capped = cap_daily_quota(requested, plan)
    assert capped <= plan
    assert capped >= min(MIN_DAILY_QUOTA_SETTING, plan)


# ---- Kanban stage order -------------------------------------------------------------------------
@given(STATUSES, STATUSES)
def test_hr_sync_never_moves_a_card_backwards(current, incoming):
    result = next_status(current, incoming)
    if incoming == "REJECTED":
        assert result == "REJECTED"
    elif current != "REJECTED":
        assert _STATUS_RANK.get(result, 0) >= _STATUS_RANK.get(current, 0)
    assert result in (current, incoming)


@given(STATUSES, STATUSES)
def test_applying_the_same_message_twice_changes_nothing_more(current, incoming):
    once = next_status(current, incoming)
    assert next_status(once, incoming) == once


# ---- export sanitizer ---------------------------------------------------------------------------
@given(st.text(max_size=80))
def test_no_exported_cell_can_start_a_formula(text):
    out = spreadsheet_safe(text)
    assert out == "-" or not out.startswith(FORMULA_START)


@given(st.text(max_size=80))
def test_sanitizer_only_prefixes_and_never_loses_text(text):
    out = spreadsheet_safe(text)
    assert out in (text, "'" + text)


# ---- prices -------------------------------------------------------------------------------------
@given(st.sampled_from(sorted(OFFICIAL_PRICES)), st.sampled_from(["UNPAID", "TRIAL", "STANDAR", "PRO"]))
def test_a_quote_never_grants_more_than_it_charges_for(plan, current):
    try:
        q = quote_plan(plan, current)
    except DomainError:
        return
    assert q.to_tier == PLAN_TIERS[plan]
    assert q.original_amount == TIER_RANK_AND_PRICE[q.to_tier][1]
    assert 0 < q.amount <= q.original_amount


# ---- match score --------------------------------------------------------------------------------
WORDS = st.lists(st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=2, max_size=8), max_size=12)


@given(WORDS, st.text(max_size=200), st.text(max_size=40))
def test_match_score_stays_in_range_and_splits_keywords(keywords, corpus, title):
    res = compute_match(keywords, corpus, title, lambda k: k)
    assert 0 <= res["score"] <= 100
    if keywords:
        assert 35 <= res["score"] <= 98


# ---- HR message date and time -------------------------------------------------------------------
@given(st.text(max_size=120))
def test_any_parsed_date_is_a_real_calendar_date(text):
    out = _parse_message_date(text, text.lower(), datetime(2026, 12, 3, 10, 0))
    if out:
        datetime.strptime(out, "%Y-%m-%d")


@given(st.text(max_size=120))
def test_any_parsed_time_is_a_real_clock_time(text):
    hhmm, tz = _parse_message_time(text.lower())
    if hhmm:
        datetime.strptime(hhmm, "%H:%M")
    assert tz in ("", "WIB", "WITA", "WIT")


# ---- round trips on the formats HR and job posts really use ------------------------------------
MONTHS_ID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DATES = st.dates(min_value=datetime(2026, 1, 1).date(), max_value=datetime(2030, 12, 31).date())


@given(RUPIAH)
def test_rupiah_with_cents_parses_to_whole_rupiah(n):
    assert parse_salary_int(f"Rp {rupiah(n)},00") == n


@given(DATES, st.sampled_from(["id", "en", "en_us", "dmy_slash", "dmy_dot", "iso"]))
def test_written_interview_dates_parse_back_exactly(d, style):
    text = {
        "id": f"{d.day} {MONTHS_ID[d.month - 1]} {d.year}",
        "en": f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}",
        "en_us": f"{MONTHS_EN[d.month - 1]} {d.day}, {d.year}",
        "dmy_slash": f"{d.day:02d}/{d.month:02d}/{d.year}",
        "dmy_dot": f"{d.day:02d}.{d.month:02d}.{d.year}",
        "iso": d.isoformat(),
    }[style]
    msg = f"Kami mengundang Anda interview pada {text} pukul 10.00 WIB."
    assert _parse_message_date(msg, msg.lower(), datetime(2026, 1, 1, 9, 0)) == d.isoformat()


@given(st.integers(min_value=0, max_value=23), st.integers(min_value=0, max_value=59), st.sampled_from(["WIB", "WITA", "WIT"]))
def test_interview_times_parse_back_with_their_zone(h, m, zone):
    hhmm, tz = _parse_message_time(f"interview pukul {h:02d}.{m:02d} {zone}".lower())
    assert (hhmm, tz) == (f"{h:02d}:{m:02d}", zone)
