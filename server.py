#!/usr/bin/env python3
"""
server.py
Karivio — AI Career & Automated Job Application SaaS (FastAPI Entrypoint).
Registers middleware and the feature handlers under handlers/.
"""

import mimetypes
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from core.config import settings
# python:slim images have no /etc/mime.types, so Python answered .webp with application/octet-stream.
mimetypes.add_type("image/webp", ".webp")
from contextlib import asynccontextmanager

from core.logging_config import configure_logging
from core.migrations import log_schema_status
from core.middleware import security_headers_middleware
from handlers.admin import router as admin_router
from handlers.apply_assist import router as apply_assist_router
from handlers.auth import router as auth_router
from handlers.billing import router as billing_router
from handlers.bot import router as bot_router
from handlers.cv import router as cv_router
from handlers.forms import router as forms_router
from handlers.health import router as health_router
from handlers.interview import router as interview_router
from handlers.jobs import router as jobs_router
from handlers.pages import router as pages_router
from handlers.profile import router as profile_router
from handlers.tracker import router as tracker_router

configure_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_app):
    log_schema_status()      # logs an error if `make migrate` has not been run for this code
    yield


app = FastAPI(
    lifespan=lifespan,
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
    forms_router,
    cv_router,
    interview_router,
    jobs_router,
    apply_assist_router,
    tracker_router,
    pages_router,
):
    app.include_router(_router)


class _PublicAssets(StaticFiles):
    """Public landing images only; other files under static/ (e.g. the Excel template) stay private."""

    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=86400"
        return response


app.mount(
    "/static/landing",
    _PublicAssets(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "landing")),
    name="landing-assets",
)


def main():
    import uvicorn

    port = int(os.environ.get("PORT", settings.port))
    print("=" * 60)
    print("      KARIVIO AI SAAS BACKEND & DASHBOARD")
    print(f"  URL Web App : http://localhost:{port}")
    print("=" * 60)
    uvicorn.run(app, host=settings.host, port=port, log_level="info")


from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.responses import HTMLResponse, JSONResponse


@app.exception_handler(StarletteHTTPException)
async def karivio_http_exception_handler(request, exc: StarletteHTTPException):
    path = str(request.url.path or "")
    accept = str(request.headers.get("accept") or "")
    if exc.status_code == 404 and "text/html" in accept and not path.startswith(("/api/", "/docs", "/openapi", "/admin")):
        html_404 = """<!DOCTYPE html><html lang="id"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>404 — Ghosted! | Karivio</title>
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#F9FAFC;font-family:-apple-system,BlinkMacSystemFont,'Plus Jakarta Sans',sans-serif;color:#111827;padding:24px;}
.box{max-width:440px;width:100%;background:#fff;border:1px solid #ECEEF5;border-radius:24px;padding:36px 28px;text-align:center;box-shadow:0 24px 64px -20px rgba(91,77,251,.15);}
.ghost{font-size:52px;line-height:1;margin-bottom:14px;}
h1{font-size:22px;font-weight:800;margin:0 0 8px;letter-spacing:-.02em;}
p{font-size:13.5px;color:#4B5563;line-height:1.6;margin:0 0 24px;}
.row{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;}
a{padding:11px 18px;border-radius:12px;font-size:13px;font-weight:700;text-decoration:none;transition:.15s;}
.p{background:#5B4DFB;color:#fff;} .p:hover{background:#4A3CE8;}
.g{background:#F3F4F6;color:#111827;} .g:hover{background:#E5E7EB;}</style></head>
<body><div class="box"><div class="ghost">👻</div><h1>Boo! Halaman ini kena ghosting (404)</h1>
<p>Tenang — cuma halaman ini yang menghilang, lamaran kerjamu di Karivio tetap aman terkendali.</p>
<div class="row"><a href="/app" class="p">Kembali ke Dashboard &rarr;</a><a href="/" class="g">Ke Beranda</a></div></div></body></html>"""
        return HTMLResponse(content=html_404, status_code=404)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})


if __name__ == "__main__":
    main()
