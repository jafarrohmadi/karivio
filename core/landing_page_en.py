#!/usr/bin/env python3
"""
core/landing_page_en.py
Karivio — "We Apply. You Interview." (World-Class Redesign - English Version)
Layout: Asymmetric Split Hero + Interactive Chrome Extension Simulator + 4 Metrics + 3-Step Setup + Bento Grid + Comparison Matrix + 3 Paid Tiers + FAQ Accordion + Final CTA.
Strictly Paid / Zero Free Tier.
Strictly Zero Forbidden AI Icons (No ✦, ⚡, ●, sparkles, zap).
"""
from core.templating import render_template

def get_landing_page_html(lang: str = "en") -> str:
    return render_landing_page_en()

def render_landing_page_en() -> str:
    return render_template("pages/landing_en.html")
