#!/usr/bin/env python3
"""
core/deps.py
Shared runtime dependencies, security helpers, vault helpers, and bot state
for Karivio FastAPI routers.
"""

import importlib
import json
import os
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import HTTPException, Request

from core.auth import (
    VAULT_PREFIX,
    decrypt_vault_payload,
    encrypt_vault_payload,
    mask_sensitive_value,
)
from core.config import settings
from core.database import BASE_DIR, db

CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
PROFILE_PATH = os.path.join(BASE_DIR, "profile_data.json")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "generated_forms")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

MAX_EXCEL_UPLOAD_BYTES = settings.max_excel_upload_bytes


def _maybe_reload(mod):
    if settings.dev_mode:
        importlib.reload(mod)


# OWASP A07: Login Rate Limiter (Anti-Brute Force)
login_attempts: Dict[str, List[float]] = {}
LOGIN_RATE_LIMIT = settings.login_rate_limit
LOGIN_WINDOW_SECONDS = settings.login_window_seconds

def check_login_rate_limit(client_ip: str):
    now = time.time()
    attempts = [t for t in login_attempts.get(client_ip, []) if now - t < LOGIN_WINDOW_SECONDS]
    login_attempts[client_ip] = attempts
    if len(attempts) >= LOGIN_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Terlalu banyak percobaan login gagal. Mohon tunggu 5 menit sebelum mencoba kembali."
        )

def record_failed_login(client_ip: str):
    now = time.time()
    if client_ip not in login_attempts:
        login_attempts[client_ip] = []
    login_attempts[client_ip].append(now)

def reset_login_attempts(client_ip: str):
    login_attempts.pop(client_ip, None)


def _is_secure_request(request: Request) -> bool:
    proto = (request.headers.get("x-forwarded-proto") or request.url.scheme or "").lower()
    return proto == "https"


# Global Bot Runner State
bot_state = {
    "is_running": False,
    "platform": "jobstreet",
    "keyword": "",
    "location": "",
    "cycle": 0,
    "applied_session": 0,
    "started_at": None,
    "logs": [],
    "process": None
}
bot_lock = threading.RLock()

def add_log(msg: str, source: str = "bot", event_type: str = "SYSTEM", user_id: Optional[str] = None):
    timestamp = datetime.now().strftime("%H:%M:%S")
    formatted = f"[{timestamp}] {msg}"
    with bot_lock:
        active_uid = user_id or bot_state.get("user_id") or "usr_demo"
        bot_state["logs"].append(formatted)
        if len(bot_state["logs"]) > 300:
            bot_state["logs"].pop(0)
    # Log to SQLite DB
    try:
        db.activity.log_activity(source=source, event_type=event_type, message=msg, user_id=active_uid)
    except Exception:
        pass

# ==============================================================================
# Helper Functions: Sync Config & JSON + User-Controlled Security Vault (UU PDP)
# ==============================================================================

# In-memory map of unlocked vault passkeys per user_id (never persisted to disk/DB!)
unlocked_vault_keys: Dict[str, str] = {}
SENSITIVE_PI_KEYS = (
    "ktp_number", "nik", "phone", "email", "whatsapp",
    "address", "ktp_address", "birth_date", "birth_place",
    "blood_type", "driving_license", "sim", "npwp",
    "bank_account", "emergency_contact",
)

def get_active_vault_key(user: Optional[dict] = None, request: Optional[Request] = None) -> Optional[str]:
    if request:
        hdr_key = request.headers.get("X-Vault-Key") or request.query_params.get("vault_key")
        if hdr_key:
            return hdr_key.strip()
    uid = user["id"] if user and user.get("id") else "demo"
    return unlocked_vault_keys.get(uid)

def is_profile_vault_encrypted(cand: Optional[dict]) -> bool:
    if not cand:
        return False
    extra = cand.get("personal_info_extra")
    if isinstance(extra, dict) and str(extra.get("_vault_blob", "")).startswith(VAULT_PREFIX):
        return True
    if str(cand.get("phone", "")).startswith(VAULT_PREFIX):
        return True
    return False

def get_profile_data(user: Optional[dict] = None, vault_key: Optional[str] = None, _allow_unencrypted_init: bool = False) -> dict:
    cand_id = user["id"] if user and user.get("id") else "demo"
    cand = db.profiles.get_candidate_profile(cand_id)
    if not cand and user and user.get("id"):
        # Inisialisasi profil kandidat baru (tanpa menyimpan PII plaintext sebelum PIN dibuat)
        p_name = user.get("full_name", "Kandidat").strip()
        parts = p_name.split()
        first_name = parts[0] if parts else "Kandidat"
        last_name = " ".join(parts[1:]) if len(parts) > 1 else ""
        new_prof = {
            "first_name": first_name,
            "last_name": last_name,
            "full_name": p_name,
            "headline": user.get("headline", ""),
            "email": "",
            "phone": "",
            "city": "Jakarta",
            "country": "Indonesia",
            "about": "",
            "education": [],
            "experiences": [],
            "skills": [],
            "target_keywords": [],
            "expected_salary": "8000000"
        }
        db.profiles.save_candidate_profile(user["id"], new_prof)
        cand = db.profiles.get_candidate_profile(user["id"])

    if cand:
        def_name = user.get("full_name") if user else "Kandidat"
        extra_pi = cand.get("personal_info_extra") if isinstance(cand.get("personal_info_extra"), dict) else {}
        vault_enabled = is_profile_vault_encrypted(cand)
        active_key = vault_key if vault_key is not None else unlocked_vault_keys.get(cand_id)
        vault_unlocked = False

        merged_pi = {k: v for k, v in extra_pi.items() if not k.startswith("_vault")}
        if vault_enabled:
            blob = str(extra_pi.get("_vault_blob", ""))
            decoded_json_str = decrypt_vault_payload(blob, active_key) if (blob and active_key) else None
            if decoded_json_str:
                try:
                    secret_dict = json.loads(decoded_json_str)
                    if isinstance(secret_dict, dict):
                        merged_pi.update(secret_dict.get("personal_info", {}))
                        vault_unlocked = True
                except Exception:
                    pass
        elif _allow_unencrypted_init:
            # Internal-only path used strictly when migrating legacy unencrypted row during first PIN setup
            vault_unlocked = True

        raw_phone = cand.get("phone", user.get("whatsapp", "") if (user and _allow_unencrypted_init) else "") or merged_pi.get("phone", "")
        if str(raw_phone).startswith(VAULT_PREFIX):
            dec_p = decrypt_vault_payload(str(raw_phone), active_key) if active_key else None
            if dec_p is not None:
                raw_phone = dec_p
                vault_unlocked = True
            else:
                raw_phone = mask_sensitive_value("", "phone")

        raw_email = cand.get("email", user.get("email", "") if (user and _allow_unencrypted_init) else "") or merged_pi.get("email", "")
        if str(raw_email).startswith(VAULT_PREFIX):
            dec_e = decrypt_vault_payload(str(raw_email), active_key) if active_key else None
            if dec_e is not None:
                raw_email = dec_e
                vault_unlocked = True
            else:
                raw_email = mask_sensitive_value("", "generic")

        is_locked = not vault_unlocked
        merged_pi.update({
            "first_name": cand.get("first_name", "") or merged_pi.get("first_name", ""),
            "last_name": cand.get("last_name", "") or merged_pi.get("last_name", ""),
            "full_name": cand.get("full_name", def_name) or merged_pi.get("full_name", def_name),
            "headline": cand.get("headline", "") or merged_pi.get("headline", ""),
            "email": raw_email if not is_locked else mask_sensitive_value("", "generic"),
            "phone": raw_phone if not is_locked else mask_sensitive_value("", "phone"),
            "city": cand.get("city", "Jakarta") or merged_pi.get("city", "Jakarta"),
            "country": cand.get("country", "Indonesia") or merged_pi.get("country", "Indonesia"),
            "about": cand.get("about", "") or merged_pi.get("about", ""),
        })

        # Mandatory Zero-Knowledge PII Guard (UU PDP):
        # SEBELUM user input PIN pengaman, seluruh field PII WAJIB tersensor (tidak pernah tampil)
        if is_locked:
            for sk in SENSITIVE_PI_KEYS:
                merged_pi[sk] = mask_sensitive_value(
                    "",
                    "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk in ("phone", "whatsapp") else "generic"),
                )

        return {
            "personal_info": merged_pi,
            "education": cand.get("education", []) if not is_locked else [],
            "experiences": cand.get("experiences", []) if not is_locked else [],
            "skills": cand.get("skills", []),
            "target_keywords": cand.get("target_keywords", []),
            "blacklist_keywords": extra_pi.get("blacklist_keywords", []),
            "expected_salary": cand.get("expected_salary", "8000000"),
            "vault_security": {
                "enabled": vault_enabled,
                "needs_setup": not vault_enabled,
                "locked": is_locked,
                "unlocked": bool(vault_unlocked),
            }
        }

    if os.path.exists(PROFILE_PATH):
        with open(PROFILE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_profile_data(data: dict, user: Optional[dict] = None, vault_key: Optional[str] = None):
    cand_id = user["id"] if user and user.get("id") else "demo"
    active_key = vault_key if vault_key is not None else unlocked_vault_keys.get(cand_id)
    existing_cand = db.profiles.get_candidate_profile(cand_id)
    existing_extra = (existing_cand.get("personal_info_extra") if (existing_cand and isinstance(existing_cand.get("personal_info_extra"), dict)) else {}) or {}
    was_vault_encrypted = is_profile_vault_encrypted(existing_cand)

    # Jika user memiliki active_key (Brankas Data diaktifkan), enkripsi field sensitif sebelum masuk ke DB!
    to_save = json.loads(json.dumps(data))
    p_info = to_save.get("personal_info", to_save) or {}
    if "blacklist_keywords" in to_save and isinstance(to_save.get("blacklist_keywords"), list):
        p_info["blacklist_keywords"] = to_save["blacklist_keywords"]
    elif "blacklist_keywords" not in p_info and "blacklist_keywords" in existing_extra:
        p_info["blacklist_keywords"] = existing_extra["blacklist_keywords"]

    if active_key:
        secret_pi = {}
        # Muat secret lama terlebih dahulu agar field yang sedang ter-mask tidak hilang
        old_blob = str(existing_extra.get("_vault_blob", ""))
        if old_blob.startswith(VAULT_PREFIX):
            old_dec = decrypt_vault_payload(old_blob, active_key)
            if old_dec:
                try:
                    secret_pi.update(json.loads(old_dec).get("personal_info", {}))
                except Exception:
                    pass
        for sk in SENSITIVE_PI_KEYS:
            val = p_info.get(sk, "")
            if val and not str(val).startswith("🔒") and "•" not in str(val):
                secret_pi[sk] = val
            elif sk in secret_pi:
                val = secret_pi[sk]
            if val:
                p_info[sk] = mask_sensitive_value(str(val), "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk == "phone" else "generic"))
        blob_plain = json.dumps({"personal_info": secret_pi}, ensure_ascii=False)
        p_info["_vault_blob"] = encrypt_vault_payload(blob_plain, active_key)
        p_info["_vault_enabled"] = True
        if secret_pi.get("phone"):
            p_info["phone"] = encrypt_vault_payload(str(secret_pi["phone"]), active_key)
        if secret_pi.get("email"):
            p_info["email"] = encrypt_vault_payload(str(secret_pi["email"]), active_key)
        to_save["personal_info"] = p_info
    elif was_vault_encrypted:
        # Brankas sedang terkunci (locked): JANGAN timpa _vault_blob dengan teks '🔒 [Terkunci]'!
        p_info["_vault_blob"] = existing_extra.get("_vault_blob")
        p_info["_vault_enabled"] = True
        for sk in SENSITIVE_PI_KEYS:
            val = str(p_info.get(sk, "")).strip()
            if not val or val.startswith("🔒") or "•" in val:
                p_info[sk] = existing_extra.get(sk, mask_sensitive_value("", "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk in ("phone", "whatsapp") else "generic")))
        if existing_cand and str(existing_cand.get("phone", "")).startswith(VAULT_PREFIX):
            p_info["phone"] = existing_cand["phone"]
        if existing_cand and str(existing_cand.get("email", "")).startswith(VAULT_PREFIX):
            p_info["email"] = existing_cand["email"]
        to_save["personal_info"] = p_info
    else:
        # Mandatory Zero-Knowledge PII Policy: tolak penyimpanan PII plaintext ke DB tanpa PIN pengaman!
        has_raw_pii = any(
            str(p_info.get(sk, "")).strip()
            and not str(p_info.get(sk, "")).strip().startswith("🔒")
            and "•" not in str(p_info.get(sk, ""))
            for sk in SENSITIVE_PI_KEYS
        )
        if has_raw_pii:
            raise HTTPException(
                status_code=423,
                detail="🔒 Wajib buat / masukkan PIN Pengaman Data (Brankas UU PDP) terlebih dahulu sebelum menyimpan data pribadi Anda ke database.",
            )

    # Simpan ke DB terlebih dahulu
    db.profiles.save_candidate_profile(cand_id, to_save)
    if cand_id in ("demo", "usr_demo"):
        other_id = "demo" if cand_id == "usr_demo" else "usr_demo"
        db.profiles.save_candidate_profile(other_id, to_save)

    # Sinkronisasi ke profile_data.json dan config.json HANYA untuk akun demo
    if cand_id in ("demo", "usr_demo"):
        with open(PROFILE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    cfg = json.load(f)
                p = data.get("personal_info", data)
                cfg["profile"]["first_name"] = p.get("first_name", "Alex")
                cfg["profile"]["last_name"] = p.get("last_name", "Morgan")
                cfg["profile"]["full_name"] = f"{p.get('first_name', '')} {p.get('last_name', '')}".strip() or "Alex Morgan"
                cfg["profile"]["phone"] = p.get("phone", "")
                cfg["profile"]["email"] = p.get("email", "")
                cfg["profile"]["city"] = p.get("city", "Jakarta")
                with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                    json.dump(cfg, f, indent=2, ensure_ascii=False)
            except Exception:
                pass

def get_config_data() -> dict:
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_config_data(cfg: dict):
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def get_current_user(request: Request) -> Optional[dict]:
    token = request.cookies.get("karivio_session")
    if not token:
        auth_hdr = request.headers.get("Authorization", "")
        if auth_hdr.startswith("Bearer "):
            token = auth_hdr[7:].strip()
    if token:
        user = db.sessions.get_session_user(token)
        if user:
            return user
    return None
