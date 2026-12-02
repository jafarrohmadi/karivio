#!/usr/bin/env python3
"""
core/middleware.py
Middleware keamanan HTTP, X-Request-ID tracing, dan sliding-window rate limiter
(pola internal/middleware standar produksi).
"""

import uuid

from fastapi import HTTPException, Request

from core.ratelimit import rate_store


def check_rate_limit(bucket: str, key: str, limit: int, window_sec: int, message: str) -> None:
    """Sliding window: at most `limit` hits per `window_sec` for (bucket, key); shared across workers with Redis."""
    if not rate_store.try_hit(f"{bucket}:{key}", limit, window_sec):
        raise HTTPException(status_code=429, detail=message)


async def security_headers_middleware(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
