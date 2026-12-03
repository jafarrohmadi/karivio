"""
domain/entitlements.py
What each plan includes, how a user's effective plan is derived (including expiry), and the
feature / daily-quota checks. Pure rules: no HTTP types; callers map the errors to status codes.
"""
from datetime import datetime
from typing import Any, Dict, Optional

from domain.exceptions import DailyQuotaReachedError, FeatureNotInPlanError, NoActivePlanError

TIER_LIMITS: Dict[str, Dict[str, Any]] = {
    "UNPAID": {
        "tier": "UNPAID",
        "label": "Belum Aktif",
        "daily_quota": 0,
        "portal_daily_caps": {"jobstreet": 0, "linkedin": 0, "glints": 0},
        "max_cv_variants": 1,
        "can_autopilot": False,
        "can_export_pdf": False,
        "can_interview_ai": False,
        "can_excel_fill": False,
        "can_link_autofill": False,
        "can_gemini_ai": False,
        "gemini_daily_cap": 0,
    },
    "TRIAL": {
        "tier": "TRIAL",
        "label": "TRIAL 7 HARI",
        "daily_quota": 3,
        "portal_daily_caps": {"jobstreet": 2, "linkedin": 2, "glints": 2},
        "max_cv_variants": 1,
        "can_autopilot": True,
        "can_export_pdf": True,
        "can_interview_ai": False,
        "can_excel_fill": False,
        "can_link_autofill": True,
        "can_gemini_ai": False,
        "gemini_daily_cap": 0,
    },
    "STANDAR": {
        "tier": "STANDAR",
        "label": "STANDAR",
        "daily_quota": 30,
        "portal_daily_caps": {"jobstreet": 20, "linkedin": 10, "glints": 10},
        "max_cv_variants": 2,
        "can_autopilot": True,
        "can_export_pdf": True,
        "can_interview_ai": False,
        "can_excel_fill": True,
        "can_link_autofill": True,
        "can_gemini_ai": True,
        "gemini_daily_cap": 10,
    },
    "PRO": {
        "tier": "PRO",
        "label": "PRO",
        "daily_quota": 60,
        "portal_daily_caps": {"jobstreet": 30, "linkedin": 20, "glints": 15},
        "max_cv_variants": 5,
        "can_autopilot": True,
        "can_export_pdf": True,
        "can_interview_ai": True,
        "can_excel_fill": True,
        "can_link_autofill": True,
        "can_gemini_ai": True,
        "gemini_daily_cap": 80,
    },
    "VIP": {
        "tier": "VIP",
        "label": "VIP",
        "daily_quota": 90,
        "portal_daily_caps": {"jobstreet": 40, "linkedin": 30, "glints": 20},
        "max_cv_variants": 5,
        "can_autopilot": True,
        "can_export_pdf": True,
        "can_interview_ai": True,
        "can_excel_fill": True,
        "can_link_autofill": True,
        "can_gemini_ai": True,
        "gemini_daily_cap": 150,
    },
    "ADMIN": {
        "tier": "ADMIN",
        "label": "ADMIN",
        "daily_quota": 500,
        "portal_daily_caps": {"jobstreet": 50, "linkedin": 100, "glints": 100},
        "max_cv_variants": 10,
        "can_autopilot": True,
        "can_export_pdf": True,
        "can_interview_ai": True,
        "can_excel_fill": True,
        "can_link_autofill": True,
        "can_gemini_ai": True,
        "gemini_daily_cap": 500,
    },
}


def normalize_tier(raw_tier: Optional[str]) -> str:
    t = (raw_tier or "UNPAID").strip().upper()
    if t in ("PLATINUM", "LENGKAP"):
        return "PRO"
    if t in ("FREE", "PENDING", ""):
        return "UNPAID"
    return t if t in TIER_LIMITS else "UNPAID"


def get_tier_policy(user: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    norm = normalize_tier(user.get("tier") if user else "UNPAID")
    exp_raw = user.get("subscription_expires_at") if isinstance(user, dict) else None
    is_expired = False
    exp_iso = None
    if exp_raw and norm not in ("UNPAID", "ADMIN"):
        try:
            exp_dt = exp_raw if isinstance(exp_raw, datetime) else datetime.fromisoformat(str(exp_raw).replace("Z", "+00:00"))
            exp_naive = exp_dt.replace(tzinfo=None)
            exp_iso = exp_naive.isoformat()
            if exp_naive < datetime.now():
                is_expired = True
                norm = "UNPAID"
        except Exception:
            pass
    policy = dict(TIER_LIMITS[norm])
    policy["subscription_expires_at"] = exp_iso
    policy["expired"] = is_expired
    return policy


_PLAN_NAMES = {"STANDAR": "Gold", "PRO": "Platinum", "VIP": "VIP"}


def lowest_plan_with(feature_key: str) -> Optional[str]:
    """Name of the cheapest plan that includes `feature_key`, taken from the plan table."""
    for tier in ("STANDAR", "PRO", "VIP"):
        if TIER_LIMITS[tier].get(feature_key):
            return _PLAN_NAMES[tier]
    return None


def ensure_feature(policy: Dict[str, Any], feature_key: str, feature_name: str) -> Dict[str, Any]:
    if not policy.get(feature_key, False):
        plan = lowest_plan_with(feature_key)
        where = f"tersedia mulai Paket {plan}" if plan else "memerlukan paket berlangganan aktif"
        raise FeatureNotInPlanError(f"Fitur {feature_name} {where}. Silakan aktifkan atau upgrade paket Anda melalui menu Upgrade.")
    return policy


def ensure_daily_quota(policy: Dict[str, Any], today_applied: int) -> Dict[str, Any]:
    quota = int(policy["daily_quota"])
    if quota <= 0:
        raise NoActivePlanError(
            "Akun Anda belum memiliki paket aktif. Silakan aktifkan paket Standar, Pro, atau VIP untuk mulai melamar otomatis."
        )
    if today_applied >= quota:
        raise DailyQuotaReachedError(
            f"Kuota pengiriman harian paket {policy['label']} ({quota}/hari) telah tercapai. Upgrade paket atau coba lagi besok."
        )
    return policy
