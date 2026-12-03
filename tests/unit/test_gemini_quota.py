import json
from types import SimpleNamespace

import pytest

import core.ai_drafter as ai
from domain.entitlements import TIER_LIMITS, get_tier_policy
from infrastructure.rate_limit import InMemoryRateStore

KEY = "a-long-enough-test-key"


class _Reply:
    def __init__(self, text):
        self.text = text

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return json.dumps({"candidates": [{"content": {"parts": [{"text": self.text}]}}]}).encode()


@pytest.fixture
def gemini(monkeypatch):
    """A fresh counter store, no cache, no session, and a fake network."""
    calls = []
    monkeypatch.setattr(ai, "rate_store", InMemoryRateStore())
    monkeypatch.setattr(ai, "_GEMINI_CACHE", {})
    monkeypatch.setattr(ai, "GEMINI_GLOBAL_DAILY_CAP", 10_000)
    ai.bind_ai_caller(None, None)

    def fake_urlopen(req, timeout=0):
        calls.append(req)
        return _Reply(fake_urlopen.reply)

    fake_urlopen.reply = "ok"
    monkeypatch.setattr(ai.urllib.request, "urlopen", fake_urlopen)
    gemini_state = SimpleNamespace(calls=calls, net=fake_urlopen)
    yield gemini_state
    ai.bind_ai_caller(None, None)


def ask(i, **kw):
    return ai.call_gemini_api(KEY, f"prompt {i}", **kw)


def spend(n, **kw):
    return [ask(i, **kw) for i in range(n)]


# ---- the caps come from the plans --------------------------------------------------------------------
def test_every_plan_has_a_gemini_cap_and_only_plans_with_ai_can_spend_it():
    for tier, policy in TIER_LIMITS.items():
        assert "gemini_daily_cap" in policy, tier
        assert (policy["gemini_daily_cap"] > 0) == policy["can_gemini_ai"], tier
    assert {t: TIER_LIMITS[t]["gemini_daily_cap"] for t in ("STANDAR", "PRO", "VIP")} == {"STANDAR": 10, "PRO": 80, "VIP": 150}


@pytest.mark.parametrize("tier,cap", [("STANDAR", 10), ("PRO", 80), ("VIP", 150)])
def test_a_user_gets_exactly_the_daily_calls_of_their_plan(gemini, tier, cap):
    ai.bind_ai_caller("u1", tier)
    results = spend(cap + 1)
    assert results[:cap] == ["ok"] * cap and results[cap] is None
    assert len(gemini.calls) == cap


@pytest.mark.parametrize("tier", ["TRIAL", "UNPAID", "FREE", "something-else"])
def test_plans_without_ai_never_reach_gemini(gemini, tier):
    ai.bind_ai_caller("u1", tier)
    assert ask(0) is None and gemini.calls == []


def test_a_call_with_no_known_user_never_reaches_gemini(gemini):
    assert ask(0) is None and gemini.calls == []
    assert ask(1, tier="VIP") is None and gemini.calls == []  # a plan without a user is not enough


# ---- who the call belongs to -------------------------------------------------------------------------
def test_the_session_plan_wins_over_a_plan_passed_by_the_caller(gemini):
    ai.bind_ai_caller("u1", "STANDAR")
    results = spend(11, tier="VIP")
    assert results[9] == "ok" and results[10] is None


def test_a_call_for_another_user_uses_that_users_own_plan(gemini):
    ai.bind_ai_caller("u1", "STANDAR")
    assert ask(0, user_id="u2", tier="PRO") == "ok"
    assert ai.rate_store.count("gemini:u:u2", 86400) == 1 and ai.rate_store.count("gemini:u:u1", 86400) == 0


def test_users_are_counted_separately(gemini):
    ai.bind_ai_caller("u1", "STANDAR")
    assert spend(10) == ["ok"] * 10 and ask(99) is None
    ai.bind_ai_caller("u2", "STANDAR")
    assert ask(100) == "ok"


def test_the_expiry_aware_plan_is_what_gets_bound(gemini):
    from core import deps
    users = {
        "paid": {"id": "u1", "tier": "PRO", "subscription_expires_at": "2999-01-01T00:00:00"},
        "expired": {"id": "u2", "tier": "PRO", "subscription_expires_at": "2000-01-01T00:00:00"},
    }
    deps.db = SimpleNamespace(sessions=SimpleNamespace(get_session_user=lambda token: users.get(token)))
    request = lambda token: SimpleNamespace(cookies={"karivio_session": token} if token else {}, headers={})  # noqa: E731
    try:
        assert deps.get_current_user(request("paid"))["id"] == "u1"
        assert ai._AI_CALLER.get() == ("u1", "PRO")
        deps.get_current_user(request("expired"))
        assert ai._AI_CALLER.get() == ("u2", "UNPAID")
        assert ask(0) is None  # an expired PRO plan has no AI
        assert deps.get_current_user(request(None)) is None and ai._AI_CALLER.get() is None
    finally:
        from core.database import db as real_db
        deps.db = real_db


# ---- global cap and cache ----------------------------------------------------------------------------
def test_the_global_cap_stops_everyone_and_does_not_spend_the_users_quota(gemini, monkeypatch):
    monkeypatch.setattr(ai, "GEMINI_GLOBAL_DAILY_CAP", 3)
    ai.bind_ai_caller("u1", "PRO")
    assert spend(3) == ["ok"] * 3 and ask(9) is None
    assert ai.rate_store.count("gemini:u:u1", 86400) == 3


def test_a_cached_answer_does_not_use_quota(gemini):
    ai.bind_ai_caller("u1", "STANDAR")
    assert [ai.call_gemini_api(KEY, "same prompt") for _ in range(25)] == ["ok"] * 25
    assert len(gemini.calls) == 1 and ai.rate_store.count("gemini:u:u1", 86400) == 1


def test_counters_live_in_the_shared_rate_store():
    import core.ratelimit
    assert ai.rate_store is core.ratelimit.rate_store


# ---- the features that used to skip the per-user cap --------------------------------------------------
def test_cv_tailoring_is_counted_against_the_plan(gemini):
    from core.cv_tailor import _enhance_with_gemini
    gemini.net.reply = json.dumps({"headline": "Finance Staff", "summary": "Ringkasan profesional yang cukup panjang untuk lolos.", "experiences": []})
    ai.bind_ai_caller("u1", "STANDAR")
    tailored = {"headline": "h", "summary": "s", "experiences": []}
    used = [_enhance_with_gemini(KEY, f"Role {i}", "PT X", "Deskripsi lowongan", ["excel"], tailored)[1] for i in range(11)]
    assert used == [True] * 10 + [False]


def test_screening_answers_are_counted_against_the_plan(gemini):
    ai.bind_ai_caller("u1", "STANDAR")
    profile = {"personal_info": {"full_name": "Budi"}, "skills": ["Excel"]}
    providers = [ai.generate_ai_draft_answer(f"Pertanyaan nomor {i}?", profile=profile, api_key=KEY, user_id="u1").get("provider", "") for i in range(11)]
    assert sum("Gemini" in p for p in providers) == 10 and "Gemini" not in providers[10]


def test_a_vip_email_draft_is_not_capped_at_the_gold_limit(gemini):
    import core.email_apply as email_apply
    gemini.net.reply = json.dumps({"to_email": "hr@x.id", "title": "Staff", "company": "PT X", "subject": "Lamaran", "body": "Isi surat"})
    ai.bind_ai_caller("u1", "VIP")
    engines = [email_apply.draft_email_application(job_text=f"Dibutuhkan Staff {i} di PT X, kirim CV ke hr@x.id", profile={}, api_key=KEY,
                                                   user_id="u1", use_gemini=True)["engine"] for i in range(12)]
    assert engines == ["gemini"] * 12
