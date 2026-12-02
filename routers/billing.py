#!/usr/bin/env python3
"""
routers/billing.py
Billing controller: maps HTTP to use cases and domain errors to status codes.
Pricing rules live in domain/billing.py, orchestration in application/usecases/billing/.
"""
from fastapi import APIRouter, Depends, HTTPException, Request

from application.usecases.billing.activate_trial import ActivateTrial, ActivateTrialCommand
from application.usecases.billing.create_payment_order import CreatePaymentOrder, CreatePaymentOrderCommand
from application.usecases.billing.list_payments import ListPayments
from core.authz import get_tier_policy, require_user
from core.container import activate_trial_usecase, create_payment_order_usecase, list_payments_usecase
from core.deps import get_current_user
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from domain.exceptions import (
    DomainError,
    DowngradeNotAllowedError,
    InvalidPlanError,
    PlanAlreadyActiveError,
    TooManyPendingInvoicesError,
    TrialNotEligibleError,
)
from schemas.billing import CreatePaymentRequest

router = APIRouter(tags=["billing"])

_STATUS_BY_ERROR = {
    InvalidPlanError: 400,
    DowngradeNotAllowedError: 400,
    PlanAlreadyActiveError: 400,
    TooManyPendingInvoicesError: 429,
    TrialNotEligibleError: 400,
}


def _http_error(exc: DomainError) -> HTTPException:
    return HTTPException(status_code=_STATUS_BY_ERROR.get(type(exc), 400), detail=exc.message)


@router.post("/api/payments/create")
def api_create_payment_order(
    payload: CreatePaymentRequest,
    request: Request,
    usecase: CreatePaymentOrder = Depends(create_payment_order_usecase),
):
    user = require_user(get_current_user(request))
    user_id = user["id"]
    # Anti-Invoice-Spam: max 5 attempts / 10 minutes (pending-invoice cap is a business rule in the use case)
    check_endpoint_rate_limit(
        "payment_create",
        user_id,
        limit=5,
        window_sec=600,
        message="Terlalu banyak pembuatan invoice dalam waktu singkat. Selesaikan invoice yang sudah ada atau coba lagi 10 menit lagi.",
    )
    try:
        result = usecase.execute(CreatePaymentOrderCommand(
            user_id=user_id,
            user_name=user.get("full_name") or payload.name or "Kandidat",
            user_email=user.get("email") or payload.email,
            plan_name=payload.plan_name,
            current_tier=get_tier_policy(user).get("tier", "UNPAID"),
        ))
    except DomainError as exc:
        raise _http_error(exc)

    quote = result.quote
    order = result.order.to_dict()
    order["is_upgrade"] = quote.is_upgrade
    order["original_amount"] = quote.original_amount
    order["credit_amount"] = quote.credit_amount
    order["from_tier"] = quote.from_tier
    order["to_tier"] = quote.to_tier
    return {
        "status": "success",
        "message": "Order upgrade (bayar selisih) berhasil dibuat." if quote.is_upgrade else "Order pembayaran berhasil dibuat. Silakan transfer via Rekening Bank resmi dan konfirmasi via WhatsApp.",
        "order": order,
    }


@router.get("/api/payments/history")
def api_get_payment_history(request: Request, usecase: ListPayments = Depends(list_payments_usecase)):
    user = require_user(get_current_user(request))
    return {"status": "success", "payments": [p.to_dict() for p in usecase.execute(user["id"], limit=30)]}


@router.post("/api/billing/activate-trial")
def api_activate_free_trial(request: Request, usecase: ActivateTrial = Depends(activate_trial_usecase)):
    """One-time Free Trial (3 apps/day, locked to 1 WhatsApp + 1 Portal account) for UNPAID users."""
    user = require_user(get_current_user(request))
    client_ip = request.client.host if request.client else "unknown"
    check_endpoint_rate_limit(
        "trial_activate",
        client_ip,
        limit=2,
        window_sec=86400,
        message="Batas aktivasi trial harian dari jaringan ini telah tercapai.",
    )
    try:
        result = usecase.execute(ActivateTrialCommand(
            user_id=user["id"],
            display_name=user.get("full_name") or user.get("email"),
            whatsapp=user.get("whatsapp", ""),
            is_referred=bool((user.get("referred_by") or "").strip()),
        ))
    except DomainError as exc:
        raise _http_error(exc)

    bonus_note = " (Bonus +3 Hari karena mendaftar lewat link Referral!)" if result.is_referred else ""
    return {
        "status": "success",
        "tier": "TRIAL",
        "trial_days": result.trial_days,
        "daily_quota": 3,
        "portal_daily_caps": {"jobstreet": 2, "linkedin": 2, "glints": 2},
        "expires_at": result.expires_at,
        "message": f"Trial Gratis {result.trial_days} Hari aktif{bonus_note}! Anda bisa mencoba hingga 3 lamaran/hari (Mode Copilot Aman) tanpa kartu kredit.",
    }
