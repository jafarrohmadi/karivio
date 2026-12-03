#!/usr/bin/env python3
"""
handlers/auth.py
Authentication controller: cookies, request-level throttling and response shaping.
Account rules live in domain/auth.py, flows in application/usecases/auth/.
"""
import urllib.parse

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from application.usecases.auth.account import DeleteAccount, GetReferralSummary, RevokeSessions
from application.usecases.auth.extension_link import LinkExtension
from application.usecases.auth.login import Login, LoginCommand
from application.usecases.auth.password_reset import RequestPasswordReset, ResetPassword
from application.usecases.auth.register import Register, RegisterCommand
from core.authz import get_tier_policy, require_user
from core.config import settings
from core.container import (
    delete_account_usecase,
    link_extension_usecase,
    login_usecase,
    referral_summary_usecase,
    register_usecase,
    request_password_reset_usecase,
    reset_password_usecase,
    revoke_sessions_usecase,
)
from core.deps import _is_secure_request, get_current_user, unlocked_vault_keys
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from domain.entities.user import User
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.auth import (
    DeleteAccountRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)

router = APIRouter(tags=["auth"])

SESSION_COOKIE = "karivio_session"
SESSION_COOKIE_MAX_AGE = 86400 * 30


def _client_ip(request: Request, default: str = "127.0.0.1") -> str:
    return request.client.host if request.client else default


def _set_session_cookie(request: Request, response: Response, token: str) -> None:
    response.set_cookie(
        key=SESSION_COOKIE, value=token, max_age=SESSION_COOKIE_MAX_AGE,
        httponly=True, samesite="lax", secure=_is_secure_request(request),
    )


def _session_user(user: User) -> dict:
    policy = get_tier_policy(user.to_dict())
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "tier": policy["tier"],
        "tier_label": policy["label"],
        "entitlements": policy,
        "status": user.status or "ACTIVE",
    }


@router.post("/api/auth/login")
def api_auth_login(payload: LoginRequest, request: Request, response: Response, usecase: Login = Depends(login_usecase)):
    try:
        result = usecase.execute(LoginCommand(payload.email, payload.password, _client_ip(request)))
    except DomainError as exc:
        raise http_error(exc)
    _set_session_cookie(request, response, result.token)
    return {"status": "success", "message": "Berhasil masuk!", "user": _session_user(result.user), "token": result.token}


@router.post("/api/auth/register")
def api_auth_register(payload: RegisterRequest, request: Request, response: Response, usecase: Register = Depends(register_usecase)):
    check_endpoint_rate_limit(
        "register",
        _client_ip(request),
        limit=5,
        window_sec=600,
        message="Terlalu banyak percobaan pendaftaran dari perangkat ini. Silakan coba lagi dalam 10 menit.",
    )
    try:
        result = usecase.execute(RegisterCommand(
            email=payload.email,
            full_name=payload.full_name or payload.name,
            whatsapp=payload.whatsapp,
            password=payload.password,
            referral_code=payload.referral_code,
        ))
    except DomainError as exc:
        raise http_error(exc)
    _set_session_cookie(request, response, result.token)
    # to_public_dict(): the password hash is never sent to the client
    return {"status": "success", "message": "Pendaftaran berhasil!", "user": result.user.to_public_dict(), "token": result.token}


@router.get("/api/referral/me")
def api_get_my_referral(request: Request, usecase: GetReferralSummary = Depends(referral_summary_usecase)):
    user = require_user(get_current_user(request))
    summary = usecase.execute(user["id"], user.get("full_name", ""))
    origin = (settings.public_base_url or str(request.base_url)).rstrip("/")
    ref_link = f"{origin}/register?ref={summary['referral_code']}"
    wa_text = (
        f"Halo! Aku pakai Karivio buat kirim lamaran otomatis ke JobStreet, LinkedIn & Glints "
        f"+ latihan interview AI. Daftar lewat link ini ya: {ref_link}"
    )
    summary["referral_link"] = ref_link
    summary["wa_share_url"] = f"https://api.whatsapp.com/send?text={urllib.parse.quote(wa_text)}"
    return {"status": "success", "referral": summary}


@router.post("/api/account/delete")
@router.delete("/api/account/delete")
def api_delete_account(
    payload: DeleteAccountRequest, request: Request, response: Response,
    usecase: DeleteAccount = Depends(delete_account_usecase),
):
    current = get_current_user(request)
    if not current:
        raise HTTPException(status_code=401, detail="Sesi masuk tidak valid.")
    try:
        usecase.execute(User.from_row(current), payload.password)
    except DomainError as exc:
        raise http_error(exc)
    response.delete_cookie(SESSION_COOKIE)
    return {"status": "success", "message": "Akun dan seluruh data pribadi Anda telah dihapus permanen sesuai UU PDP No. 27/2022."}


@router.get("/api/auth/me")
def api_auth_me(request: Request):
    user = get_current_user(request)
    if not user:
        return {"authenticated": False}
    policy = get_tier_policy(user)
    return {
        "authenticated": True,
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "tier": policy["tier"],
            "tier_label": policy["label"],
            "entitlements": policy,
            "status": user.get("status", "ACTIVE"),
            "whatsapp": user.get("whatsapp", ""),
        },
    }


@router.post("/api/auth/logout")
def api_auth_logout(request: Request, response: Response, usecase: RevokeSessions = Depends(revoke_sessions_usecase)):
    """Revokes the session (cookie and Bearer token) and locks the in-memory vault key."""
    user = get_current_user(request)
    if user and user.get("id"):
        unlocked_vault_keys.pop(user["id"], None)
    auth_hdr = request.headers.get("Authorization", "")
    bearer = auth_hdr[7:].strip() if auth_hdr.startswith("Bearer ") else None
    usecase.execute([request.cookies.get(SESSION_COOKIE), bearer])
    response.delete_cookie(key=SESSION_COOKIE)
    return {"status": "success", "message": "Sesi berhasil dicabut & brankas data dikunci kembali."}


@router.post("/api/auth/extension-token")
def api_auth_extension_token(request: Request, usecase: LinkExtension = Depends(link_extension_usecase)):
    """Gives the installed extension its own session, so the user does not sign in again in the side panel.

    Called by the dashboard's own script. The custom header cannot be sent cross-site without a CORS
    preflight, and only a cookie session (not a Bearer token) may mint a token.
    """
    if request.headers.get("X-Karivio-Ext-Link") != "1":
        raise HTTPException(status_code=400, detail="Permintaan tidak valid.")
    user = require_user(get_current_user(request))
    check_endpoint_rate_limit(
        "extension_link", user["id"], limit=10, window_sec=3600,
        message="Terlalu sering menghubungkan ekstensi. Coba lagi nanti.",
    )
    try:
        token = usecase.execute(user, via_cookie=bool(request.cookies.get(SESSION_COOKIE)))
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "token": token, "email": user["email"]}


@router.post("/api/auth/forgot-password")
def api_auth_forgot_password(
    payload: ForgotPasswordRequest, request: Request,
    usecase: RequestPasswordReset = Depends(request_password_reset_usecase),
):
    """Creates a 30-minute reset token (anti-enumeration, rate limited)."""
    client_ip = _client_ip(request)
    check_endpoint_rate_limit(
        "forgot_pw",
        client_ip,
        limit=5,
        window_sec=900,
        message="Terlalu banyak permintaan reset sandi. Silakan coba lagi 15 menit lagi.",
    )
    try:
        # Never build the emailed link from the client's Host header (reset-link poisoning).
        usecase.execute(payload.email, settings.public_base_url or str(request.base_url))
    except DomainError as exc:
        raise http_error(exc)
    # The reset link only ever travels by email. Returning it here would let anyone who knows an
    # address take over the account (behind a local reverse proxy every client looks like 127.0.0.1).
    return {
        "status": "success",
        "message": "Jika email terdaftar di Karivio, tautan reset kata sandi telah dikirim (berlaku 30 menit).",
    }


@router.post("/api/auth/reset-password")
def api_auth_reset_password(payload: ResetPasswordRequest, usecase: ResetPassword = Depends(reset_password_usecase)):
    """Changes the password with a valid reset token and revokes all older sessions."""
    try:
        user_id = usecase.execute(payload.token, payload.new_password or payload.password)
    except DomainError as exc:
        raise http_error(exc)
    unlocked_vault_keys.pop(user_id, None)
    return {"status": "success", "message": "Kata sandi berhasil diperbarui. Silakan masuk dengan kata sandi baru Anda."}
