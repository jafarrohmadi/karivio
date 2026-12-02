#!/usr/bin/env python3
"""
handlers/profile.py
Profile controller: profile read/save, CV import, personal-data vault, profile picker and AI settings.
Rules live in domain/profile.py and domain/vault.py; flows in application/usecases/profile/.
"""
import os
from typing import Any, Dict

from fastapi import APIRouter, Depends, File, Request, UploadFile
from starlette.concurrency import run_in_threadpool

from application.usecases.profile.import_cv import ImportCv, ImportCvCommand
from application.usecases.profile.profile import (
    DescribeActiveProfile,
    GetAiSettings,
    GetProfile,
    LockVault,
    SaveProfile,
    UnlockVault,
)
from core.authz import get_tier_policy, normalize_tier, require_user
from core.container import (
    active_profile_usecase,
    ai_settings_usecase,
    get_profile_usecase,
    import_cv_usecase,
    lock_vault_usecase,
    save_profile_usecase,
    unlock_vault_usecase,
)
from core.deps import get_active_vault_key, get_config_data, get_current_user
from core.middleware import check_rate_limit as check_endpoint_rate_limit
from domain.exceptions import DomainError
from handlers.error_mapping import http_error
from schemas.profile import SwitchProfileRequest, VaultUnlockRequest

router = APIRouter(tags=["profile"])


@router.get("/api/profile")
def api_get_profile(request: Request, usecase: GetProfile = Depends(get_profile_usecase)):
    user = require_user(get_current_user(request))
    return usecase.execute(user, get_active_vault_key(user, request))


@router.post("/api/profile")
def api_save_profile(payload: Dict[str, Any], request: Request, usecase: SaveProfile = Depends(save_profile_usecase)):
    # The body is the profile document itself (free-form JSON), so it stays a plain dict.
    user = require_user(get_current_user(request))
    try:
        vault_enabled = usecase.execute(user, payload, get_active_vault_key(user, request))
    except DomainError as exc:
        raise http_error(exc)
    return {"status": "success", "message": "Profil berhasil disimpan ke database!", "vault_enabled": vault_enabled}


@router.post("/api/profile/import-cv")
async def api_import_cv_to_profile(request: Request, file: UploadFile = File(...), usecase: ImportCv = Depends(import_cv_usecase)):
    """CV (.pdf/.docx) -> profile fields + an ATS-format PDF saved as the active CV for the extension."""
    user = require_user(get_current_user(request))
    check_endpoint_rate_limit(
        "profile_import_cv",
        user["id"],
        limit=8,
        window_sec=300,
        message="Batas unggah & parse CV sementara tercapai (maks 8x per 5 menit). Mohon tunggu sebentar.",
    )
    tier = normalize_tier(user.get("tier"))
    can_use_ai = bool(get_tier_policy(user).get("can_gemini_ai")) or tier == "ADMIN"
    api_key = ""
    if can_use_ai:
        cfg = get_config_data() or {}
        api_key = str((cfg.get("ai_settings") or {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()
    content = await file.read()
    try:
        # Rendering the PDF uses Playwright's sync API, which cannot run inside the event loop.
        result = await run_in_threadpool(usecase.execute, ImportCvCommand(
            user=user, tier=tier, can_use_ai=can_use_ai, gemini_api_key=api_key,
            vault_key=get_active_vault_key(user, request), filename=file.filename or "cv.pdf", content=content,
        ))
    except DomainError as exc:
        raise http_error(exc)
    return {
        "status": "ok",
        "ai_powered": result.ai_powered,
        "saved_pdf_filename": result.saved_pdf_filename,
        "ats_pdf_filename": result.ats_pdf_filename,
        "ats_pdf_url": result.ats_pdf_url,
        "counts": result.counts,
        "message": "CV berhasil dipindai, profil terisi otomatis, & CV versi ATS Karivio siap diunduh!",
    }


@router.post("/api/profile/vault/unlock")
def api_unlock_profile_vault(payload: VaultUnlockRequest, request: Request, usecase: UnlockVault = Depends(unlock_vault_usecase)):
    """Opens the personal-data vault for this session with the user's PIN (or creates it on first use)."""
    user = require_user(get_current_user(request))
    try:
        opened = usecase.execute(user, payload.vault_key or payload.pin)
    except DomainError as exc:
        raise http_error(exc)
    return {
        "status": "success",
        "message": (
            "Brankas Keamanan Data berhasil diaktifkan & di-decode untuk sesi ini!"
            if opened.created else "Kode Keamanan valid! Data pribadi berhasil di-decode."
        ),
        "profile": opened.profile,
        "vault_security": opened.profile.get("vault_security"),
    }


@router.post("/api/profile/vault/lock")
def api_lock_profile_vault(request: Request, usecase: LockVault = Depends(lock_vault_usecase)):
    """Locks personal data again by dropping the decryption key from memory."""
    user = require_user(get_current_user(request))
    profile = usecase.execute(user)
    return {
        "status": "success",
        "message": "Brankas data berhasil dikunci kembali! Data sensitif kini terenkripsi & tersensor.",
        "profile": profile,
        "vault_security": profile.get("vault_security"),
    }


@router.get("/api/profiles")
def api_get_profiles_compat(request: Request, usecase: DescribeActiveProfile = Depends(active_profile_usecase)):
    user = require_user(get_current_user(request))
    info = usecase.execute(user)
    return {"active": info["id"], "profiles": [{"id": info["id"], "key": info["id"], "name": info["name"], "role": info["role"], "is_active": True}]}


@router.post("/api/profiles/switch")
def api_switch_profile_compat(payload: SwitchProfileRequest, request: Request, usecase: DescribeActiveProfile = Depends(active_profile_usecase)):
    user = require_user(get_current_user(request))
    info = usecase.execute(user, combine_first_last=False)
    return {
        "status": "success",
        "message": f"Profil kandidat aktif: {info['name']} ({info['role']})",
        "profile": {"name": info["name"], "key": info["id"]},
    }


@router.get("/api/ai/settings")
def api_get_ai_settings(request: Request, usecase: GetAiSettings = Depends(ai_settings_usecase)):
    require_user(get_current_user(request))
    return usecase.execute()
