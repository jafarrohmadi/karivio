#!/usr/bin/env python3
"""
handlers/admin.py
Hidden admin console and operator APIs: a thin controller over application/usecases/admin.
Revenue figures and tier rules live in domain/admin.py and domain/billing.py.
"""
from typing import Optional

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from application.usecases.admin.console import ConfirmPayment, GetAdminOverview, RejectPayment, SetUserTier
from core.config import settings
from core.container import (
    admin_overview_usecase,
    confirm_payment_usecase,
    reject_payment_usecase,
    set_user_tier_usecase,
)
from domain.exceptions import DomainError
from handlers.dependencies import require_admin
from handlers.error_mapping import http_error
from schemas.admin import PaymentNotesRequest, UserTierRequest

router = APIRouter(tags=["admin"])


@router.get(settings.admin_console_path, response_class=HTMLResponse, include_in_schema=False)
def admin_console_page():
    from core.admin_page import get_admin_html
    return HTMLResponse(content=get_admin_html())


@router.get("/api/admin/overview")
def api_admin_overview(request: Request, usecase: GetAdminOverview = Depends(admin_overview_usecase)):
    require_admin(request)
    result = usecase.execute()
    return {"status": "success", "kpis": result.kpis, "payments": result.payments, "users": result.users}


@router.post("/api/admin/payments/{invoice_no}/confirm")
def api_admin_confirm_payment(
    invoice_no: str, request: Request, payload: Optional[PaymentNotesRequest] = None,
    usecase: ConfirmPayment = Depends(confirm_payment_usecase),
):
    require_admin(request)
    try:
        order = usecase.execute(invoice_no, payload.notes if payload else None)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": f"Invoice {invoice_no} berhasil dikonfirmasi! Paket akun user telah diaktifkan.", "order": order}


@router.post("/api/admin/payments/{invoice_no}/reject")
def api_admin_reject_payment(
    invoice_no: str, request: Request, payload: Optional[PaymentNotesRequest] = None,
    usecase: RejectPayment = Depends(reject_payment_usecase),
):
    require_admin(request)
    try:
        usecase.execute(invoice_no, payload.notes if payload else None)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": f"Invoice {invoice_no} berhasil ditolak."}


@router.post("/api/admin/users/{user_id}/tier")
def api_admin_update_user_tier(
    user_id: str, payload: UserTierRequest, request: Request,
    usecase: SetUserTier = Depends(set_user_tier_usecase),
):
    require_admin(request)
    try:
        change = usecase.execute(user_id, payload.tier)
    except DomainError as exc:
        raise http_error(exc)
    return {
        "status": "success",
        "message": f"Tier user berhasil diubah menjadi {change.tier}.",
        "tier": change.tier,
        "subscription_expires_at": change.expires_at,
    }
