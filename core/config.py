#!/usr/bin/env python3
"""
core/config.py
Konfigurasi terpusat aplikasi Karivio (pola internal/config standar produksi).
Seluruh environment variable dibaca dari satu tempat agar mudah diaudit & di-deploy.
"""

import os
from dataclasses import dataclass, field
from typing import List


def _as_bool(val: str, default: bool = False) -> bool:
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


def _parse_origins() -> List[str]:
    base = [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
    ]
    pub = os.environ.get("PUBLIC_BASE_URL", "").strip().rstrip("/")
    if pub and pub not in base:
        base.append(pub)
    extra = os.environ.get("ALLOWED_ORIGINS", "")
    for item in extra.split(","):
        cleaned = item.strip().rstrip("/")
        if cleaned and cleaned not in base:
            base.append(cleaned)
    return base


@dataclass(frozen=True)
class Settings:
    app_name: str = "Karivio AI Career SaaS"
    app_version: str = "2.4.0"
    host: str = os.environ.get("HOST", "0.0.0.0")
    port: int = int(os.environ.get("PORT", "8000"))
    dev_mode: bool = _as_bool(os.environ.get("DEV_MODE"), default=False)
    public_base_url: str = os.environ.get("PUBLIC_BASE_URL", "https://karivio.id").strip().rstrip("/")
    allowed_origins: List[str] = field(default_factory=_parse_origins)
    admin_api_key: str = os.environ.get("ADMIN_API_KEY", "").strip()
    admin_console_path: str = "/" + (os.environ.get("ADMIN_CONSOLE_PATH", "ops-kv-9x4m").strip().lstrip("/") or "ops-kv-9x4m")
    gemini_api_key: str = os.environ.get("GEMINI_API_KEY", "").strip()
    gemini_model: str = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash").strip()
    enable_demo_login: bool = _as_bool(os.environ.get("ENABLE_DEMO_LOGIN"), default=False)
    max_excel_upload_bytes: int = int(os.environ.get("MAX_EXCEL_UPLOAD_MB", "5")) * 1024 * 1024
    log_level: str = os.environ.get("LOG_LEVEL", "INFO").strip().upper()
    redis_url: str = os.environ.get("REDIS_URL", "").strip()
    claim_hash_salt: str = os.environ.get("CLAIM_HASH_SALT", "karivio-claim-v1")
    login_rate_limit: int = int(os.environ.get("LOGIN_RATE_LIMIT", "5"))
    login_window_seconds: int = int(os.environ.get("LOGIN_WINDOW_SECONDS", "300"))


settings = Settings()
