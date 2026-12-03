"""
domain/billing.py
Pricing catalog and upgrade rules (OWASP A04: the server, never the client, decides the price).
Pure functions and constants: no framework, database or I/O.
"""
from dataclasses import dataclass
from typing import Dict, Tuple

from domain.exceptions import DowngradeNotAllowedError, InvalidPlanError, PlanAlreadyActiveError, PlanNotAvailableError

OFFICIAL_PRICES: Dict[str, int] = {
    "Gold": 49000,
    "Paket Gold": 49000,
    "Platinum": 99000,
    "Paket Platinum": 99000,
    "Platinum Pro": 99000,
    "Standar": 49000,
    "Lengkap": 99000,
    "Gold Standar": 49000,
    "Gold Standard": 49000,
    "Paket Standar": 49000,
    "Paket Lengkap": 99000,
    "VIP": 149000,
    "Paket VIP": 149000,
    "Paket VIP Unlimited": 149000,
    "VIP Terima Beres": 149000,
    "Paket Terima Beres": 149000,
    "Terima Beres": 149000,
    "VIP Full Service": 149000,
    "Full Service": 149000,
}

# tier -> (rank, price, label)
TIER_RANK_AND_PRICE: Dict[str, Tuple[int, int, str]] = {
    "UNPAID": (0, 0, "Belum Aktif"),
    "TRIAL": (0, 0, "Trial Gratis (7 Hari)"),
    "STANDAR": (1, 49000, "Gold (Tailor AI + Copilot)"),
    "PRO": (2, 99000, "Platinum (Full AI)"),
    "VIP": (3, 149000, "VIP (90/Hari)"),
    "ADMIN": (4, 149000, "Admin"),
}

# plan name -> tier. Every OFFICIAL_PRICES key must be here, with the tier whose price matches.
PLAN_TIERS: Dict[str, str] = {
    "Gold": "STANDAR", "Paket Gold": "STANDAR", "Standar": "STANDAR", "Gold Standar": "STANDAR",
    "Gold Standard": "STANDAR", "Paket Standar": "STANDAR",
    "Platinum": "PRO", "Paket Platinum": "PRO", "Platinum Pro": "PRO", "Lengkap": "PRO", "Paket Lengkap": "PRO",
    "VIP": "VIP", "Paket VIP": "VIP", "Paket VIP Unlimited": "VIP", "VIP Terima Beres": "VIP",
    "Paket Terima Beres": "VIP", "Terima Beres": "VIP", "VIP Full Service": "VIP", "Full Service": "VIP",
}

MIN_UPGRADE_AMOUNT = 1000
# Plans that are announced but cannot be bought yet. They keep their entitlements, so an admin can still
# grant one and an invoice created earlier is still honoured when it is confirmed.
COMING_SOON_TIERS = frozenset({"VIP"})
HIGHEST_AVAILABLE_RANK = max(rank for tier, (rank, _price, _label) in TIER_RANK_AND_PRICE.items()
                             if tier not in COMING_SOON_TIERS and tier != "ADMIN")
MAX_PENDING_INVOICES = 3


def plan_name_to_tier(plan_name: str) -> str:
    """Tier for a catalog plan name. Exact lookup only: substring guesses ("pro" in the name) let a
    cheap plan name grant a higher tier."""
    tier = PLAN_TIERS.get((plan_name or "").strip())
    if tier is None:
        raise InvalidPlanError("Paket langganan tidak valid.")
    return tier


@dataclass(frozen=True)
class PlanQuote:
    plan_name: str
    from_tier: str
    to_tier: str
    from_label: str
    to_label: str
    is_upgrade: bool
    original_amount: int
    credit_amount: int
    amount: int  # what the user actually pays (before the unique transfer code)


def quote_plan(plan_name: str, current_tier: str) -> PlanQuote:
    """Price a purchase for a user currently on `current_tier` (upgrade-only, pay the difference)."""
    if plan_name not in OFFICIAL_PRICES:
        raise InvalidPlanError("Paket langganan tidak valid.")
    cur_rank, cur_price, cur_label = TIER_RANK_AND_PRICE.get(current_tier, (0, 0, "Belum Aktif"))
    target_tier = plan_name_to_tier(plan_name)
    if target_tier in COMING_SOON_TIERS:
        raise PlanNotAvailableError(f"Paket {target_tier} belum tersedia dan akan segera hadir. Silakan pilih Paket Gold atau Platinum.")
    tgt_rank, _tgt_price, tgt_label = TIER_RANK_AND_PRICE.get(target_tier, (1, OFFICIAL_PRICES[plan_name], plan_name))

    if cur_rank > 0 and tgt_rank < cur_rank:
        raise DowngradeNotAllowedError(
            f"Tidak dapat downgrade dari paket {cur_label} ke paket lebih rendah. Anda hanya dapat upgrade ke paket yang lebih tinggi."
        )
    if cur_rank > 0 and tgt_rank == cur_rank:
        raise PlanAlreadyActiveError(
            "Akun Anda sudah berada di paket tertinggi yang tersedia."
            if cur_rank >= HIGHEST_AVAILABLE_RANK
            else f"Paket {cur_label} Anda saat ini masih aktif. Silakan pilih paket lebih tinggi untuk upgrade."
        )

    is_upgrade = cur_rank > 0 and tgt_rank > cur_rank
    original_amount = OFFICIAL_PRICES[plan_name]
    credit_amount = cur_price if is_upgrade else 0
    amount = max(MIN_UPGRADE_AMOUNT, original_amount - credit_amount) if is_upgrade else original_amount
    return PlanQuote(plan_name, current_tier, target_tier, cur_label, tgt_label, is_upgrade, original_amount, credit_amount, amount)


# ---- rules applied when a payment is confirmed ------------------------------------------------
SUBSCRIPTION_DAYS = 30
REFERRAL_COMMISSION_RATE = 0.20
REFERRAL_BONUS_QUOTA = 10


def tier_for_plan(plan_name: str) -> str:
    """Tier granted when an invoice for `plan_name` is confirmed. Invoices store the catalog name;
    an unknown legacy name falls back to the lowest paid tier, never a higher one."""
    return PLAN_TIERS.get((plan_name or "").strip(), "STANDAR")


def referral_commission(paid_amount: int) -> int:
    return int(round(int(paid_amount or 0) * REFERRAL_COMMISSION_RATE))
