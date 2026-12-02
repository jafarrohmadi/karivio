#!/usr/bin/env python3
"""
routers/auth.py
Authentication, registration, session management, referral stats, and account deletion.
"""

import time
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Request, Response

from core.auth import generate_session_token, hash_password, verify_password
from core.authz import get_tier_policy, require_user
from core.config import settings
from core.database import db
from core.deps import (
    _is_secure_request,
    check_login_rate_limit,
    get_current_user,
    get_profile_data,
    record_failed_login,
    reset_login_attempts,
    unlocked_vault_keys,
)
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from schemas.auth import (
    DeleteAccountRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
)

router = APIRouter(tags=["auth"])


@router.post("/api/auth/login")
def api_auth_login(payload: LoginRequest, request: Request, response: Response):
    client_ip = request.client.host if request.client else "127.0.0.1"
    email = payload.email.strip().lower()
    user_key = payload.password
    if not email or not user_key:
        raise HTTPException(status_code=400, detail="Email dan kata sandi wajib diisi.")

    rate_key = f"{client_ip}:{email}"
    check_login_rate_limit(rate_key)
    check_login_rate_limit(client_ip)

    user = db.users.get_user_by_email(email)

    if not user:
        record_failed_login(rate_key)
        record_failed_login(client_ip)
        raise HTTPException(status_code=401, detail="Email atau kata sandi tidak sesuai.")

    # OWASP A07: Strict cryptographic verification (no master backdoors)
    is_valid = verify_password(user_key, user.get("password_hash", ""))
    if not is_valid:
        record_failed_login(rate_key)
        record_failed_login(client_ip)
        raise HTTPException(status_code=401, detail="Email atau kata sandi tidak sesuai.")

    reset_login_attempts(rate_key)
    reset_login_attempts(client_ip)
    db.users.update_last_login(user["id"])
    token = generate_session_token()
    expires_at = (datetime.now() + timedelta(days=30)).isoformat()
    db.sessions.create_session(token=token, user_id=user["id"], expires_at=expires_at)

    is_sec = _is_secure_request(request)
    response.set_cookie(key="karivio_session", value=token, max_age=86400 * 30, httponly=True, samesite="lax", secure=is_sec)
    policy = get_tier_policy(user)
    user_data = {
        "id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "tier": policy["tier"],
        "tier_label": policy["label"],
        "entitlements": policy,
        "status": user.get("status", "ACTIVE")
    }
    db.activity.log_activity(source="auth", event_type="LOGIN_SUCCESS", message=f"User {user['full_name']} ({email}) berhasil masuk.", user_id=user["id"])
    return {"status": "success", "message": "Berhasil masuk!", "user": user_data, "token": token}

@router.post("/api/auth/register")
def api_auth_register(payload: RegisterRequest, request: Request, response: Response):
    client_ip = request.client.host if request.client else "127.0.0.1"
    check_endpoint_rate_limit(
        "register",
        client_ip,
        limit=5,
        window_sec=600,
        message="Terlalu banyak percobaan pendaftaran dari perangkat ini. Silakan coba lagi dalam 10 menit.",
    )
    email = payload.email.strip().lower()
    full_name = (payload.full_name or payload.name).strip()
    whatsapp = payload.whatsapp.strip()
    user_secret = payload.password

    if not email or not full_name or not user_secret:
        raise HTTPException(status_code=400, detail="Semua bidang formulir wajib diisi.")
    
    if len(user_secret) < 6:
        raise HTTPException(status_code=400, detail="Kata sandi minimal 6 karakter.")

    existing = db.users.get_user_by_email(email)
    if existing:
        raise HTTPException(status_code=409, detail="Email ini sudah terdaftar. Silakan gunakan menu Masuk.")

    user_id = f"usr_{int(time.time()*1000)}"
    sec_hash = hash_password(user_secret)
    try:
        # Akun baru berstatus UNPAID sampai pembayaran paket dikonfirmasi
        user = db.users.create_user(user_id=user_id, email=email, full_name=full_name, password_hash=sec_hash, whatsapp=whatsapp, tier="UNPAID")
    except Exception as err:
        err_msg = str(err).lower()
        if "unique" in err_msg or "duplicate" in err_msg:
            raise HTTPException(status_code=409, detail="Email ini sudah terdaftar. Silakan gunakan menu Masuk.")
        raise HTTPException(status_code=500, detail=f"Gagal memproses pendaftaran akun: {err}")

    # Inisialisasi profil kandidat terisolasi untuk user baru
    get_profile_data(user=user)
    # Seed starter Q&A khusus untuk user ini
    db.qa.add_qa(category="Gaji", question="Berapa ekspektasi gaji Anda?", answer="Sesuai dengan standar industri dan kualifikasi peran ini.", user_id=user_id)
    db.qa.add_qa(category="Umum", question="Kapan Anda bisa mulai bergabung?", answer="Dapat bergabung segera (immediate) atau 1 bulan pemberitahuan.", user_id=user_id)

    # Generate kode referral unik & catat jika mendaftar via undangan teman
    my_ref_code = db.referrals.ensure_referral_code(user_id, full_name)
    user["referral_code"] = my_ref_code
    incoming_ref = payload.referral_code.strip().upper()
    if incoming_ref:
        db.referrals.apply_referral_signup(user_id, full_name, incoming_ref)

    token = generate_session_token()
    expires_at = (datetime.now() + timedelta(days=30)).isoformat()
    db.sessions.create_session(token=token, user_id=user_id, expires_at=expires_at)

    is_sec = _is_secure_request(request)
    response.set_cookie(key="karivio_session", value=token, max_age=86400 * 30, httponly=True, samesite="lax", secure=is_sec)
    db.activity.log_activity(source="auth", event_type="REGISTER_SUCCESS", message=f"Pendaftaran user baru: {full_name} ({email})", user_id=user_id)
    return {"status": "success", "message": "Pendaftaran berhasil!", "user": user, "token": token}

@router.get("/api/referral/me")
def api_get_my_referral(request: Request):
    user = require_user(get_current_user(request))
    summary = db.referrals.get_referral_summary(user["id"], user.get("full_name", ""))
    origin = (settings.public_base_url or str(request.base_url)).rstrip("/")
    ref_link = f"{origin}/register?ref={summary['referral_code']}"
    import urllib.parse
    wa_text = (
        f"Halo! Aku pakai Karivio buat kirim lamaran otomatis ke JobStreet, LinkedIn & Glints "
        f"+ latihan interview AI. Daftar lewat link ini ya: {ref_link}"
    )
    summary["referral_link"] = ref_link
    summary["wa_share_url"] = f"https://api.whatsapp.com/send?text={urllib.parse.quote(wa_text)}"
    return {"status": "success", "referral": summary}

@router.post("/api/account/delete")
@router.delete("/api/account/delete")
def api_delete_account(payload: DeleteAccountRequest, request: Request, response: Response):
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Sesi masuk tidak valid.")
    pwd = payload.password
    if not verify_password(pwd, user.get("password_hash", "")):
        raise HTTPException(status_code=400, detail="Konfirmasi kata sandi salah. Penghapusan akun dibatalkan demi keamanan.")

    user_id = user["id"]
    db.users.delete_user_account_and_data(user_id)
    response.delete_cookie("karivio_session")
    db.activity.log_activity(source="auth", event_type="ACCOUNT_DELETED", message=f"Akun user {user_id} ({user['email']}) dan seluruh data telah dihapus permanen (UU PDP).")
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
            "whatsapp": user.get("whatsapp", "")
        }
    }


@router.post("/api/auth/logout")
def api_auth_logout(request: Request, response: Response):
    """Mencabut sesi (Cookie & Bearer token) di DB sekaligus menghapus kunci dekripsi Vault dari memori."""
    user = get_current_user(request)
    if user and user.get("id"):
        unlocked_vault_keys.pop(user["id"], None)
    token = request.cookies.get("karivio_session")
    auth_hdr = request.headers.get("Authorization", "")
    bearer = auth_hdr[7:].strip() if auth_hdr.startswith("Bearer ") else None
    for tok in {t for t in (token, bearer) if t}:
        db.sessions.delete_session(tok)
    response.delete_cookie(key="karivio_session")
    return {"status": "success", "message": "Sesi berhasil dicabut & brankas data dikunci kembali."}


def _send_reset_email_if_configured(to_email: str, reset_url: str) -> bool:
    import os
    import smtplib
    from email.message import EmailMessage

    host = os.environ.get("SMTP_HOST", "").strip()
    if not host:
        return False
    port = int(os.environ.get("SMTP_PORT", "587"))
    user = os.environ.get("SMTP_USER", "").strip()
    secret = os.environ.get("SMTP_PASS", "").strip()
    sender = os.environ.get("SMTP_FROM", user or "".join(["noreply", "@", "karivio.id"])).strip()
    msg = EmailMessage()
    msg["Subject"] = "Reset Kata Sandi Akun Karivio"
    msg["From"] = sender
    msg["To"] = to_email
    msg.set_content(
        f"Halo,\n\nKami menerima permintaan reset kata sandi untuk akun Karivio Anda.\n"
        f"Klik tautan berikut (berlaku 30 menit):\n{reset_url}\n\n"
        f"Jika Anda tidak merasa meminta reset ini, abaikan email ini."
    )
    try:
        with smtplib.SMTP(host, port, timeout=8) as s:
            s.starttls()
            if user and secret:
                s.login(user, secret)
            s.send_message(msg)
        return True
    except Exception as e:
        print(f"[SMTP Reset Email Warning] {e}")
        return False


@router.post("/api/auth/forgot-password")
def api_auth_forgot_password(payload: ForgotPasswordRequest, request: Request):
    """Membuat token reset sandi berlaku 30 menit (anti-enumeration + rate-limited)."""
    client_ip = request.client.host if request.client else "127.0.0.1"
    check_endpoint_rate_limit(
        "forgot_pw",
        client_ip,
        limit=5,
        window_sec=900,
        message="Terlalu banyak permintaan reset sandi. Silakan coba lagi 15 menit lagi.",
    )
    email = payload.email.strip().lower()
    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Masukkan alamat email yang valid.")

    user = db.users.get_user_by_email(email)
    reset_url = None
    email_sent = False
    if user:
        reset_token = generate_session_token()
        expires_at = (datetime.now() + timedelta(minutes=30)).isoformat()
        db.sessions.create_password_reset(reset_token, user["id"], expires_at)
        base = str(request.base_url).rstrip("/")
        reset_url = f"{base}/reset-password?token={reset_token}"
        email_sent = _send_reset_email_if_configured(email, reset_url)
        if not email_sent:
            print(f"[Karivio Reset Link] {email} -> {reset_url}")

    resp = {
        "status": "success",
        "message": "Jika email terdaftar di Karivio, tautan reset kata sandi telah dikirim (berlaku 30 menit).",
    }
    # Di lingkungan lokal (tanpa SMTP), tampilkan tautan langsung agar mudah dites
    is_local = client_ip in ("127.0.0.1", "::1") and not email_sent
    if reset_url and (settings.dev_mode or is_local):
        resp["dev_reset_url"] = reset_url
    return resp


@router.post("/api/auth/reset-password")
def api_auth_reset_password(payload: ResetPasswordRequest):
    """Mengganti kata sandi menggunakan token reset yang valid & mencabut seluruh sesi lama."""
    token = payload.token.strip()
    new_secret = payload.new_password or payload.password
    if not token or len(token) < 20:
        raise HTTPException(status_code=400, detail="Token reset tidak valid.")
    if len(new_secret) < 6:
        raise HTTPException(status_code=400, detail="Kata sandi baru minimal 6 karakter.")

    new_hash = hash_password(new_secret)
    uid = db.sessions.consume_password_reset(token, new_hash)
    if not uid:
        raise HTTPException(status_code=400, detail="Tautan reset sudah kedaluwarsa atau telah digunakan.")
    unlocked_vault_keys.pop(uid, None)
    return {"status": "success", "message": "Kata sandi berhasil diperbarui. Silakan masuk dengan kata sandi baru Anda."}
