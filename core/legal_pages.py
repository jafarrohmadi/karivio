#!/usr/bin/env python3
"""
core/legal_pages.py
Kebijakan Privasi (Privacy Policy) & Ketentuan Layanan (Terms of Service)
Sesuai standar Google Chrome Web Store, UU ITE No. 1/2024, dan UU PDP No. 27/2022.
Desain World-Class Agency-Level: 2-Column Asymmetrical Layout, Sticky Navigation Sidebar,
Double-Bezel Trust Cards, dan Cohesive Global Glass Header & Footer.
"""
from core.templating import render_template

def _get_shared_styles() -> str:
    return render_template("legal/styles.html")

def _render_legal_nav(current_page: str = "terms", lang: str = "id") -> str:
    lang = (lang or "id").lower()
    is_en = lang.startswith("en")

    home_url = "/en" if is_en else "/"
    how_url = "/en#how-it-works" if is_en else "/#cara-kerja"
    features_url = "/en#features" if is_en else "/#fitur"
    pricing_url = "/en/pricing" if is_en else "/pricing"
    faq_url = "/en#faq" if is_en else "/#faq"

    id_url = "/terms" if current_page == "terms" else "/privacy"
    en_url = "/en/terms" if current_page == "terms" else "/en/privacy"

    how_label = "How It Works" if is_en else "Cara Kerja"
    features_label = "Features" if is_en else "Fitur"
    pricing_label = "Pricing" if is_en else "Harga"
    faq_label = "FAQ"
    signin_label = "Sign In" if is_en else "Masuk"
    signup_label = "Get Started" if is_en else "Daftar Akun"
    lang_title = "Language" if is_en else "Bahasa / Language"

    return render_template(
        "legal/nav.html",
        en_url=en_url,
        faq_label=faq_label,
        faq_url=faq_url,
        features_label=features_label,
        features_url=features_url,
        home_url=home_url,
        how_label=how_label,
        how_url=how_url,
        id_url=id_url,
        is_en=is_en,
        lang_title=lang_title,
        pricing_label=pricing_label,
        pricing_url=pricing_url,
        signin_label=signin_label,
        signup_label=signup_label,
    )

def render_privacy_policy_page(lang: str = "id") -> str:
    styles = _get_shared_styles()
    nav_html = _render_legal_nav("privacy", lang=lang)
    return render_template(
        "legal/privacy.html",
        nav_html=nav_html,
        styles=styles,
    )

def render_terms_of_service_page(lang: str = "id") -> str:
    styles = _get_shared_styles()
    nav_html = _render_legal_nav("terms", lang=lang)
    return render_template(
        "legal/terms.html",
        nav_html=nav_html,
        styles=styles,
    )
