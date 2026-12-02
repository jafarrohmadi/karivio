#!/usr/bin/env python3
"""
core/admin_page.py
Dashboard Admin Mini (/admin) Karivio — Pantau user baru, omzet, & 1-klik Approve pembayaran manual.
"""
from core.templating import render_template


def get_admin_html() -> str:
    return render_template("pages/admin.html")
