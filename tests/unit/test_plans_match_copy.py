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
    assert f"({cap}x/hari)" in landing["id"] and f"({cap}x/day)" in landing["en"]


@pytest.mark.parametrize("tier", ["PRO", "VIP"])
def test_platinum_and_vip_copy_match_the_server(landing, tier):
    js, li, gl = _caps(tier)
    quota = TIER_LIMITS[tier]["daily_quota"]
    assert f"kuota hingga {quota}/hari (JS {js} · LI {li} · GL {gl})" in landing["id"]
    assert f"up to {quota}/day (JS {js} · LI {li} · GL {gl})" in landing["en"]
    cap = TIER_LIMITS[tier]["gemini_daily_cap"]
    assert f"({cap}x/hari)" in landing["id"] and f"({cap}x/day)" in landing["en"]


@pytest.mark.parametrize("lang,per_day,js_word,gl_word", [("id", "lamaran otomatis per hari", "maks", "Glints"), ("en", "auto-applies per day", "max", "Glints")])
def test_pricing_page_copy_matches_the_server(lang, per_day, js_word, gl_word):
    text = _text(auth_pages.render_pricing_page(user_info=None, lang=lang))
    for tier in ("STANDAR", "PRO", "VIP"):
        quota = TIER_LIMITS[tier]["daily_quota"]
        phrases = [f"{quota} {per_day}", f"{quota} automated applications per day"]
        assert any(p in text for p in phrases), (lang, tier)
    for tier in ("PRO", "VIP"):
        js, li, gl = _caps(tier)
        assert f"(JS {js_word} {js} · LI {li} · {gl_word} {gl})" in text, (lang, tier)
    vip_cap = TIER_LIMITS["VIP"]["gemini_daily_cap"]
    assert (f"({vip_cap}x/hari)" if lang == "id" else f"({vip_cap}x/day)") in text
