import urllib.parse

import pytest

from application.usecases.billing.activate_trial import ActivateTrial, ActivateTrialCommand
from application.usecases.billing.create_payment_order import CreatePaymentOrder, CreatePaymentOrderCommand
from application.usecases.billing.list_payments import ListPayments
from domain.entities.payment import Payment
from domain.exceptions import (
    DowngradeNotAllowedError,
    InvalidPlanError,
    PlanNotAvailableError,
    TooManyPendingInvoicesError,
    TrialNotEligibleError,
)


class FakePayments:
    def __init__(self, existing=()):
        self.rows = list(existing)

    def create(self, payment):
        self.rows.append(payment)
        return payment

    def list_for_user(self, user_id, limit):
        return [p for p in self.rows if p.user_id == user_id][:limit]


class FakeActivity:
    def __init__(self):
        self.events = []

    def record(self, source, event_type, message, user_id="usr_demo"):
        self.events.append((source, event_type, message, user_id))


class FakeTrials:
    def __init__(self, result):
        self.result, self.calls = result, []

    def activate(self, user_id, days, whatsapp):
        self.calls.append((user_id, days, whatsapp))
        return self.result


def make_usecase(existing=()):
    payments, activity = FakePayments(existing), FakeActivity()
    return CreatePaymentOrder(payments, activity, lambda: "INV-TEST-1", lambda: 123), payments, activity


def cmd(plan="Gold", tier="UNPAID", user="u1"):
    return CreatePaymentOrderCommand(user_id=user, user_name="Budi", user_email="b@x.id", plan_name=plan, current_tier=tier)


def pending(user="u1", n=1):
    return [Payment(f"INV-{i}", user, "n", "e", "Gold", 49000, 1, 49001, status="PENDING") for i in range(n)]


def test_creates_a_pending_order_with_unique_code_and_logs_it_for_the_user():
    uc, payments, activity = make_usecase()
    result = uc.execute(cmd())
    order = result.order
    assert (order.invoice_no, order.amount, order.unique_code, order.total_amount) == ("INV-TEST-1", 49000, 123, 49123)
    assert order.status == "PENDING"
    assert payments.rows == [order]
    assert activity.events[0][:2] == ("payment", "ORDER_CREATED")
    assert activity.events[0][3] == "u1"          # logged against the buyer, not a shared demo account


def test_upgrade_order_charges_the_difference_and_explains_it_in_notes():
    uc, _, _ = make_usecase()
    result = uc.execute(cmd("Platinum", "STANDAR"))
    assert result.order.amount == 50000 and result.order.total_amount == 50123
    assert result.quote.is_upgrade and "Upgrade" in result.order.notes and "Selisih Rp 50,000" in result.order.notes


def test_whatsapp_link_carries_the_invoice_and_total():
    uc, _, _ = make_usecase()
    link = uc.execute(cmd()).order.wa_link
    text = urllib.parse.unquote(link.split("text=", 1)[1])
    assert link.startswith("https://web.whatsapp.com/send?phone=")
    assert "INV-TEST-1" in text and "Rp 49,123" in text and "kode unik 123" in text


def test_price_is_never_taken_from_the_client():
    uc, _, _ = make_usecase()
    with pytest.raises(InvalidPlanError):
        uc.execute(cmd("Gold Gratis"))


def test_downgrade_creates_nothing():
    uc, payments, activity = make_usecase()
    with pytest.raises(DowngradeNotAllowedError):
        uc.execute(cmd("Gold", "PRO"))
    assert payments.rows == [] and activity.events == []


def test_three_pending_invoices_block_a_new_one():
    uc, payments, _ = make_usecase(existing=pending(n=3))
    with pytest.raises(TooManyPendingInvoicesError):
        uc.execute(cmd())
    assert len(payments.rows) == 3


def test_two_pending_invoices_are_still_allowed():
    uc, _, _ = make_usecase(existing=pending(n=2))
    assert uc.execute(cmd()).order.invoice_no == "INV-TEST-1"


def test_other_users_pending_invoices_do_not_count():
    uc, _, _ = make_usecase(existing=pending(user="someone_else", n=3))
    assert uc.execute(cmd()).order.user_id == "u1"


def test_list_payments_returns_only_the_users_invoices():
    repo = FakePayments(pending("u1", 2) + pending("u2", 1))
    assert len(ListPayments(repo).execute("u1")) == 2


@pytest.mark.parametrize("referred,days", [(False, 7), (True, 10)])
def test_trial_length_depends_on_referral(referred, days):
    trials, activity = FakeTrials({"ok": True, "expires_at": "2030-01-01T00:00:00"}), FakeActivity()
    res = ActivateTrial(trials, activity).execute(ActivateTrialCommand("u1", "Budi", "0812", referred))
    assert res.trial_days == days and trials.calls == [("u1", days, "0812")]
    assert activity.events[0][1] == "TRIAL_ACTIVATED" and activity.events[0][3] == "u1"


def test_trial_refusal_surfaces_the_reason_and_logs_nothing():
    trials, activity = FakeTrials({"ok": False, "detail": "Nomor sudah dipakai."}), FakeActivity()
    with pytest.raises(TrialNotEligibleError, match="Nomor sudah dipakai"):
        ActivateTrial(trials, activity).execute(ActivateTrialCommand("u1", "Budi", "0812", False))
    assert activity.events == []


@pytest.mark.parametrize("plan", ["VIP", "Paket VIP", "VIP Terima Beres", "Full Service"])
@pytest.mark.parametrize("tier", ["UNPAID", "TRIAL", "STANDAR", "PRO"])
def test_a_vip_order_is_refused_and_leaves_no_invoice_or_log(plan, tier):
    uc, payments, activity = make_usecase()
    with pytest.raises(PlanNotAvailableError, match="segera hadir"):
        uc.execute(cmd(plan, tier))
    assert payments.rows == [] and activity.events == []


def test_the_http_layer_reports_a_vip_order_as_a_client_error_with_the_message():
    from handlers.error_mapping import http_error
    exc = http_error(PlanNotAvailableError("Paket VIP belum tersedia dan akan segera hadir."))
    assert exc.status_code == 400 and "segera hadir" in exc.detail
