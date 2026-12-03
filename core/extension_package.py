"""
core/extension_package.py
Builds the browser-extension ZIP (Chrome or Firefox) for a given Karivio server origin.

The source in extension/ talks to http://127.0.0.1:8000 / http://localhost:8000. A package for any other
server gets those origins rewritten, its manifest permissions pointed at that server, and (for a public
server) the localhost permissions removed. /download/extension and scripts/build_prod_ext.py both use it.
"""
import io
import json
import os
import threading
import zipfile
from typing import Dict, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(ROOT, "extension")
LOCAL_ORIGINS = ("http://127.0.0.1:8000", "http://localhost:8000")
_TEXT_EXT = (".js", ".html", ".json", ".css")
_cache: Dict[Tuple[str, str, float], bytes] = {}
_lock = threading.Lock()


def _is_local(origin: str) -> bool:
    host = origin.split("://", 1)[-1].split("/", 1)[0].split(":", 1)[0]
    return host in ("localhost", "127.0.0.1")


def _without_localhost(items):
    return [h for h in (items or []) if "localhost" not in h and "127.0.0.1" not in h]


def firefox_manifest(chrome_manifest: dict) -> dict:
    m = dict(chrome_manifest)
    m.pop("side_panel", None)
    icons = m.get("icons") or {}
    m["sidebar_action"] = {
        "default_title": "Karivio Copilot",
        "default_panel": "sidepanel.html",
        "default_icon": {k: v for k, v in icons.items() if k in ("16", "32", "48")},
    }
    action = dict(m.get("action") or {})
    action["default_popup"] = "popup.html"
    m["action"] = action
    m["permissions"] = [p for p in (m.get("permissions") or []) if p != "sidePanel"]
    m["background"] = {"scripts": ["background.js"]}
    # New add-ons on addons.mozilla.org must declare what personal data they transmit (Firefox built-in
    # data consent, required since 3 Nov 2025; supported from Firefox 140 / Android 142). Karivio sends
    # the user's profile and sign-in to its own server, the job pages they apply to, and job text for
    # the match score. 140 also has MV3 host permissions granted at install.
    m["browser_specific_settings"] = {
        "gecko": {
            "id": "".join(["copilot", "@", "karivio.id"]),
            "strict_min_version": "140.0",
            "data_collection_permissions": {
                "required": ["personallyIdentifyingInfo", "authenticationInfo", "browsingActivity", "websiteContent"],
            },
        },
        "gecko_android": {"strict_min_version": "142.0"},
    }
    return m


def _manifest_for(raw: str, origin: Optional[str], target: str) -> str:
    m = json.loads(raw)
    if origin:
        pattern = f"{origin}/*"
        strip = not _is_local(origin)
        hp = _without_localhost(m.get("host_permissions")) if strip else list(m.get("host_permissions") or [])
        if pattern not in hp:
            hp.insert(0, pattern)
        m["host_permissions"] = list(dict.fromkeys(hp))
        for cs in m.get("content_scripts", []):
            matches = cs.get("matches", [])
            serves_app = any("localhost" in x or "127.0.0.1" in x or x == pattern for x in matches)
            matches = _without_localhost(matches) if strip else list(matches)
            if serves_app and pattern not in matches:
                matches.append(pattern)
            cs["matches"] = list(dict.fromkeys(matches))
        if m.get("homepage_url", "").startswith(LOCAL_ORIGINS):
            m["homepage_url"] = origin
    if target == "firefox":
        m = firefox_manifest(m)
    return json.dumps(m, indent=2, ensure_ascii=False) + "\n"


def _rewrite(text: str, origin: Optional[str]) -> str:
    if not origin or origin in LOCAL_ORIGINS:
        return text
    for local in LOCAL_ORIGINS:
        text = text.replace(local, origin)
    return text


def _source_stamp() -> float:
    newest = 0.0
    for base, _, files in os.walk(EXT_DIR):
        for name in files:
            newest = max(newest, os.path.getmtime(os.path.join(base, name)))
    return newest


def build_zip(origin: Optional[str] = None, target: str = "chrome") -> bytes:
    """ZIP bytes of the extension for `origin` (None = the local source as-is). Cached per source version."""
    if target not in ("chrome", "firefox"):
        raise ValueError("target must be chrome or firefox")
    origin = origin.rstrip("/") if origin else None
    key = (origin or "", target, _source_stamp())
    with _lock:
        if key in _cache:
            return _cache[key]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for base, _, files in os.walk(EXT_DIR):
            for name in sorted(files):
                if name.startswith(".") or name.endswith((".map", ".DS_Store")):
                    continue
                full = os.path.join(base, name)
                arc = os.path.relpath(full, EXT_DIR)
                if arc == "manifest.json":
                    raw = _rewrite(open(full, encoding="utf-8").read(), origin)
                    zf.writestr(arc, _manifest_for(raw, origin, target))
                elif name.endswith(_TEXT_EXT):
                    zf.writestr(arc, _rewrite(open(full, encoding="utf-8").read(), origin))
                else:
                    zf.write(full, arc)
    data = buf.getvalue()
    with _lock:
        for old in [k for k in _cache if k[2] != key[2]]:
            del _cache[old]  # builds of an older source
        _cache[key] = data
    return data


def extension_version() -> str:
    try:
        with open(os.path.join(EXT_DIR, "manifest.json"), encoding="utf-8") as fh:
            return json.load(fh).get("version", "0")
    except Exception:
        return "0"
