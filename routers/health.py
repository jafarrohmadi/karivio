#!/usr/bin/env python3
"""
routers/health.py
Endpoint observability standar produksi:
- GET /healthz : liveness probe (proses FastAPI hidup)
- GET /readyz  : readiness probe (memverifikasi koneksi PostgreSQL siap melayani trafik)
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException
from core.config import settings
from core.database import db

router = APIRouter(tags=["Observability"])


@router.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.now().isoformat(),
    }


@router.get("/readyz")
def readyz():
    try:
        with db.get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 1 AS ok")
            row = cur.fetchone()
            if not row:
                raise RuntimeError("Empty DB response")
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail={"status": "unhealthy", "database": "down", "error": str(exc)},
        )
    return {
        "status": "ready",
        "database": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.now().isoformat(),
    }
