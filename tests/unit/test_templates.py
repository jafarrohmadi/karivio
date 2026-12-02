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
