"""The plan limits shown to customers must be the limits the server enforces."""
import re

import pytest

from core import auth_pages, landing_page, landing_page_en
from domain.entitlements import TIER_LIMITS


def _text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html).replace("&middot;", "·").replace("&amp;", "&"))


def _caps(tier):
    c = TIER_LIMITS[tier]["portal_daily_caps"]
    return c["jobstreet"], c["linkedin"], c["glints"]


@pytest.fixture(scope="module")
def landing():
    return {"id": _text(landing_page.render_landing_page("id")), "en": _text(landing_page_en.render_landing_page_en())}


def test_gold_copy_matches_the_server(landing):
    js, li, gl = _caps("STANDAR")
    cap = TIER_LIMITS["STANDAR"]["gemini_daily_cap"]
    assert f"JobStreet ({js}), LinkedIn ({li}), Glints ({gl})" in landing["id"]
    assert f"JobStreet ({js}), LinkedIn ({li}), Glints ({gl})" in landing["en"]
    assert f"({cap}x AI/hari, dibagi semua fitur AI)" in landing["id"]
    assert f"({cap} AI calls/day, shared by all AI features)" in landing["en"]


@pytest.mark.parametrize("tier", ["PRO"])
def test_platinum_copy_matches_the_server(landing, tier):
    js, li, gl = _caps(tier)
    quota = TIER_LIMITS[tier]["daily_quota"]
    assert f"kuota hingga {quota}/hari (JS {js} · LI {li} · GL {gl})" in landing["id"]
    assert f"up to {quota}/day (JS {js} · LI {li} · GL {gl})" in landing["en"]
    cap = TIER_LIMITS[tier]["gemini_daily_cap"]
    assert f"({cap}x/hari)" in landing["id"] and f"({cap}x/day)" in landing["en"]


@pytest.mark.parametrize("lang,per_day,js_word,gl_word", [("id", "lamaran otomatis per hari", "maks", "Glints"), ("en", "auto-applies per day", "max", "Glints")])
def test_pricing_page_copy_matches_the_server(lang, per_day, js_word, gl_word):
    text = _text(auth_pages.render_pricing_page(user_info=None, lang=lang))
    for tier in ("STANDAR", "PRO"):
        quota = TIER_LIMITS[tier]["daily_quota"]
        phrases = [f"{quota} {per_day}", f"{quota} automated applications per day"]
        assert any(p in text for p in phrases), (lang, tier)
    js, li, gl = _caps("PRO")
    assert f"(JS {js_word} {js} · LI {li} · {gl_word} {gl})" in text, lang


# ---- features sold per plan --------------------------------------------------------------------------
def test_interview_ai_is_a_platinum_feature_everywhere():
    assert [t for t in ("STANDAR", "PRO", "VIP") if TIER_LIMITS[t]["can_interview_ai"]] == ["PRO", "VIP"]
    assert not TIER_LIMITS["TRIAL"]["can_interview_ai"] and not TIER_LIMITS["UNPAID"]["can_interview_ai"]


def test_platinum_does_not_sell_extension_features_that_every_plan_gets(landing):
    # Red Flag, Salary Guard and Auto-Learn run in the extension for everyone; the server cannot gate them.
    for lang, text in landing.items():
        assert "Red Flag JD Detector · Smart Salary Guard · Auto-Learn" not in text, lang
    pricing = _text(auth_pages.render_pricing_page(user_info=None, lang="id"))
    assert "Red Flag JD Detector" not in pricing and "Auto-Learn" not in pricing


def test_gold_copy_says_the_gemini_calls_are_shared(landing):
    assert "dibagi semua fitur AI" in landing["id"] and "shared by all AI features" in landing["en"]


def test_the_refusal_names_the_cheapest_plan_that_has_the_feature():
    from domain.entitlements import ensure_feature, get_tier_policy, lowest_plan_with
    from domain.exceptions import FeatureNotInPlanError
    assert lowest_plan_with("can_excel_fill") == "Gold" and lowest_plan_with("can_interview_ai") == "Platinum"
    with pytest.raises(FeatureNotInPlanError, match="mulai Paket Platinum"):
        ensure_feature(get_tier_policy({"id": "u", "tier": "STANDAR"}), "can_interview_ai", "Latihan Interview AI (STAR)")
    with pytest.raises(FeatureNotInPlanError, match="mulai Paket Gold"):
        ensure_feature(get_tier_policy({"id": "u", "tier": "UNPAID"}), "can_excel_fill", "Isi Biodata Excel HRD")


# ---- VIP is announced, not sold ----------------------------------------------------------------------
@pytest.fixture(scope="module")
def public_pages():
    from core import legal_pages
    pages = {f"landing-{l}": t for l, t in {"id": _text(landing_page.render_landing_page("id")), "en": _text(landing_page_en.render_landing_page_en())}.items()}
    for lang in ("id", "en"):
        pages[f"pricing-{lang}"] = _text(auth_pages.render_pricing_page(user_info=None, lang=lang))
        pages[f"register-{lang}"] = _text(auth_pages.render_register_page(lang=lang))
    pages["terms"] = _text(legal_pages.render_terms_of_service_page(lang="id"))
    return pages


def test_public_pages_never_quote_a_vip_price_or_promise_one_to_one_coaching(public_pages):
    for name, text in public_pages.items():
        assert "149.000" not in text and "149,000" not in text and "149rb" not in text and "149k" not in text, name
        assert "1-on-1" not in text and "Coaching" not in text and "coaching" not in text, name
        assert "Terima Beres" not in text and "Done-For-You" not in text, name


def test_public_pages_say_vip_is_coming_soon(public_pages):
    for name in ("landing-id", "pricing-id", "register-id"):
        assert "Segera" in public_pages[name], name
    for name in ("landing-en", "pricing-en", "register-en"):
        assert "Coming" in public_pages[name] or "Soon" in public_pages[name], name


def test_vip_cannot_be_bought_under_any_catalog_name():
    from domain.billing import OFFICIAL_PRICES, plan_name_to_tier, quote_plan
    from domain.exceptions import PlanNotAvailableError
    vip_names = [n for n in OFFICIAL_PRICES if plan_name_to_tier(n) == "VIP"]
    assert vip_names
    for name in vip_names:
        with pytest.raises(PlanNotAvailableError):
            quote_plan(name, "UNPAID")


def test_an_admin_can_still_grant_vip_and_the_entitlements_stay_defined():
    assert TIER_LIMITS["VIP"]["daily_quota"] == 90 and TIER_LIMITS["VIP"]["can_gemini_ai"]
    from domain.billing import tier_for_plan
    assert tier_for_plan("Paket VIP") == "VIP"  # an invoice issued before the change is still honoured


def test_the_old_vip_checkout_links_are_gone():
    from core import landing_page, landing_page_en
    for html in (landing_page.render_landing_page("id"), landing_page_en.render_landing_page_en(), auth_pages.render_pricing_page(user_info=None, lang="id")):
        assert "openCheckoutModal('VIP'" not in html and "openQrisModal('VIP'" not in html and "plan=VIP" not in html


def test_the_coming_soon_card_has_its_layout_rule():
    for html in (landing_page.render_landing_page("id"), landing_page_en.render_landing_page_en()):
        assert 'class="price-card price-card-soon"' in html and ".price-card.price-card-soon" in html
