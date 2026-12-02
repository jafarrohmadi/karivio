import io
import json

import pytest

from domain import jobs as dj
from services import job_discovery as jd


# ---- area filter -----------------------------------------------------------

@pytest.mark.parametrize("job_loc,target,strict,expected", [
    ("Jakarta Selatan", "Jakarta Raya", True, True),
    ("Bandung", "Jakarta Raya", True, False),
    ("Bandung", "Jakarta Raya", False, True),
    ("Bekasi", "Jabodetabek", True, True),
    ("Surabaya", "Surabaya", True, True),
    ("", "Jakarta", True, True),
    ("Medan", "Indonesia", True, True),
    ("Medan", "Jakarta, Medan", True, True),
])
def test_matches_area_filter(job_loc, target, strict, expected):
    assert dj.matches_area_filter(job_loc, target, strict_area=strict) is expected


# ---- scoring ---------------------------------------------------------------

def test_scoring_adds_platform_score_and_label_and_orders_by_recency():
    corpus = "finance accounting tax staff admin"
    jobs = [
        {"job_id": "1", "title": "Finance Staff", "listed_at": "2026-01-02"},
        {"job_id": "2", "title": "Tax Accounting Admin", "listed_at": "2026-01-03"},
    ]
    ranked = dj.score_and_rank_jobs(jobs, corpus)
    assert [j["job_id"] for j in ranked] == ["2", "1"]
    assert all(j["platform"] == "JobStreet" for j in ranked)
    assert all(58 <= j["match_score"] <= 96 for j in ranked)
    assert ranked[0]["match_label"] == "Sangat Cocok"


def test_scoring_drops_weak_matches_when_stronger_ones_exist():
    jobs = [
        {"job_id": "1", "title": "Finance Staff", "listed_at": "2026-01-02"},
        {"job_id": "2", "title": "Driver", "listed_at": "2026-01-03"},
    ]
    ranked = dj.score_and_rank_jobs(jobs, "finance staff")
    assert [j["job_id"] for j in ranked] == ["1"]


def test_scoring_empty_input_returns_empty_list():
    assert dj.score_and_rank_jobs([], "anything") == []


# ---- fallback cards --------------------------------------------------------

def test_fallback_cards_cover_three_portals_with_encoded_queries():
    cards = dj.build_fallback_job_cards("Finance & Tax", "Jakarta Selatan", min_salary=5_000_000)
    assert [c["platform"] for c in cards] == ["JobStreet", "LinkedIn", "Glints"]
    assert "Finance%20%26%20Tax" in cards[0]["url"]
    assert "salaryrange=5000000-" in cards[0]["url"]


def test_fallback_cards_omit_salary_filter_below_one_million():
    cards = dj.build_fallback_job_cards("Finance", "Jakarta", min_salary=500_000)
    assert "salaryrange" not in cards[0]["url"]


# ---- live fetch (network mocked) ------------------------------------------

def _item(jid, title, company="PT A", loc="Jakarta Selatan"):
    return {"id": jid, "title": title, "advertiser": {"description": company},
            "locations": [{"label": loc}], "salaryLabel": "Rp 5 jt", "listingDate": "2026-01-01"}


class _FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _patch_api(monkeypatch, items=None, error=None):
    import urllib.request

    def fake_urlopen(req, timeout=0):
        if error:
            raise error
        return _FakeResponse(json.dumps({"data": items or []}).encode())

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)


def test_fetch_filters_duplicates_blacklist_and_blocked_titles(monkeypatch):
    _patch_api(monkeypatch, [
        _item("1", "Finance Staff"),
        _item("2", "Finance Intern"),
        _item("3", "Tax Officer", company="PT Blocked Corp"),
        _item("4", "Accounting"),
        _item("5", "Admin"),
    ])
    jobs = jd.fetch_live_jobstreet_jobs(
        "finance", "Jakarta", blacklist_kws=["blocked"],
        applied_pairs={("admin", "pt a")}, applied_ids={"4"}, limit=10,
    )
    assert [j["job_id"] for j in jobs] == ["1"]
    assert jobs[0]["url"] == "https://id.jobstreet.com/id/job/1"


def test_fetch_respects_limit_and_area(monkeypatch):
    _patch_api(monkeypatch, [_item(str(i), f"Role {i}") for i in range(10)] + [_item("99", "Far Away", loc="Medan")])
    jobs = jd.fetch_live_jobstreet_jobs("role", "Jakarta", [], set(), set(), limit=3)
    assert len(jobs) == 3
    assert "99" not in [j["job_id"] for j in jobs]


def test_fetch_returns_empty_list_when_portal_is_unreachable(monkeypatch):
    _patch_api(monkeypatch, error=OSError("offline"))
    assert jd.fetch_live_jobstreet_jobs("x", "Jakarta", [], set(), set()) == []
