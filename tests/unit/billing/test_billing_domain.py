import pytest

from domain.billing import OFFICIAL_PRICES, plan_name_to_tier, quote_plan
from domain.entities.payment import Payment
from domain.exceptions import DowngradeNotAllowedError, InvalidPlanError, PlanAlreadyActiveError, PlanNotAvailableError


@pytest.mark.parametrize("plan,price", [("Gold", 49000), ("Platinum", 99000)])
def test_new_customer_pays_the_catalog_price(plan, price):
    q = quote_plan(plan, "UNPAID")
    assert (q.amount, q.is_upgrade, q.credit_amount) == (price, False, 0)


def test_trial_user_is_not_treated_as_an_upgrade():
    assert quote_plan("Gold", "TRIAL").is_upgrade is False


def test_upgrade_charges_only_the_difference():
    q = quote_plan("Platinum", "STANDAR")
    assert (q.is_upgrade, q.original_amount, q.credit_amount, q.amount) == (True, 99000, 49000, 50000)
    assert (q.from_tier, q.to_tier) == ("STANDAR", "PRO")


@pytest.mark.parametrize("plan", [p for p in OFFICIAL_PRICES if plan_name_to_tier(p) == "VIP"])
@pytest.mark.parametrize("tier", ["UNPAID", "TRIAL", "STANDAR", "PRO", "VIP"])
def test_vip_is_coming_soon_under_every_name_for_every_customer(plan, tier):
    with pytest.raises(PlanNotAvailableError, match="segera hadir"):
        quote_plan(plan, tier)


def test_downgrade_is_rejected():
    with pytest.raises(DowngradeNotAllowedError):
        quote_plan("Gold", "PRO")


@pytest.mark.parametrize("tier", ["STANDAR", "PRO"])
def test_buying_the_active_tier_again_is_rejected(tier):
    plan = {"STANDAR": "Gold", "PRO": "Platinum"}[tier]
    with pytest.raises(PlanAlreadyActiveError):
        quote_plan(plan, tier)


def test_the_highest_plan_on_sale_gets_the_specific_message():
    with pytest.raises(PlanAlreadyActiveError, match="paket tertinggi yang tersedia"):
        quote_plan("Platinum", "PRO")
    with pytest.raises(PlanAlreadyActiveError, match="paling tinggi|lebih tinggi"):
        quote_plan("Gold", "STANDAR")


@pytest.mark.parametrize("plan", ["", "Bogus", "gold", "Platinum "])
def test_unknown_plan_names_are_rejected(plan):
    with pytest.raises(InvalidPlanError):
        quote_plan(plan, "UNPAID")


def test_every_catalog_plan_maps_to_a_known_tier():
    assert {plan_name_to_tier(p) for p in OFFICIAL_PRICES} == {"STANDAR", "PRO", "VIP"}


def test_payment_round_trips_a_database_row():
    row = {"invoice_no": "INV-1", "user_id": "u", "user_name": "n", "user_email": "e", "plan_name": "Gold",
           "amount": 49000, "unique_code": 123, "total_amount": 49123, "status": "PENDING",
           "payment_method": "QRIS_MANUAL", "wa_link": "", "notes": "", "created_at": None, "confirmed_at": None,
           "unexpected_column": "ignored"}
    payment = Payment.from_row(row)
    assert payment.is_pending
    assert payment.to_dict() == {k: v for k, v in row.items() if k != "unexpected_column"}
