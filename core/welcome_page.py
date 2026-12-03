"""
core/welcome_page.py
First-run page after sign-up: create the vault PIN, upload the CV, then open the dashboard.
"""
from typing import Any, Dict

from core.templating import render_template
from domain.entitlements import get_tier_policy


def render_welcome_page(user: Dict[str, Any], lang: str, vault_enabled: bool, vault_open: bool) -> str:
    is_en = str(lang or "id").lower().startswith("en")
    policy = get_tier_policy(user)
    full_name = (user.get("full_name") or "").strip()
    return render_template(
        "pages/welcome.html",
        is_en=is_en,
        first_name=full_name.split()[0] if full_name else ("there" if is_en else "Kak"),
        vault_enabled=vault_enabled,
        vault_open=vault_open,
        # only a fresh account that never had a trial or a plan is offered the trial here
        offer_trial=policy["tier"] == "UNPAID" and not user.get("subscription_expires_at"),
        app_url="/app?lang=en" if is_en else "/app",
    )
