#!/usr/bin/env python3
"""
handlers/bot.py
Autopilot controller: start/stop, status, logs, Karivio Shield limits and the trial portal lock.
Rules live in domain/bot.py and domain/entitlements.py; flows in application/usecases/bot/.
"""
from fastapi import APIRouter, Depends, Request, Query

from application.usecases.bot.bot import (
    ClearBotLogs,
    GetBotStatus,
    GetRecentLogs,
    GetSafety,
    StartBot,
    StopBot,
    UpdateSafety,
    VerifyPortalTrial,
)
from core.authz import require_user
from core.container import (
    bot_status_usecase,
    clear_bot_logs_usecase,
    recent_logs_usecase,
    safety_usecase,
    start_bot_usecase,
    stop_bot_usecase,
    update_safety_usecase,
    verify_portal_trial_usecase,
)
from core.deps import get_current_user
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.bot import PortalTrialRequest, SafetyUpdateRequest, StartBotRequest

router = APIRouter(tags=["bot"])


@router.post("/api/bot/start")
def api_start_bot(payload: StartBotRequest, request: Request, usecase: StartBot = Depends(start_bot_usecase)):
    user = require_user(get_current_user(request))
    try:
        result = usecase.execute(user, payload.platform, payload.keyword, payload.location, payload.max_applies, bool(payload.dry_run))
    except DomainError as exc:
        raise http_error(exc)
    if not result.started:
        return {"status": "error", "message": "Otomasi sudah sedang berjalan!"}
    return {"status": "success", "message": f"Otomasi {result.platform.upper()} berhasil dijalankan di latar belakang!"}


@router.post("/api/bot/stop")
def api_stop_bot(request: Request, usecase: StopBot = Depends(stop_bot_usecase)):
    user = require_user(get_current_user(request))
    try:
        usecase.execute(user)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Otomasi berhasil dihentikan."}


@router.post("/api/bot/logs/clear")
def api_clear_bot_logs(request: Request, usecase: ClearBotLogs = Depends(clear_bot_logs_usecase)):
    user = require_user(get_current_user(request))
    usecase.execute(user["id"])
    return {"status": "success", "message": "Riwayat aktivitas Web Autopilot berhasil dibersihkan."}


@router.get("/api/bot/status")
def api_bot_status(request: Request, usecase: GetBotStatus = Depends(bot_status_usecase)):
    user = require_user(get_current_user(request))
    return usecase.execute(user["id"])


@router.get("/api/logs")
def api_get_logs(request: Request, limit: int = Query(50, ge=1, le=500), usecase: GetRecentLogs = Depends(recent_logs_usecase)):
    user = require_user(get_current_user(request))
    return {"status": "success", "logs": usecase.execute(user["id"], limit)}


@router.get("/api/bot/safety")
def api_get_safety(request: Request, usecase: GetSafety = Depends(safety_usecase)):
    user = require_user(get_current_user(request))
    return usecase.execute(user)


@router.post("/api/bot/safety")
def api_update_safety(payload: SafetyUpdateRequest, request: Request, usecase: UpdateSafety = Depends(update_safety_usecase)):
    user = require_user(get_current_user(request))
    try:
        result = usecase.execute(user, payload.daily_quota)
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", **result}


@router.post("/api/bot/verify-portal-trial")
def api_verify_portal_trial(payload: PortalTrialRequest, request: Request, usecase: VerifyPortalTrial = Depends(verify_portal_trial_usecase)):
    """Enforce 1 portal account (SHA-256 hashed in the browser) = 1 trial, for life."""
    user = require_user(get_current_user(request))
    try:
        return usecase.execute(user, payload.platform, payload.portal_hash)
    except DomainError as exc:
        raise http_error(exc)
