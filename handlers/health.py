#!/usr/bin/env python3
"""
handlers/health.py
Endpoint observability standar produksi:
- GET /healthz : liveness probe (proses FastAPI hidup)
- GET /readyz  : readiness probe (memverifikasi koneksi PostgreSQL siap melayani trafik)
"""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from core.config import settings
from application.usecases.health import CheckReadiness
from core.container import readiness_usecase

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
def readyz(usecase: CheckReadiness = Depends(readiness_usecase)):
    # Public endpoint: never echo the database error back to the caller.
    if not usecase.execute():
        raise HTTPException(
            status_code=503,
            detail={"status": "unhealthy", "database": "down", "error": "database unreachable"},
        )
    return {
        "status": "ready",
        "database": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.now().isoformat(),
    }
