"""
handlers/dependencies.py
Request-level checks shared by controllers.
"""
import hmac

from fastapi import HTTPException, Request

from core.authz import normalize_tier
from core.config import settings
from core.deps import get_current_user

ADMIN_REQUIRED = "Akses ditolak: Autentikasi Admin diperlukan."


def is_admin_request(request: Request) -> bool:
    """True with a valid X-Admin-Key header, or a logged-in user whose tier is ADMIN (OWASP A01)."""
    admin_key = request.headers.get("X-Admin-Key", "").strip()
    key_ok = bool(settings.admin_api_key and admin_key and hmac.compare_digest(admin_key, settings.admin_api_key))
    if key_ok:
        return True
    user = get_current_user(request)
    return bool(user and normalize_tier(user.get("tier")) == "ADMIN")


def require_admin(request: Request, message: str = ADMIN_REQUIRED) -> None:
    if not is_admin_request(request):
        raise HTTPException(status_code=403, detail=message)
