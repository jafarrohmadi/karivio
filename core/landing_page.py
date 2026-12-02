#!/usr/bin/env python3
"""
core/landing_page.py
Karivio — "We Apply. You Interview." (World-Class Redesign)
Layout: Asymmetric Split Hero + Interactive Chrome Extension Simulator + 4 Metrics + 3-Step Setup + Bento Grid + Comparison Matrix + 3 Paid Tiers + FAQ Accordion + Final CTA.
Strictly Paid / Zero Free Tier.
Strictly Zero Forbidden AI Icons (No ✦, ⚡, ●, sparkles, zap).
"""
from core.templating import render_template

def render_landing_page(lang: str = "id") -> str:
    try:
        import sys, importlib
        if "core.excel_filler" in sys.modules:
            importlib.reload(sys.modules["core.excel_filler"])
    except Exception:
        pass
    if str(lang).lower().startswith("en"):
        import importlib
        try:
            import core.landing_page_en as landing_page_en
        except ImportError:
            import autoapply.core.landing_page_en as landing_page_en
        importlib.reload(landing_page_en)
        return landing_page_en.render_landing_page_en()
    return _render_landing_page_id()

def get_landing_page_html(lang: str = "id") -> str:
    return render_landing_page(lang=lang)

def _render_landing_page_id() -> str:
    return render_template("pages/landing_id.html")
