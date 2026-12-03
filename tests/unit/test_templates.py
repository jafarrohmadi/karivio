import re

import pytest

from core.templating import _env, render_template

USER = {"full_name": "Budi Santoso", "email": "budi@karivio.test", "tier": "STANDAR", "headline": "Staff Finance"}
EVIL = {"full_name": "</script><script>alert(1)</script>", "email": "x'\"@e.com", "tier": "STANDAR",
        "headline": "<img src=x onerror=alert(2)>"}


def test_every_template_compiles():
    names = _env.list_templates(extensions=["html"])
    assert len(names) >= 17
    for name in names:
        _env.get_template(name)


def test_missing_variable_is_an_error_not_an_empty_string():
    with pytest.raises(Exception):
        render_template("auth/reset_password.html")


def _pages():
    from core import admin_page, auth_pages, blog_pages, landing_page, landing_page_en, legal_pages
    from core.dashboard_page import get_dashboard_html
    article = blog_pages.ARTICLES[0]
    related = [a for a in blog_pages.ARTICLES if a["slug"] != article["slug"]][:3]
    return {
        "login-id": auth_pages.render_login_page(lang="id"),
        "login-en": auth_pages.render_login_page(lang="en"),
        "register": auth_pages.render_register_page(lang="id"),
        "pricing": auth_pages.render_pricing_page(user_info=USER, lang="id"),
        "forgot": auth_pages.render_forgot_password_page(),
        "reset": auth_pages.render_reset_password_page(token="abc"),
        "privacy": legal_pages.render_privacy_policy_page(lang="id"),
        "terms": legal_pages.render_terms_of_service_page(lang="en"),
        "blog-index": blog_pages.render_blog_index_page(),
        "blog-detail": blog_pages.render_blog_detail_page(article, related),
        "landing-id": landing_page.render_landing_page("id"),
        "landing-en": landing_page_en.render_landing_page_en(),
        "admin": admin_page.get_admin_html(),
        "dashboard": get_dashboard_html(user=USER),
    }


def test_all_pages_render_complete_documents_without_leftover_placeholders():
    for name, html in _pages().items():
        assert html.lstrip().lower().startswith("<!doctype html"), name
        assert html.rstrip().endswith("</html>"), name
        assert "{{" not in html and "{%" not in html, f"{name}: unrendered Jinja"
        assert not re.search(r"__USER_[A-Z_]+__", html), f"{name}: unreplaced placeholder"


def test_dashboard_shows_the_users_name():
    from core.dashboard_page import get_dashboard_html
    html = get_dashboard_html(user=USER)
    assert "Budi Santoso" in html and "Selamat Datang Kembali, Budi" in html


def test_dashboard_escapes_user_controlled_values():
    from core.dashboard_page import get_dashboard_html
    html = get_dashboard_html(user=EVIL)
    assert "<script>alert(1)" not in html
    assert "<img src=x onerror" not in html
    assert "&lt;/script&gt;" in html            # escaped in HTML text
    assert "\\u003c/script\\u003e" in html       # JSON-escaped inside the JS string


def test_reset_token_is_escaped_in_the_attribute():
    from core.auth_pages import render_reset_password_page
    html = render_reset_password_page(token="a&b'c")
    assert 'value="a&amp;b&#39;c"' in html


def test_pricing_page_switches_language_labels():
    from core.auth_pages import render_pricing_page
    assert "Main Menu" in render_pricing_page(user_info=None, lang="en")
    assert "Menu Utama" in render_pricing_page(user_info=None, lang="id")


def test_cv_template_escapes_candidate_text():
    from core.cv_tailor import render_ats_cv_html
    html = render_ats_cv_html({"personal_info": {"full_name": "A <b>B</b>"}}, {"headline": "x & y"}, "resume_com")
    assert "A &lt;b&gt;B&lt;/b&gt;" in html
    assert "x &amp; y" in html


def test_dashboard_only_auto_generates_interview_prep_for_plans_that_include_it():
    from core.dashboard_page import get_dashboard_html
    free = get_dashboard_html(user={**USER, "tier": "UNPAID"})
    paid = get_dashboard_html(user={**USER, "tier": "PRO"})
    assert "const USER_CAN_INTERVIEW_AI = false;" in free
    assert "const USER_CAN_INTERVIEW_AI = true;" in paid
    assert "!interviewPrepInitialized && USER_CAN_INTERVIEW_AI" in free


# --- Landing page weight and public assets ---------------------------------

def _landing_pages():
    from core import landing_page, landing_page_en
    return {"id": landing_page.render_landing_page("id"), "en": landing_page_en.render_landing_page_en()}


def test_landing_html_stays_light():
    for lang, html in _landing_pages().items():
        assert len(html.encode()) < 150_000, f"landing-{lang} is {len(html.encode())} bytes"


def test_landing_has_no_large_inline_raster_images():
    for lang, html in _landing_pages().items():
        for m in re.finditer(r"data:image/(?:jpeg|png|webp);base64,([A-Za-z0-9+/=]+)", html):
            assert len(m.group(1)) < 5_000, f"landing-{lang}: inline raster image over 5 KB"


def test_landing_images_point_to_existing_files():
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for lang, html in _landing_pages().items():
        srcs = re.findall(r'src="(/static/landing/[^"]+)"', html)
        assert len(srcs) == 4, f"landing-{lang}: expected 4 screenshots, got {len(srcs)}"
        for src in srcs:
            assert os.path.isfile(os.path.join(root, src.lstrip("/"))), src


def test_landing_does_not_load_inter_font():
    for lang, html in _landing_pages().items():
        assert "family=Inter" not in html, lang


def _asgi_get(app, path):
    import asyncio

    async def run():
        sent = []
        scope = {"type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1", "method": "GET",
                 "scheme": "http", "path": path, "raw_path": path.encode(), "query_string": b"",
                 "headers": [(b"host", b"testserver")], "client": ("127.0.0.1", 1), "server": ("testserver", 80)}

        messages = [{"type": "http.request", "body": b"", "more_body": False}]

        async def receive():
            return messages.pop(0) if messages else {"type": "http.disconnect"}

        async def send(message):
            sent.append(message)

        await app(scope, receive, send)
        start = next(m for m in sent if m["type"] == "http.response.start")
        return start["status"], {k.decode().lower(): v.decode() for k, v in start["headers"]}

    return asyncio.run(run())


def test_webp_is_served_as_an_image_even_without_the_os_mime_table():
    """python:slim has no /etc/mime.types and an older built-in table, so production answered octet-stream."""
    import os
    import subprocess
    import sys
    code = (
        "import mimetypes\n"
        "mimetypes.init(files=[])\n"
        "mimetypes.types_map.pop('.webp', None); mimetypes.common_types.pop('.webp', None)\n"
        "import server\n"
        "print(mimetypes.guess_type('kanban-en.webp')[0])\n"
    )
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, timeout=90,
                         env={**os.environ, "PYTHONPATH": root})
    assert out.stdout.strip().splitlines()[-1] == "image/webp", out.stderr[-400:]


def test_static_landing_route_serves_images_with_cache_and_hides_other_static_files():
    from server import app
    status, headers = _asgi_get(app, "/static/landing/tracker-id.webp")
    assert status == 200
    assert headers["content-type"] == "image/webp"
    assert "max-age" in headers["cache-control"]
    assert _asgi_get(app, "/static/templates/Formulir_Biodata_Pelamar_Karivio.xlsx")[0] == 404
    assert _asgi_get(app, "/static/landing/../templates/Formulir_Biodata_Pelamar_Karivio.xlsx")[0] == 404


# --- Landing hero: tagline, copy language, phone flow ----------------------

def test_landing_keeps_the_brand_tagline_in_the_hero_h1():
    for lang, html in _landing_pages().items():
        assert re.search(r"<h1>We Apply\. <span>You Interview\.</span></h1>", html), lang


def test_landing_hero_subtitle_matches_page_language():
    pages = _landing_pages()
    assert "We help you land your dream job faster" not in pages["id"]
    assert "Karivio mengisi dan mengirim lamaran" in pages["id"]
    assert "Karivio fills in and submits applications" in pages["en"]


def test_landing_hero_has_one_primary_and_one_secondary_cta():
    pages = _landing_pages()
    assert "Coba Gratis 7 Hari" in pages["id"] and "Try Free for 7 Days" in pages["en"]
    for lang, html in pages.items():
        hero = html[html.index('class="hc-btns"'):html.index('class="hc-bezel"')]
        assert len(re.findall(r'<a href="[^"]*" class="btn btn-(?:primary|ghost)"', hero)) == 2, lang


def test_landing_hero_keeps_its_scenery_backdrop():
    # The owner asked for the hero scenery and orbs back (3 Dec); it is decorative and aria-hidden.
    for lang, html in _landing_pages().items():
        assert 'class="hero-scenery" aria-hidden="true"' in html and "hero-orb-1" in html and "scenery-sky-svg" in html, lang


def test_landing_offers_laptop_hint_and_share_buttons_for_phone_visitors():
    for lang, html in _landing_pages().items():
        assert "hc-device-note" in html and "js-share-wa" in html and "js-copy-link" in html, lang
    assert "location.origin + '/register'" in _landing_pages()["id"]
    assert "location.origin + '/en/register'" in _landing_pages()["en"]


def test_landing_keeps_login_button_visible_on_tablets():
    for lang, html in _landing_pages().items():
        assert ".nav-island-container .nav-actions .btn-ghost { display: none; }" not in html, lang


# --- Landing nav and hero simulator ----------------------------------------

def test_landing_nav_has_scrollspy_and_accessible_menu_toggle():
    for lang, html in _landing_pages().items():
        assert ".nav-link.is-active" in html and "aria-current" in html, lang
        assert 'aria-expanded="false" aria-controls="mobileMenu"' in html, lang
        assert "e.key === 'Escape'" in html and "closest('#topNav')" in html, lang


def test_landing_scrollspy_targets_exist_in_the_page():
    for lang, html in _landing_pages().items():
        nav = html[html.index('<nav class="nav-links"'):html.index("</nav>")]
        for target in re.findall(r'href="#([^"]+)"', nav):
            assert f'id="{target}"' in html, f"{lang}: nav link #{target} has no section"


def test_landing_hero_simulator_keeps_the_scan_animation_and_counter_in_sync():
    for lang, html in _landing_pages().items():
        assert '<div class="hc-laser"></div>' in html and "@keyframes hcScan" in html, lang
        assert html.count("sent = HC_PORTALS[") == 2, lang


# --- Landing cleanup --------------------------------------------------------

def _landing_css(html):
    return re.sub(r"/\*.*?\*/", "", re.search(r"<style>(.*?)</style>", html, re.S).group(1), flags=re.S)


def test_landing_css_braces_are_balanced():
    for lang, html in _landing_pages().items():
        css = _landing_css(html)
        assert css.count("{") == css.count("}"), lang


def test_landing_css_classes_that_the_page_toggles_at_runtime_still_exist():
    for lang, html in _landing_pages().items():
        css = _landing_css(html)
        for cls in ("hc-filling", "hc-ok", "hc-ai", "is-new", "just-done", "type-caret", "is-active", "is-open", "revealed", "will-reveal"):
            assert f".{cls}" in css, f"{lang}: .{cls} lost its CSS"


def test_landing_has_no_dead_simulator_code_or_hero_scenery_css():
    for lang, html in _landing_pages().items():
        for dead in ("simFeeds", "switchSimTab", ".sim-feed", ".hero-grid"):
            assert dead not in html, f"{lang}: {dead}"


def test_landing_referral_section_has_no_inline_styles():
    for lang, html in _landing_pages().items():
        section = re.search(r'<section id="referral".*?</section>', html, re.S).group(0)
        assert "style=" not in section and "!important" not in section, lang


def test_landing_marquee_label_does_not_read_as_a_partnership_claim():
    pages = _landing_pages()
    assert "Lowongan dari berbagai industri" in pages["id"] and "Pengguna kami melamar" not in pages["id"]
    assert "Jobs across industries" in pages["en"] and "Our users apply to companies" not in pages["en"]


def test_landing_and_dashboard_show_no_real_employer_brands():
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[2] / "templates" / "pages"
    for name in ("landing_id.html", "landing_en.html", "dashboard.html"):
        html = (root / name).read_text(encoding="utf-8")
        for brand in ("Astra", "Unilever", "Tokopedia", "Gojek", "Shopee", "Traveloka", "Telkom", "Grab Indonesia",
                      "Indofood", "Halodoc", "Kalbe", "Blibli", "Ruangguru", "Xendit", "Kopi Kenangan", "Bank Mandiri (Persero)"):
            assert brand not in html, f"{name}: {brand}"


# --- Landing: no decorative backdrops, final CTA goes to sign-up ------------

def test_landing_section_backdrops_are_decorative_only():
    for lang, html in _landing_pages().items():
        assert html.count('class="sec-scenery-bg" aria-hidden="true"') == 2, lang
        assert 'class="cta-scenery-svg"' in html and 'aria-hidden="true"' in html.split('class="cta-scenery-svg"')[1][:400], lang


def test_landing_final_cta_sends_new_visitors_to_register_not_login():
    pages = _landing_pages()
    assert re.search(r'<a href="/register" class="btn btn-primary btn-lg">', pages["id"])
    assert re.search(r'<a href="/en/register" class="btn btn-primary btn-lg">', pages["en"])


# --- Landing: no claims the product cannot back up -------------------------

def test_landing_makes_no_absolute_account_safety_or_user_count_claims():
    banned = ("100% Bebas Blokir", "Ya, 100% aman", "Zero-Ban", "ribuan pencari kerja",
              "100% Ban-Proof", "Yes, 100% safe", "Join thousands")
    for lang, html in _landing_pages().items():
        for phrase in banned:
            assert phrase not in html, f"{lang}: {phrase}"


def test_landing_faq_tells_visitors_automation_is_not_risk_free():
    pages = _landing_pages()
    assert "Tidak ada otomasi yang 100% bebas risiko" in pages["id"] and "Mode Copilot" in pages["id"]
    assert "No automation is 100% risk-free" in pages["en"] and "Copilot Mode" in pages["en"]


def test_blog_does_not_promise_zero_ban():
    from core import blog_pages
    for article in blog_pages.ARTICLES:
        html = blog_pages.render_blog_detail_page(article, [])
        assert "Zero-Ban" not in html, article["slug"]
