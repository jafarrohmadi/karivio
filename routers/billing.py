#!/usr/bin/env python3
"""
routers/billing.py
Subscription plans, official pricing catalog, prorated upgrade, and invoice history.
"""

from fastapi import APIRouter, HTTPException, Request

from core.auth import calculate_unique_code, generate_invoice_no
from core.authz import get_tier_policy, require_user
from core.database import db
from core.deps import get_current_user
from core.middleware import check_rate_limit as check_endpoint_rate_limit

router = APIRouter(tags=["billing"])

# Official Price Catalog (OWASP A04: Anti-Price Tampering)
OFFICIAL_PRICES = {
    "Gold": 49000,
    "Paket Gold": 49000,
    "Pro Autopilot": 49000,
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
    "Full Service": 149000
}


TIER_RANK_AND_PRICE = {
    "UNPAID": (0, 0, "Belum Aktif"),
    "TRIAL": (0, 0, "Trial Gratis (1 Hari)"),
    "STANDAR": (1, 49000, "Gold (Standar)"),
    "PRO": (2, 99000, "Platinum (Pro AI)"),
    "VIP": (3, 149000, "VIP (90/Hari)"),
    "ADMIN": (4, 149000, "Admin"),
}

def _plan_name_to_tier(plan_name: str) -> str:
    low = (plan_name or "").lower()
    if any(k in low for k in ("vip", "terima beres", "full service")):
        return "VIP"
    if any(k in low for k in ("platinum", "lengkap", "pro")):
        return "PRO"
    return "STANDAR"

@router.post("/api/payments/create")
def api_create_payment_order(payload: dict, request: Request):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    user_name = user.get("full_name") or payload.get("name", "Kandidat")
    user_email = user.get("email") or payload.get("email", "")

    # Anti-Invoice-Spam: maks 5 percobaan/10 menit & maks 3 invoice PENDING aktif per user
    check_endpoint_rate_limit(
        "payment_create",
        user_id,
        limit=5,
        window_sec=600,
        message="Terlalu banyak pembuatan invoice dalam waktu singkat. Selesaikan invoice yang sudah ada atau coba lagi 10 menit lagi.",
    )
    existing_payments = db.get_payments(user_id=user_id, limit=20)
    pending_count = sum(1 for p in existing_payments if str(p.get("status", "")).upper() == "PENDING")
    if pending_count >= 3:
        raise HTTPException(
            status_code=429,
            detail="Anda masih memiliki 3 invoice menunggu pembayaran. Selesaikan atau hubungi Admin untuk membatalkan invoice lama terlebih dahulu.",
        )

    plan_name = payload.get("plan_name", "Platinum")
    if plan_name not in OFFICIAL_PRICES:
        raise HTTPException(status_code=400, detail="Paket langganan tidak valid.")

    # OWASP A04: Server-enforced upgrade-only & pay-the-difference pricing
    active_policy = get_tier_policy(user)
    current_tier = active_policy.get("tier", "UNPAID")
    cur_rank, cur_price, cur_label = TIER_RANK_AND_PRICE.get(current_tier, (0, 0, "Belum Aktif"))
    target_tier = _plan_name_to_tier(plan_name)
    tgt_rank, tgt_price, tgt_label = TIER_RANK_AND_PRICE.get(target_tier, (1, OFFICIAL_PRICES[plan_name], plan_name))

    if cur_rank > 0 and tgt_rank < cur_rank:
        raise HTTPException(
            status_code=400,
            detail=f"Tidak dapat downgrade dari paket {cur_label} ke paket lebih rendah. Anda hanya dapat upgrade ke paket yang lebih tinggi."
        )
    if cur_rank > 0 and tgt_rank == cur_rank:
        msg = (
            "Akun Anda sudah berada di paket tertinggi (VIP Unlimited)."
            if cur_rank >= 3
            else f"Paket {cur_label} Anda saat ini masih aktif. Silakan pilih paket lebih tinggi untuk upgrade."
        )
        raise HTTPException(status_code=400, detail=msg)

    is_upgrade = cur_rank > 0 and tgt_rank > cur_rank
    original_amount = OFFICIAL_PRICES[plan_name]
    credit_amount = cur_price if is_upgrade else 0
    amount = max(1000, original_amount - credit_amount) if is_upgrade else original_amount

    invoice_no = generate_invoice_no()
    unique_code = calculate_unique_code()
    total_amount = amount + unique_code

    admin_phone = "".join(["62857", "17361403"])
    upgrade_line = (
        f"\n- Jenis Transaksi: UPGRADE ({cur_label} -> {tgt_label}, bayar selisih Rp {amount:,} dari Rp {original_amount:,})"
        if is_upgrade
        else ""
    )
    wa_message = f"""Halo Admin Karivio, saya ingin konfirmasi pembayaran paket:
- Nomor Invoice: {invoice_no}
- Paket: {plan_name}{upgrade_line}
- Nama: {user_name}
- Email: {user_email}
- Rekening Tujuan: BCA 5500598931 a.n. Jafar Rohmadi
- Total Transfer: Rp {total_amount:,} (Termasuk kode unik {unique_code})

Bukti transfer BCA saya lampirkan di bawah. Mohon bantuannya untuk aktivasi paket akun saya. Terima kasih!"""

    import urllib.parse
    encoded_msg = urllib.parse.quote(wa_message)
    wa_link = f"https://web.whatsapp.com/send?phone={admin_phone}&text={encoded_msg}"

    order_notes = (
        f"Upgrade {cur_label} -> {tgt_label} (Selisih Rp {amount:,}, Kredit Rp {credit_amount:,})"
        if is_upgrade
        else "Menunggu konfirmasi bukti transfer via WhatsApp"
    )
    order = db.create_payment(
        invoice_no=invoice_no,
        user_id=user_id,
        user_name=user_name,
        user_email=user_email,
        plan_name=plan_name,
        amount=amount,
        unique_code=unique_code,
        total_amount=total_amount,
        wa_link=wa_link,
        notes=order_notes
    )
    order["is_upgrade"] = is_upgrade
    order["original_amount"] = original_amount
    order["credit_amount"] = credit_amount
    order["from_tier"] = current_tier
    order["to_tier"] = target_tier

    db.log_activity(source="payment", event_type="ORDER_CREATED", message=f"Order Transfer Bank dibuat: {invoice_no} ({plan_name} - Rp {total_amount:,}) oleh {user_name}")

    return {
        "status": "success",
        "message": "Order upgrade (bayar selisih) berhasil dibuat." if is_upgrade else "Order pembayaran berhasil dibuat. Silakan transfer via Rekening Bank resmi dan konfirmasi via WhatsApp.",
        "order": order
    }

@router.get("/api/payments/history")
def api_get_payment_history(request: Request):
    user = require_user(get_current_user(request))
    payments = db.get_payments(user_id=user["id"], limit=30)
    return {"status": "success", "payments": payments}


@router.post("/api/billing/activate-trial")
def api_activate_free_trial(request: Request):
    """One-time 1-day Free Trial (5 apps/day, locked to 1 WhatsApp + 1 Portal account) for UNPAID users."""
    user = require_user(get_current_user(request))
    client_ip = request.client.host if request.client else "unknown"
    check_endpoint_rate_limit(
        "trial_activate",
        client_ip,
        limit=2,
        window_sec=86400,
        message="Batas aktivasi trial harian dari jaringan ini telah tercapai.",
    )

    res = db.activate_user_trial(user["id"], days=1, whatsapp=user.get("whatsapp", ""))
    if not res.get("ok"):
        raise HTTPException(
            status_code=400,
            detail=res.get("detail") or "Akun Anda tidak memenuhi syarat Trial Gratis.",
        )

    expires_at = res["expires_at"]
    db.log_activity(
        source="payment",
        event_type="TRIAL_ACTIVATED",
        message=f"Trial Gratis 1 Hari (5 lamaran) diaktifkan oleh {user.get('full_name') or user.get('email')}",
    )
    return {
        "status": "success",
        "tier": "TRIAL",
        "daily_quota": 5,
        "portal_daily_caps": {"jobstreet": 3, "linkedin": 2, "glints": 2},
        "expires_at": expires_at,
        "message": "Trial Gratis 1 Hari (24 jam) aktif! Anda bisa mencoba hingga 5 lamaran (JobStreet 3 · LinkedIn 2 · Glints 2) tanpa kartu kredit.",
    }
