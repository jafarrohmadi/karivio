#!/usr/bin/env python3
"""
core/deps.py
Shared runtime dependencies, security helpers, vault helpers, and bot state
for Karivio FastAPI handlers.
"""

import importlib
import json
import os
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional

from fastapi import HTTPException, Request

from core.config import settings
from core.database import BASE_DIR, db
from domain.exceptions import VaultLockedError
from infrastructure.profile_vault import VaultedProfileStore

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
def get_active_vault_key(user: Optional[dict] = None, request: Optional[Request] = None) -> Optional[str]:
    if request:
        hdr_key = request.headers.get("X-Vault-Key") or request.query_params.get("vault_key")
        if hdr_key:
            return hdr_key.strip()
    uid = user["id"] if user and user.get("id") else "demo"
    return unlocked_vault_keys.get(uid)

_profile_store = VaultedProfileStore(db.profiles, unlocked_vault_keys, PROFILE_PATH, CONFIG_PATH)


def is_profile_vault_encrypted(cand: Optional[dict]) -> bool:
    return _profile_store.is_encrypted(cand)


def get_profile_data(user: Optional[dict] = None, vault_key: Optional[str] = None, _allow_unencrypted_init: bool = False) -> dict:
    return _profile_store.get(user=user, vault_key=vault_key, _allow_unencrypted_init=_allow_unencrypted_init)


def save_profile_data(data: dict, user: Optional[dict] = None, vault_key: Optional[str] = None):
    """Controllers that have not moved to use cases yet still expect an HTTP 423 here."""
    try:
        _profile_store.save(data, user=user, vault_key=vault_key)
    except VaultLockedError as exc:
        raise HTTPException(status_code=423, detail=exc.message)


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
