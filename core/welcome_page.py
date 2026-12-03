"""
core/welcome_page.py
First-run page after sign-up: create the vault PIN, upload the CV, then open the dashboard.
"""
from typing import Any, Dict

from core.templating import render_template
from domain.entitlements import get_tier_policy


PAYABLE_PLANS = {"gold": "Gold", "platinum": "Platinum"}


def render_welcome_page(user: Dict[str, Any], lang: str, vault_enabled: bool, vault_open: bool, plan: str = "") -> str:
    is_en = str(lang or "id").lower().startswith("en")
    policy = get_tier_policy(user)
    full_name = (user.get("full_name") or "").strip()
    plan = (plan or "").strip().lower()
    plan_name = PAYABLE_PLANS.get(plan, "")  # anything else is ignored
    if plan_name:
        finish_url = f"{'/en/pricing' if is_en else '/pricing'}?plan={plan}"
        finish_label = f"Continue to {plan_name} checkout" if is_en else f"Lanjut ke pembayaran {plan_name}"
    else:
        finish_url, finish_label = "", ""
    return render_template(
        "pages/welcome.html",
        is_en=is_en,
        first_name=full_name.split()[0] if full_name else ("there" if is_en else "Kak"),
        vault_enabled=vault_enabled,
        vault_open=vault_open,
        # a fresh account that never had a trial or a plan is offered the trial, unless it came to pay
        offer_trial=not plan_name and policy["tier"] == "UNPAID" and not user.get("subscription_expires_at"),
        app_url="/app?lang=en" if is_en else "/app",
        finish_url=finish_url,
        finish_label=finish_label,
        plan_qs=f"?plan={plan}" if plan_name else "",
        wa_support_url="https://wa.me/" + "62857" + "17361403",  # same support number as the sign-up page
    )
