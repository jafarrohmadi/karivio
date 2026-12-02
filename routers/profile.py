#!/usr/bin/env python3
"""
routers/profile.py
Candidate profile CRUD, UU PDP vault lock/unlock, and AI settings.
"""

import os
from datetime import datetime

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from core.auth import decrypt_vault_payload
from core.authz import get_tier_policy, normalize_tier, require_user
from core.database import db
from core.deps import (
    OUTPUT_DIR,
    get_active_vault_key,
    get_config_data,
    get_current_user,
    get_profile_data,
    is_profile_vault_encrypted,
    save_config_data,
    save_profile_data,
    unlocked_vault_keys,
)
from core.middleware import check_rate_limit as check_endpoint_rate_limit

from schemas.profile import SwitchProfileRequest, VaultUnlockRequest
router = APIRouter(tags=["profile"])


@router.get("/api/profile")
def api_get_profile(request: Request):
    user = require_user(get_current_user(request))
    vkey = get_active_vault_key(user, request)
    profile = get_profile_data(user=user, vault_key=vkey)
    p_info = profile.get("personal_info", {})
    return {
        "profile": profile,
        "personal_info": p_info,
        "education": profile.get("education", []),
        "experiences": profile.get("experiences", []),
        "skills": profile.get("skills", []),
        "summary": profile.get("summary", ""),
        "expected_salary": profile.get("expected_salary", "8000000"),
        "vault_security": profile.get("vault_security", {"enabled": False, "locked": False, "unlocked": False}),
        "search_settings": {
            "keywords": profile.get("target_keywords", []),
            "blacklist_keywords": profile.get("blacklist_keywords", []),
            "location": p_info.get("city", "Jakarta"),
            "limit_per_session": 5
        },
        "answers_mapping": {
            "expected_salary": profile.get("expected_salary", "8000000"),
            "experience_years": str(max(1, len(profile.get("experiences", [])) * 2))
        }
    }

@router.post("/api/profile")
def api_save_profile(payload: dict, request: Request):
    user = require_user(get_current_user(request))
    try:
        uid = user["id"]
        vkey = payload.get("vault_key") or get_active_vault_key(user, request)
        if vkey:
            unlocked_vault_keys[uid] = vkey.strip()
        prof_data = payload.get("profile", payload)
        if "search_settings" in payload and isinstance(payload["search_settings"], dict):
            if "blacklist_keywords" in payload["search_settings"]:
                prof_data["blacklist_keywords"] = payload["search_settings"]["blacklist_keywords"]
        save_profile_data(prof_data, user=user, vault_key=vkey)
        
        # Simpan pengaturan ke config.json hanya untuk akun demo
        if uid in ("demo", "usr_demo") and ("search_settings" in payload or "answers_mapping" in payload):
            cfg = get_config_data()
            if "search_settings" in payload:
                cfg["search_settings"] = payload["search_settings"]
            if "answers_mapping" in payload:
                cfg["answers_mapping"] = payload["answers_mapping"]
            save_config_data(cfg)

        db.activity.log_activity(source="user", event_type="PROFILE_UPDATE", message=f"Profil & CV untuk {prof_data.get('personal_info', {}).get('full_name', 'kandidat')} berhasil diperbarui.", user_id=uid)
        return {"status": "success", "message": "Profil berhasil disimpan ke database!", "vault_enabled": bool(vkey)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/profile/import-cv")
async def api_import_cv_to_profile(request: Request, file: UploadFile = File(...)):
    """Upload CV (.pdf / .docx) -> ekstrak otomatis ke Profil Karivio + simpan CV PDF aktif untuk Auto-Upload Ekstensi."""
    from core.cv_parser import extract_text_from_cv_bytes, parse_cv_to_profile

    user = require_user(get_current_user(request))
    uid = user["id"]
    check_endpoint_rate_limit(
        "profile_import_cv",
        uid,
        limit=8,
        window_sec=300,
        message="Batas unggah & parse CV sementara tercapai (maks 8x per 5 menit). Mohon tunggu sebentar.",
    )

    filename = (file.filename or "cv.pdf").strip()
    ext = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if ext not in ("pdf", "docx"):
        raise HTTPException(status_code=400, detail="Format file tidak didukung. Unggah CV berformat .pdf atau .docx.")

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Berkas CV kosong.")
    if len(raw_bytes) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Ukuran berkas CV maksimal 5 MB.")

    try:
        raw_text = extract_text_from_cv_bytes(raw_bytes, filename)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gagal membaca teks dari berkas CV: {str(e)}")

    if not raw_text or len(raw_text.strip()) < 30:
        raise HTTPException(
            status_code=400,
            detail="Teks CV tidak terbaca (kemungkinan PDF hasil scan gambar). Gunakan CV PDF berbasis teks atau DOCX.",
        )

    cfg = get_config_data() or {}
    policy = get_tier_policy(user)
    user_tier = normalize_tier(user.get("tier"))
    api_key = ""
    if policy.get("can_gemini_ai") or user_tier == "ADMIN":
        api_key = str((cfg.get("ai_settings") or {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY") or "").strip()

    parsed = parse_cv_to_profile(raw_text, api_key=api_key, user_id=uid, tier=user_tier)

    # Wajib buka / buat PIN Brankas Data terlebih dahulu sebelum menyimpan PII hasil import CV
    vkey = get_active_vault_key(user, request)
    if not vkey:
        raise HTTPException(
            status_code=423,
            detail="🔒 Brankas Data Pribadi sedang terkunci. Buat / masukkan PIN Pengaman Anda terlebih dahulu agar data CV langsung terenkripsi Zero-Knowledge.",
        )
    existing = get_profile_data(user=user, vault_key=vkey) or {}
    merged = dict(existing)
    ex_pi = dict(existing.get("personal_info") or {})
    new_pi = parsed.get("personal_info") or {}
    filled_pi = 0
    for k, val in new_pi.items():
        if val and str(val).strip():
            ex_pi[k] = str(val).strip()
            filled_pi += 1
    merged["personal_info"] = ex_pi
    if ex_pi.get("full_name"):
        merged["full_name"] = ex_pi["full_name"]
    if ex_pi.get("city"):
        merged["city"] = ex_pi["city"]
    if ex_pi.get("about"):
        merged["summary"] = ex_pi["about"]

    if parsed.get("education"):
        merged["education"] = parsed["education"]
    if parsed.get("experiences"):
        merged["experiences"] = parsed["experiences"]
    if parsed.get("skills"):
        merged["skills"] = parsed["skills"]
    if parsed.get("target_keywords"):
        merged["target_keywords"] = parsed["target_keywords"]

    save_profile_data(merged, user=user, vault_key=vkey)

    # Sekalian buatkan CV baru berformat ATS Karivio (.pdf) dari data yang baru diekstrak!
    safe_person = "".join(c if c.isalnum() else "_" for c in (ex_pi.get("full_name") or "Kandidat")).strip("_") or "Kandidat"
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    ats_pdf_filename = ""
    ats_pdf_url = ""
    try:
        from core.cv_tailor import analyze_and_tailor_cv, render_ats_cv_html
        from playwright.sync_api import sync_playwright

        top_role = (merged.get("target_keywords") or [ex_pi.get("headline") or ""])[0]
        analyzed = analyze_and_tailor_cv(profile=merged, job_title=str(top_role or ""), company="", job_description="")
        cv_html = render_ats_cv_html(profile=merged, tailored=analyzed["tailored"], template="executive")
        ats_pdf_filename = f"CV_ATS_Karivio_{safe_person}_{ts}.pdf"
        ats_pdf_path = os.path.join(OUTPUT_DIR, ats_pdf_filename)
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(cv_html, wait_until="load")
            page.pdf(
                path=ats_pdf_path,
                format="A4",
                print_background=True,
                margin={"top": "12mm", "bottom": "12mm", "left": "14mm", "right": "14mm"},
            )
            browser.close()
        db.generated_forms.record_generated_form(
            original_filename=f"CV_ATS_From_{filename[:80]}",
            output_filename=ats_pdf_filename,
            file_path=ats_pdf_path,
            matched_count=filled_pi,
            matched_details=[],
            user_id=uid,
        )
        ats_pdf_url = f"/api/forms/download/{ats_pdf_filename}"
    except Exception as e:
        print(f"[CV Import ATS PDF render warning] {e}")

    # Fallback: jika render ATS PDF gagal namun file asli adalah PDF, simpan PDF asli sebagai CV aktif
    saved_pdf_filename = ats_pdf_filename
    if not saved_pdf_filename and ext == "pdf":
        saved_pdf_filename = f"CV_Upload_{safe_person}_{ts}.pdf"
        pdf_path = os.path.join(OUTPUT_DIR, saved_pdf_filename)
        with open(pdf_path, "wb") as out_f:
            out_f.write(raw_bytes)
        try:
            db.generated_forms.record_generated_form(
                original_filename=filename[:120],
                output_filename=saved_pdf_filename,
                file_path=pdf_path,
                matched_count=filled_pi,
                matched_details=[],
                user_id=uid,
            )
            ats_pdf_url = f"/api/forms/download/{saved_pdf_filename}"
        except Exception as e:
            print(f"[CV Import PDF log warning] {e}")

    db.activity.log_activity(
        source="user",
        event_type="CV_IMPORT",
        message=f"Import CV ({filename}) + upgrade ke format ATS Karivio ({saved_pdf_filename}): {len(parsed.get('experiences') or [])} pengalaman, {len(parsed.get('education') or [])} pendidikan, {len(parsed.get('skills') or [])} keahlian.",
        user_id=uid,
    )
    return {
        "status": "ok",
        "ai_powered": bool(parsed.get("ai_powered")),
        "saved_pdf_filename": saved_pdf_filename,
        "ats_pdf_filename": ats_pdf_filename,
        "ats_pdf_url": ats_pdf_url,
        "counts": {
            "personal_fields": filled_pi,
            "experiences": len(parsed.get("experiences") or []),
            "education": len(parsed.get("education") or []),
            "skills": len(parsed.get("skills") or []),
        },
        "message": "CV berhasil dipindai, profil terisi otomatis, & CV versi ATS Karivio siap diunduh!",
    }


@router.post("/api/profile/vault/unlock")
def api_unlock_profile_vault(payload: VaultUnlockRequest, request: Request):
    """
    Menerima Kode Keamanan (PIN / Passphrase) dari user untuk mendekripsi (decode)
    brankas data pribadi kandidat di memori sesi aktif.
    """
    user = require_user(get_current_user(request))
    uid = user["id"]
    vkey = (payload.vault_key or payload.pin or "").strip()
    if not vkey or len(vkey) < 4:
        raise HTTPException(status_code=400, detail="Kode Keamanan / PIN minimal 4 karakter.")

    cand = db.profiles.get_candidate_profile(uid)
    if cand and is_profile_vault_encrypted(cand):
        extra = cand.get("personal_info_extra") if isinstance(cand.get("personal_info_extra"), dict) else {}
        blob = str(extra.get("_vault_blob", ""))
        test_dec = decrypt_vault_payload(blob, vkey) if blob else decrypt_vault_payload(str(cand.get("phone", "")), vkey)
        if test_dec is None:
            raise HTTPException(status_code=403, detail="Kode Keamanan / PIN salah! Data tidak dapat di-decode.")
        unlocked_vault_keys[uid] = vkey
        prof = get_profile_data(user=user, vault_key=vkey)
        db.activity.log_activity(source="security", event_type="VAULT_DECODED", message="Brankas data pribadi berhasil dibuka & di-decode oleh pemilik akun.", user_id=uid)
        return {
            "status": "success",
            "message": "Kode Keamanan valid! Data pribadi berhasil di-decode.",
            "profile": prof,
            "vault_security": prof.get("vault_security")
        }
    else:
        # Jika belum pernah dienkripsi, migrasi data profil ke format ENCv1$ dengan PIN ini sekarang!
        prof = get_profile_data(user=user, _allow_unencrypted_init=True)
        unlocked_vault_keys[uid] = vkey
        save_profile_data(prof, user=user, vault_key=vkey)
        prof_after = get_profile_data(user=user, vault_key=vkey)
        db.activity.log_activity(source="security", event_type="VAULT_ENABLED", message="Enkripsi Brankas Data Pribadi (PBKDF2-SHA256) berhasil diaktifkan.", user_id=uid)
        return {
            "status": "success",
            "message": "Brankas Keamanan Data berhasil diaktifkan & di-decode untuk sesi ini!",
            "profile": prof_after,
            "vault_security": prof_after.get("vault_security")
        }

@router.post("/api/profile/vault/lock")
def api_lock_profile_vault(request: Request):
    """Mengunci kembali data pribadi di sesi aktif (menghapus kunci dekripsi dari memori)."""
    user = require_user(get_current_user(request))
    uid = user["id"]
    unlocked_vault_keys.pop(uid, None)
    prof = get_profile_data(user=user, vault_key="")
    return {
        "status": "success",
        "message": "Brankas data berhasil dikunci kembali! Data sensitif kini terenkripsi & tersensor.",
        "profile": prof,
        "vault_security": prof.get("vault_security")
    }

@router.get("/api/profiles")
def api_get_profiles_compat(request: Request):
    user = require_user(get_current_user(request))
    profile = get_profile_data(user=user)
    p_info = profile.get("personal_info", {})
    uid = user["id"]
    full_name = p_info.get("full_name") or f"{p_info.get('first_name', '')} {p_info.get('last_name', '')}".strip() or user.get("full_name", "Kandidat")
    headline = p_info.get("headline") or "Profesional"
    return {
        "active": uid,
        "profiles": [
            {
                "id": uid,
                "key": uid,
                "name": full_name,
                "role": headline,
                "is_active": True
            }
        ]
    }

@router.post("/api/profiles/switch")
def api_switch_profile_compat(payload: SwitchProfileRequest, request: Request):
    user = require_user(get_current_user(request))
    profile = get_profile_data(user=user)
    p_info = profile.get("personal_info", {})
    uid = user["id"]
    full_name = p_info.get("full_name") or user.get("full_name", "Kandidat")
    headline = p_info.get("headline") or "Profesional"
    return {
        "status": "success",
        "message": f"Profil kandidat aktif: {full_name} ({headline})",
        "profile": {"name": full_name, "key": uid}
    }

@router.get("/api/ai/settings")
def api_get_ai_settings(request: Request):
    require_user(get_current_user(request))
    cfg = get_config_data()
    gemini_key = cfg.get("ai_settings", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    has_key = bool(gemini_key and len(gemini_key.strip()) > 8)
    return {
        "has_gemini_key": has_key,
        "model": os.environ.get("GEMINI_MODEL", "gemini-2.5-flash") if has_key else "local-qa-engine",
        "provider": "Google Gemini 2.5 Flash" if has_key else "Karivio Knowledge Engine"
    }
