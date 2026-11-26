#!/usr/bin/env python3
"""
server.py
Karivio — AI Career & Automated Job Application SaaS (FastAPI Entrypoint).
Registers middleware and modular domain routers under routers/.
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import settings
from core.middleware import security_headers_middleware
from routers.admin import router as admin_router
from routers.auth import router as auth_router
from routers.billing import router as billing_router
from routers.bot import router as bot_router
from routers.forms_ai import router as forms_ai_router
from routers.health import router as health_router
from routers.pages import router as pages_router
from routers.profile import router as profile_router
from routers.tracker import router as tracker_router

app = FastAPI(
    title="Karivio SaaS",
    description="AI Job Search & Automated Career Assistant",
    docs_url="/docs" if settings.dev_mode else None,
    redoc_url="/redoc" if settings.dev_mode else None,
    openapi_url="/openapi.json" if settings.dev_mode else None,
)

# OWASP A05 & Extension Interoperability: Support Chrome, Firefox Extensions & Local Origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_origin_regex=r"^(chrome-extension://[a-z]{32}|moz-extension://[a-f0-9-]{36})$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
)

app.middleware("http")(security_headers_middleware)

for _router in (
    health_router,
    auth_router,
    billing_router,
    admin_router,
    profile_router,
    bot_router,
    forms_ai_router,
    tracker_router,
    pages_router,
):
    app.include_router(_router)


def main():
    import uvicorn

    port = int(os.environ.get("PORT", settings.port))
    print("=" * 60)
    print("      KARIVIO AI SAAS BACKEND & DASHBOARD")
    print(f"  URL Web App : http://localhost:{port}")
    print("=" * 60)
    uvicorn.run(app, host=settings.host, port=port, log_level="info")


if __name__ == "__main__":
    main()
