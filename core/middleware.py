#!/usr/bin/env python3
"""
core/middleware.py
Middleware keamanan HTTP, X-Request-ID tracing, dan sliding-window rate limiter
(pola internal/middleware standar produksi).
"""

import time
import uuid
from typing import Dict, List
from fastapi import HTTPException, Request

_rate_buckets: Dict[str, List[float]] = {}


def check_rate_limit(bucket: str, key: str, limit: int, window_sec: int, message: str) -> None:
    now = time.time()
    k = f"{bucket}:{key}"
    hits = [t for t in _rate_buckets.get(k, []) if now - t < window_sec]
    if len(hits) >= limit:
        _rate_buckets[k] = hits
        raise HTTPException(status_code=429, detail=message)
    hits.append(now)
    _rate_buckets[k] = hits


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
