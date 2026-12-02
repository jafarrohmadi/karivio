"""
application/usecases/billing/create_payment_order.py
Create a manual bank-transfer invoice, enforcing upgrade-only pricing.
"""
import urllib.parse
from dataclasses import dataclass
from typing import Callable

from application.interfaces.billing import PaymentRepository
from application.interfaces.common import ActivityLog
from domain.billing import MAX_PENDING_INVOICES, PlanQuote, quote_plan
from domain.entities.payment import Payment
from domain.exceptions import TooManyPendingInvoicesError

ADMIN_WHATSAPP = "".join(["62857", "17361403"])
BANK_ACCOUNT_LABEL = "BCA 5500598931 a.n. Jafar Rohmadi"


@dataclass(frozen=True)
class CreatePaymentOrderCommand:
    user_id: str
    user_name: str
    user_email: str
    plan_name: str
    current_tier: str


@dataclass(frozen=True)
class CreatePaymentOrderResult:
    order: Payment
    quote: PlanQuote


class CreatePaymentOrder:
    def __init__(
        self,
        payments: PaymentRepository,
        activity: ActivityLog,
        new_invoice_no: Callable[[], str],
        new_unique_code: Callable[[], int],
    ):
        self._payments = payments
        self._activity = activity
        self._new_invoice_no = new_invoice_no
        self._new_unique_code = new_unique_code

    def execute(self, cmd: CreatePaymentOrderCommand) -> CreatePaymentOrderResult:
        existing = self._payments.list_for_user(cmd.user_id, limit=20)
        if sum(1 for p in existing if p.is_pending) >= MAX_PENDING_INVOICES:
            raise TooManyPendingInvoicesError(
                "Anda masih memiliki 3 invoice menunggu pembayaran. Selesaikan atau hubungi Admin untuk membatalkan invoice lama terlebih dahulu."
            )

        quote = quote_plan(cmd.plan_name, cmd.current_tier)
        invoice_no = self._new_invoice_no()
        unique_code = self._new_unique_code()
        total_amount = quote.amount + unique_code

        order = self._payments.create(Payment(
            invoice_no=invoice_no,
            user_id=cmd.user_id,
            user_name=cmd.user_name,
            user_email=cmd.user_email,
            plan_name=cmd.plan_name,
            amount=quote.amount,
            unique_code=unique_code,
            total_amount=total_amount,
            wa_link=_whatsapp_link(cmd, quote, invoice_no, unique_code, total_amount),
            notes=_order_notes(quote),
        ))
        self._activity.record(
            "payment", "ORDER_CREATED",
            f"Order Transfer Bank dibuat: {invoice_no} ({cmd.plan_name} - Rp {total_amount:,}) oleh {cmd.user_name}",
            user_id=cmd.user_id,
        )
        return CreatePaymentOrderResult(order=order, quote=quote)


def _order_notes(quote: PlanQuote) -> str:
    if quote.is_upgrade:
        return f"Upgrade {quote.from_label} -> {quote.to_label} (Selisih Rp {quote.amount:,}, Kredit Rp {quote.credit_amount:,})"
    return "Menunggu konfirmasi bukti transfer via WhatsApp"


def _whatsapp_link(cmd: CreatePaymentOrderCommand, quote: PlanQuote, invoice_no: str, unique_code: int, total_amount: int) -> str:
    upgrade_line = (
        f"\n- Jenis Transaksi: UPGRADE ({quote.from_label} -> {quote.to_label}, bayar selisih Rp {quote.amount:,} dari Rp {quote.original_amount:,})"
        if quote.is_upgrade
        else ""
    )
    message = f"""Halo Admin Karivio, saya ingin konfirmasi pembayaran paket:
- Nomor Invoice: {invoice_no}
- Paket: {cmd.plan_name}{upgrade_line}
- Nama: {cmd.user_name}
- Email: {cmd.user_email}
- Rekening Tujuan: {BANK_ACCOUNT_LABEL}
- Total Transfer: Rp {total_amount:,} (Termasuk kode unik {unique_code})
Bukti transfer BCA saya lampirkan di bawah. Mohon bantuannya untuk aktivasi paket akun saya. Terima kasih!"""
    return f"https://web.whatsapp.com/send?phone={ADMIN_WHATSAPP}&text={urllib.parse.quote(message)}"
