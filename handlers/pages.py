#!/usr/bin/env python3
"""
handlers/pages.py
Server-rendered HTML pages (Landing ID/EN, Dashboard, Auth, Pricing, Legal, Blog),
SEO endpoints (/sitemap.xml, /robots.txt), and Chrome Extension ZIP download.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse

from core.config import settings
from application.usecases.auth.account import RevokeSessions
from core.container import revoke_sessions_usecase
from core.deps import _maybe_reload, get_current_user, unlocked_vault_keys

router = APIRouter(tags=["pages"])


@router.get("/login", response_class=HTMLResponse)
def serve_login(request: Request):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_login_page
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/app", status_code=303)
    return HTMLResponse(content=render_login_page(lang="id"))


@router.get("/en/login", response_class=HTMLResponse)
def serve_login_en(request: Request):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_login_page
    user = get_current_user(request)
    if user:
        return RedirectResponse(url="/app?lang=en", status_code=303)
    return HTMLResponse(content=render_login_page(lang="en"))

@router.get("/register", response_class=HTMLResponse)
def serve_register(request: Request):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_register_page
    return HTMLResponse(content=render_register_page(lang="id"))


@router.get("/en/register", response_class=HTMLResponse)
def serve_register_en(request: Request):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_register_page
    return HTMLResponse(content=render_register_page(lang="en"))


@router.get("/forgot-password", response_class=HTMLResponse)
def serve_forgot_password():
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_forgot_password_page
    return HTMLResponse(content=render_forgot_password_page())


@router.get("/reset-password", response_class=HTMLResponse)
def serve_reset_password(token: str = ""):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_reset_password_page
    return HTMLResponse(content=render_reset_password_page(token=token))


@router.get("/logout")
def serve_logout(request: Request, usecase: RevokeSessions = Depends(revoke_sessions_usecase)):
    user = get_current_user(request)
    if user and user.get("id"):
        unlocked_vault_keys.pop(user["id"], None)
    usecase.execute([request.cookies.get("karivio_session")])
    res = RedirectResponse(url="/login", status_code=303)
    res.delete_cookie(key="karivio_session")
    return res

@router.get("/pricing", response_class=HTMLResponse)
def serve_pricing(request: Request, lang: str = "id"):
    import core.auth_pages
    _maybe_reload(core.auth_pages)
    from core.auth_pages import render_pricing_page
    user = get_current_user(request)
    return HTMLResponse(content=render_pricing_page(user_info=user, lang=lang))

@router.get("/en/pricing", response_class=HTMLResponse)
def serve_pricing_en(request: Request):
    return serve_pricing(request, lang="en")

@router.get("/privacy", response_class=HTMLResponse)
@router.get("/kebijakan-privasi", response_class=HTMLResponse)
def serve_privacy_policy(lang: str = "id"):
    import core.legal_pages
    _maybe_reload(core.legal_pages)
    from core.legal_pages import render_privacy_policy_page
    return HTMLResponse(content=render_privacy_policy_page(lang=lang))

@router.get("/en/privacy", response_class=HTMLResponse)
def serve_privacy_policy_en():
    return serve_privacy_policy(lang="en")

@router.get("/terms", response_class=HTMLResponse)
@router.get("/ketentuan-layanan", response_class=HTMLResponse)
def serve_terms_of_service(lang: str = "id"):
    import core.legal_pages
    _maybe_reload(core.legal_pages)
    from core.legal_pages import render_terms_of_service_page
    return HTMLResponse(content=render_terms_of_service_page(lang=lang))

@router.get("/en/terms", response_class=HTMLResponse)
def serve_terms_of_service_en():
    return serve_terms_of_service(lang="en")

@router.get("/blog", response_class=HTMLResponse)
@router.get("/panduan", response_class=HTMLResponse)
def serve_blog_index():
    import core.blog_pages
    _maybe_reload(core.blog_pages)
    from core.blog_pages import render_blog_index_page
    return HTMLResponse(content=render_blog_index_page())

@router.get("/blog/{slug}", response_class=HTMLResponse)
def serve_blog_post(slug: str):
    import core.blog_pages
    _maybe_reload(core.blog_pages)
    from core.blog_pages import get_article_by_slug, render_blog_detail_page, ARTICLES
    article = get_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Artikel blog tidak ditemukan.")
    related = [a for a in ARTICLES if a["slug"] != slug][:3]
    return HTMLResponse(content=render_blog_detail_page(article, related))

@router.get("/sitemap.xml")
def serve_sitemap():
    from core.blog_pages import ARTICLES
    from fastapi.responses import Response
    base = settings.public_base_url
    xml_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
        f'  <url><loc>{base}/</loc><priority>1.0</priority><changefreq>weekly</changefreq></url>',
        f'  <url><loc>{base}/en</loc><priority>1.0</priority><changefreq>weekly</changefreq></url>',
        f'  <url><loc>{base}/pricing</loc><priority>0.9</priority><changefreq>monthly</changefreq></url>',
        f'  <url><loc>{base}/en/pricing</loc><priority>0.9</priority><changefreq>monthly</changefreq></url>',
        f'  <url><loc>{base}/blog</loc><priority>0.9</priority><changefreq>daily</changefreq></url>',
        f'  <url><loc>{base}/terms</loc><priority>0.5</priority><changefreq>yearly</changefreq></url>',
        f'  <url><loc>{base}/privacy</loc><priority>0.5</priority><changefreq>yearly</changefreq></url>'
    ]
    for a in ARTICLES:
        xml_lines.append(f'  <url><loc>{base}/blog/{a["slug"]}</loc><priority>0.8</priority><changefreq>weekly</changefreq></url>')
    xml_lines.append('</urlset>')
    return Response(content="\n".join(xml_lines), media_type="application/xml")

@router.get("/robots.txt")
def serve_robots_txt():
    from fastapi.responses import PlainTextResponse
    base = settings.public_base_url
    robots = f"""User-agent: *
Allow: /
Allow: /blog
Allow: /blog/*
Allow: /pricing
Allow: /terms
Allow: /privacy
Disallow: /app
Disallow: /api/

Sitemap: {base}/sitemap.xml
"""
    return PlainTextResponse(content=robots)

def extension_origin_for(request: Request) -> str:
    """The server the downloaded extension should talk to.

    A local request (localhost / 127.0.0.1) gets its own origin, so a dev server on any port works.
    Anything else gets PUBLIC_BASE_URL, never the request's Host header, so a forged Host cannot make
    the package call another server.
    """
    host = (request.url.hostname or "").lower()
    if host in ("localhost", "127.0.0.1"):
        port = request.url.port
        return f"{request.url.scheme}://{host}" + (f":{port}" if port else "")
    return settings.public_base_url


def _extension_zip_response(request: Request, target: str, label: str) -> Response:
    from core.extension_package import build_zip, extension_version
    try:
        data = build_zip(extension_origin_for(request), target)
    except Exception:
        raise HTTPException(status_code=404, detail="File ekstensi belum tersedia.")
    return Response(
        content=data,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="karivio-extension{label}-v{extension_version()}.zip"',
            "Cache-Control": "no-store",
        },
    )


@router.get("/download/karivio-extension.zip")
@router.get("/download/extension")
def serve_extension_download(request: Request):
    return _extension_zip_response(request, "chrome", "")


@router.get("/download/karivio-extension-firefox.zip")
@router.get("/download/extension-firefox")
def serve_firefox_extension_download(request: Request):
    return _extension_zip_response(request, "firefox", "-firefox")

@router.get("/", response_class=HTMLResponse)
def serve_home(request: Request, view: Optional[str] = None, lang: str = "id"):
    import core.landing_page
    import core.dashboard_page
    _maybe_reload(core.landing_page)
    _maybe_reload(core.dashboard_page)
    from core.landing_page import get_landing_page_html
    from core.dashboard_page import get_dashboard_html
    if view == "app":
        user = get_current_user(request)
        if not user:
            return RedirectResponse(url="/login?redirect=/app", status_code=303)
        return HTMLResponse(content=get_dashboard_html(user=user))
    return HTMLResponse(content=get_landing_page_html(lang=lang))

@router.get("/en", response_class=HTMLResponse)
def serve_home_en(request: Request, view: Optional[str] = None):
    return serve_home(request, view=view, lang="en")

def _serve_welcome(request: Request, lang: str):
    from core.deps import get_active_vault_key, is_profile_vault_encrypted
    from core.database import db
    from core.welcome_page import render_welcome_page
    user = get_current_user(request)
    if not user:
        target = "/en/welcome" if lang == "en" else "/welcome"
        return RedirectResponse(url=f"{'/en/login' if lang == 'en' else '/login'}?next={target}", status_code=303)
    vault_enabled = is_profile_vault_encrypted(db.profiles.get_candidate_profile(user["id"]))
    vault_open = vault_enabled and bool(get_active_vault_key(user, request))
    return HTMLResponse(
        content=render_welcome_page(user, lang, vault_enabled, vault_open, request.query_params.get("plan", "")),
        headers={"Cache-Control": "no-store"},
    )


@router.get("/welcome", response_class=HTMLResponse)
def serve_welcome(request: Request):
    """First-run setup after sign-up: vault PIN, then CV upload."""
    return _serve_welcome(request, "id")


@router.get("/en/welcome", response_class=HTMLResponse)
def serve_welcome_en(request: Request):
    return _serve_welcome(request, "en")


@router.get("/app", response_class=HTMLResponse)
@router.get("/dashboard", response_class=HTMLResponse)
def serve_app_view(request: Request):
    import core.dashboard_page
    _maybe_reload(core.dashboard_page)
    from core.dashboard_page import get_dashboard_html
    user = get_current_user(request)
    if not user:
        return RedirectResponse(url="/login?redirect=/app", status_code=303)
    return HTMLResponse(
        content=get_dashboard_html(user=user),
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0"
        }
    )
