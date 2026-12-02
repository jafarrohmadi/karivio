from datetime import datetime

import pytest

from application.usecases.admin.console import ConfirmPayment, GetAdminOverview, RejectPayment, SetUserTier
from domain.admin import ASSIGNABLE_TIERS, build_overview, subscription_expiry, validate_assignable_tier
from domain.billing import OFFICIAL_PRICES, plan_name_to_tier, referral_commission, tier_for_plan
from domain.exceptions import NotFoundError, ValidationFailedError
from tests.unit.auth.fakes import FakeActivity

NOW = datetime(2030, 3, 5, 9, 30, 0)


def normalize(raw):
    t = (raw or "UNPAID").strip().upper()
    return "PRO" if t in ("PLATINUM", "LENGKAP") else ("UNPAID" if t in ("FREE", "PENDING", "") else t)


# ---- domain rules ------------------------------------------------------------------------------

def test_confirmed_plans_grant_the_tier_the_price_list_promises():
    # every catalog plan must grant the same tier at confirmation time as it was quoted for
    for plan in OFFICIAL_PRICES:
        assert tier_for_plan(plan) == plan_name_to_tier(plan), plan


@pytest.mark.parametrize("plan,tier", [("Gold", "STANDAR"), ("Paket Platinum", "PRO"), ("Lengkap", "PRO"),
                                       ("VIP Terima Beres", "VIP"), ("Full Service", "VIP"), ("Unknown plan", "STANDAR"), ("", "STANDAR")])
def test_tier_for_plan(plan, tier):
    assert tier_for_plan(plan) == tier


@pytest.mark.parametrize("amount,commission", [(49000, 9800), (99000, 19800), (149000, 29800), (0, 0), (None, 0)])
def test_referral_commission_is_twenty_percent(amount, commission):
    assert referral_commission(amount) == commission


def test_overview_counts_revenue_by_status_and_day():
    payments = [
        {"status": "CONFIRMED", "total_amount": 49123, "confirmed_at": "2030-03-05T08:00:00"},
        {"status": "confirmed", "total_amount": 99111, "confirmed_at": "2030-03-04T08:00:00"},
        {"status": "PENDING", "total_amount": 149222},
        {"status": "REJECTED", "total_amount": 5},
        {"status": "CONFIRMED", "total_amount": None, "created_at": "2030-03-05T01:00:00"},
    ]
    users = [{"tier": "STANDAR"}, {"tier": "PRO"}, {"tier": "UNPAID"}, {"tier": "ADMIN"}, {"tier": None}, {"tier": "Platinum"}]
    kpis = build_overview(payments, users, "2030-03-05", normalize)
    assert kpis == {"total_revenue": 148234, "confirmed_count": 3, "today_revenue": 49123, "today_confirmed_count": 2,
                    "pending_count": 1, "pending_revenue": 149222, "total_users": 6, "paid_users": 3}


def test_overview_of_nothing_is_all_zeros():
    assert set(build_overview([], [], "2030-03-05", normalize).values()) == {0}


@pytest.mark.parametrize("tier", ASSIGNABLE_TIERS)
def test_assignable_tiers_are_accepted(tier):
    assert validate_assignable_tier(tier) == tier


@pytest.mark.parametrize("tier", ["ADMIN", "TRIAL", "FOO", ""])
def test_admins_cannot_assign_admin_or_unknown_tiers(tier):
    with pytest.raises(ValidationFailedError):
        validate_assignable_tier(tier)


def test_paid_tiers_expire_in_30_days_and_unpaid_never():
    assert subscription_expiry("PRO", NOW) == "2030-04-04T09:30:00"
    assert subscription_expiry("UNPAID", NOW) is None


# ---- use cases ---------------------------------------------------------------------------------

class FakePayments:
    def __init__(self, rows=None):
        self.rows = rows if rows is not None else {"INV-1": {"invoice_no": "INV-1", "plan_name": "Gold", "status": "PENDING"}}
        self.confirmed, self.rejected = [], []

    def list(self, limit):
        return list(self.rows.values())[:limit]

    def confirm(self, invoice_no, notes):
        self.confirmed.append((invoice_no, notes))
        return invoice_no in self.rows

    def reject(self, invoice_no, notes, rejected_at):
        self.rejected.append((invoice_no, notes, rejected_at))
        return invoice_no in self.rows

    def get(self, invoice_no):
        return self.rows.get(invoice_no)


class FakeUsers:
    def __init__(self, known=("u1",)):
        self.known, self.calls = set(known), []

    def list(self, limit):
        return [{"id": u, "tier": "PRO"} for u in self.known]

    def set_tier(self, user_id, tier, expires_at):
        self.calls.append((user_id, tier, expires_at))
        return user_id in self.known


def test_confirm_uses_the_default_note_and_logs_the_plan():
    payments, act = FakePayments(), FakeActivity()
    order = ConfirmPayment(payments, act).execute("INV-1", None)
    assert order["plan_name"] == "Gold" and payments.confirmed == [("INV-1", "Dikonfirmasi manual oleh Admin via WhatsApp")]
    assert act.events[0][:2] == ("admin", "PAYMENT_CONFIRMED") and "Gold" in act.events[0][2]


def test_confirm_keeps_an_explicit_note_even_if_empty():
    payments = FakePayments()
    ConfirmPayment(payments, FakeActivity()).execute("INV-1", "")
    assert payments.confirmed == [("INV-1", "")]


def test_confirm_and_reject_report_unknown_invoices_without_logging():
    payments, act = FakePayments(), FakeActivity()
    with pytest.raises(NotFoundError, match="Nomor invoice tidak ditemukan"):
        ConfirmPayment(payments, act).execute("INV-X", None)
    with pytest.raises(NotFoundError):
        RejectPayment(payments, act, now=lambda: NOW).execute("INV-X", None)
    assert act.events == []


def test_reject_records_the_time_and_default_note():
    payments, act = FakePayments(), FakeActivity()
    RejectPayment(payments, act, now=lambda: NOW).execute("INV-1", None)
    assert payments.rejected == [("INV-1", "Ditolak oleh Admin", "2030-03-05T09:30:00")]
    assert act.events[0][1] == "PAYMENT_REJECTED"


def test_set_tier_normalises_legacy_names_and_sets_expiry():
    users, act = FakeUsers(), FakeActivity()
    change = SetUserTier(users, act, normalize, now=lambda: NOW).execute("u1", "Platinum")
    assert (change.tier, change.expires_at) == ("PRO", "2030-04-04T09:30:00")
    assert users.calls == [("u1", "PRO", "2030-04-04T09:30:00")] and act.events[0][1] == "TIER_UPDATED"


def test_downgrade_to_unpaid_clears_the_expiry():
    users = FakeUsers()
    assert SetUserTier(users, FakeActivity(), normalize, now=lambda: NOW).execute("u1", "free").expires_at is None


def test_set_tier_rejects_invalid_tiers_before_touching_the_user():
    users = FakeUsers()
    with pytest.raises(ValidationFailedError):
        SetUserTier(users, FakeActivity(), normalize).execute("u1", "ADMIN")
    assert users.calls == []


def test_set_tier_for_an_unknown_user_is_not_found_and_not_logged():
    act = FakeActivity()
    with pytest.raises(NotFoundError, match="Pengguna tidak ditemukan"):
        SetUserTier(FakeUsers(known=()), act, normalize).execute("ghost", "PRO")
    assert act.events == []


def test_overview_use_case_returns_kpis_and_rows():
    payments = FakePayments({"A": {"status": "PENDING", "total_amount": 100}})
    result = GetAdminOverview(payments, FakeUsers(), normalize, now=lambda: NOW).execute()
    assert result.kpis["pending_revenue"] == 100 and result.kpis["paid_users"] == 1
    assert len(result.payments) == 1 and len(result.users) == 1
