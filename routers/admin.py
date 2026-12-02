#!/usr/bin/env python3
"""
routers/admin.py
Hidden Admin Console and operator payment/user management APIs.
"""

import hmac
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse

from core.authz import normalize_tier
from core.config import settings
from core.database import db
from core.deps import get_current_user
from schemas.admin import PaymentNotesRequest, UserTierRequest

router = APIRouter(tags=["admin"])


def _require_admin(request: Request):
    admin_key = request.headers.get("X-Admin-Key", "").strip()
    user = get_current_user(request)
    key_ok = bool(settings.admin_api_key and admin_key and hmac.compare_digest(admin_key, settings.admin_api_key))
    is_admin = key_ok or (user and normalize_tier(user.get("tier")) == "ADMIN")
    if not is_admin:
        raise HTTPException(status_code=403, detail="Akses ditolak: Autentikasi Admin diperlukan.")


@router.get(settings.admin_console_path, response_class=HTMLResponse, include_in_schema=False)
def admin_console_page():
    from core.admin_page import get_admin_html
    return HTMLResponse(content=get_admin_html())

@router.get("/api/admin/overview")
def api_admin_overview(request: Request):
    _require_admin(request)
    today_prefix = datetime.now().strftime("%Y-%m-%d")
    payments = db.payments.list_payments_for_admin(limit=100)
    users = db.users.list_users_for_admin(limit=200)

    confirmed = [p for p in payments if str(p.get("status", "")).upper() == "CONFIRMED"]
    pending = [p for p in payments if str(p.get("status", "")).upper() == "PENDING"]
    today_confirmed = [p for p in confirmed if str(p.get("confirmed_at") or p.get("created_at") or "").startswith(today_prefix)]
    paid_users = [u for u in users if normalize_tier(u.get("tier")) in ("STANDAR", "PRO", "VIP")]

    return {
        "status": "success",
        "kpis": {
            "total_revenue": sum(int(p.get("total_amount") or 0) for p in confirmed),
            "confirmed_count": len(confirmed),
            "today_revenue": sum(int(p.get("total_amount") or 0) for p in today_confirmed),
            "today_confirmed_count": len(today_confirmed),
            "pending_count": len(pending),
            "pending_revenue": sum(int(p.get("total_amount") or 0) for p in pending),
            "total_users": len(users),
            "paid_users": len(paid_users),
        },
        "payments": payments,
        "users": users,
    }

@router.post("/api/admin/payments/{invoice_no}/confirm")
def api_admin_confirm_payment(invoice_no: str, request: Request, payload: Optional[PaymentNotesRequest] = None):
    _require_admin(request)

    notes = payload.notes if payload and payload.notes is not None else "Dikonfirmasi manual oleh Admin via WhatsApp"
    success = db.payments.confirm_payment(invoice_no, notes=notes)
    if not success:
        raise HTTPException(status_code=404, detail="Nomor invoice tidak ditemukan.")

    order = db.payments.get_payment(invoice_no)
    db.activity.log_activity(source="admin", event_type="PAYMENT_CONFIRMED", message=f"Invoice {invoice_no} ({order.get('plan_name')}) berhasil dikonfirmasi.")
    return {"status": "success", "message": f"Invoice {invoice_no} berhasil dikonfirmasi! Paket akun user telah diaktifkan.", "order": order}

@router.post("/api/admin/payments/{invoice_no}/reject")
def api_admin_reject_payment(invoice_no: str, request: Request, payload: Optional[PaymentNotesRequest] = None):
    _require_admin(request)
    notes = payload.notes if payload and payload.notes is not None else "Ditolak oleh Admin"
    now = datetime.now().isoformat()
    if not db.payments.reject_payment(invoice_no, notes, now):
        raise HTTPException(status_code=404, detail="Nomor invoice tidak ditemukan.")
    db.activity.log_activity(source="admin", event_type="PAYMENT_REJECTED", message=f"Invoice {invoice_no} ditolak oleh Admin.")
    return {"status": "success", "message": f"Invoice {invoice_no} berhasil ditolak."}

@router.post("/api/admin/users/{user_id}/tier")
def api_admin_update_user_tier(user_id: str, payload: UserTierRequest, request: Request):
    _require_admin(request)
    new_tier = normalize_tier(payload.tier)
    if new_tier not in ("UNPAID", "STANDAR", "PRO", "VIP"):
        raise HTTPException(status_code=400, detail="Tier tidak valid.")
    from datetime import timedelta as _td
    expires_at = (datetime.now() + _td(days=30)).isoformat() if new_tier != "UNPAID" else None
    if not db.users.set_user_tier(user_id, new_tier, expires_at):
        raise HTTPException(status_code=404, detail="Pengguna tidak ditemukan.")
    db.activity.log_activity(source="admin", event_type="TIER_UPDATED", message=f"Admin mengubah tier user {user_id} menjadi {new_tier}.")
    return {"status": "success", "message": f"Tier user berhasil diubah menjadi {new_tier}.", "tier": new_tier, "subscription_expires_at": expires_at}
