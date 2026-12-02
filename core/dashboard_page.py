#!/usr/bin/env python3
"""
core/dashboard_page.py
Karivio — Asisten Karier & Tracker Lamaran AI Otomatis.
Desain manusiawi, profesional, dan elegan:
- Bebas dari istilah robotik / klise AI (tidak ada black terminal hacker, daemon buzzwords, atau dry-run nerd jargon).
- Disiplin Desain Obsidian Luxury (#0f172a, #ffffff, #f8fafc, #10b981).
- Dual View: Tabel Rinci & Kanban Board Interaktif.
- Slide-over Drawer untuk detail lowongan & pesan follow-up WhatsApp.
- Riwayat aktivitas ekstensi dalam bentuk kartu timeline yang nyaman dibaca.
"""

from core.templating import render_template
from typing import Optional, Dict, Any

def _hot_reload_excel_support():
    try:
        import sys, importlib
        if "core.excel_filler" in sys.modules:
            importlib.reload(sys.modules["core.excel_filler"])
        else:
            import core.excel_filler  # noqa
    except Exception:
        pass

_hot_reload_excel_support()

def get_dashboard_html(user: Optional[Dict[str, Any]] = None) -> str:
    _hot_reload_excel_support()
    from core.authz import get_tier_policy
    policy = get_tier_policy(user)
    user_name = user.get("full_name", "Pengguna Karivio") if user else "Pengguna Karivio"
    user_initials = "".join([w[0] for w in user_name.split()[:2]]).upper() if user_name else "PK"
    tier_badge = policy["label"]
    user_headline = (user.get("headline") if user else "") or "Pencari Kerja Aktif"
    daily_quota = str(policy["daily_quota"])
    default_email = "".join(["user", "@", "karivio.id"])
    user_email = (user.get("email") if user else None) or default_email

    user_first_name = (user_name.split()[0] if user_name and user_name.split() else "Kandidat")
    return render_template(
        "pages/dashboard.html",
        user_full_name=user_name,
        user_first_name=user_first_name,
        user_initials=user_initials,
        user_tier_badge=tier_badge,
        user_tier_code=str(policy.get("tier", "UNPAID")),
        user_can_interview_ai=bool(policy.get("can_interview_ai")),
        user_email=user_email,
        user_headline=user_headline,
        user_daily_quota=daily_quota,
    )
