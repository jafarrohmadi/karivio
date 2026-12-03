"""Extension download points at the right server, the dashboard can sign the extension in, paid sign-ups see /welcome."""
import io
import json
import zipfile

import pytest
from starlette.requests import Request

from application.usecases.auth.extension_link import LinkExtension
from core.extension_package import build_zip
from core.welcome_page import render_welcome_page
from domain.exceptions import PermissionDeniedError

LOCAL = ("http://127.0.0.1:8000", "http://localhost:8000")


def _files(data: bytes) -> dict:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        return {n: zf.read(n) for n in zf.namelist()}


def _texts(files: dict) -> dict:
    return {n: b.decode("utf-8") for n, b in files.items() if n.endswith((".js", ".html", ".json", ".css"))}


def test_public_package_talks_only_to_the_public_server():
    files = _files(build_zip("https://karivio.id", "chrome"))
    texts = _texts(files)
    for name, text in texts.items():
        for local in LOCAL:
            assert local not in text, (name, local)
    manifest = json.loads(texts["manifest.json"])
    assert "https://karivio.id/*" in manifest["host_permissions"]
    assert not [h for h in manifest["host_permissions"] if "localhost" in h or "127.0.0.1" in h]
    app_scripts = [cs for cs in manifest["content_scripts"] if "https://karivio.id/*" in cs["matches"]]
    assert app_scripts, "the content script must run on the Karivio site to link the extension"
    assert 'KARIVIO_APP_ORIGINS = ["https://karivio.id"' in texts["background.js"]
    assert 'KARIVIO_APP_ORIGINS = ["https://karivio.id"' in texts["content.js"]
    assert "icon128.png" in files


def test_local_package_on_another_port_points_at_that_port_without_duplicates():
    texts = _texts(_files(build_zip("http://127.0.0.1:18600", "chrome")))
    manifest = json.loads(texts["manifest.json"])
    assert "http://127.0.0.1:18600/*" in manifest["host_permissions"]
    assert len(manifest["host_permissions"]) == len(set(manifest["host_permissions"]))
    assert any("http://127.0.0.1:18600/*" in cs["matches"] for cs in manifest["content_scripts"])
    assert "http://127.0.0.1:8000" not in texts["background.js"]


def test_default_local_package_is_the_source_manifest():
    manifest = json.loads(_texts(_files(build_zip(None, "chrome")))["manifest.json"])
    assert "http://127.0.0.1:8000/*" in manifest["host_permissions"] and "side_panel" in manifest


def test_firefox_package_has_a_sidebar_and_gecko_id():
    manifest = json.loads(_texts(_files(build_zip("https://karivio.id", "firefox")))["manifest.json"])
    assert "side_panel" not in manifest and manifest["sidebar_action"]["default_panel"] == "sidepanel.html"
    assert manifest["background"] == {"scripts": ["background.js"]}
    assert manifest["browser_specific_settings"]["gecko"]["id"].endswith("karivio.id")
    assert "sidePanel" not in manifest["permissions"]


def _request(host: str, port=None, scheme="http") -> Request:
    headers = [(b"host", (f"{host}:{port}" if port else host).encode())]
    return Request({"type": "http", "method": "GET", "scheme": scheme, "path": "/download/extension", "raw_path": b"/download/extension",
                    "query_string": b"", "headers": headers, "server": (host, port or 80), "client": ("1.2.3.4", 1)})


def test_download_origin_uses_the_local_server_or_the_configured_public_url(monkeypatch):
    import dataclasses
    from handlers import pages
    monkeypatch.setattr(pages, "settings", dataclasses.replace(pages.settings, public_base_url="https://karivio.id"))
    assert pages.extension_origin_for(_request("127.0.0.1", 8000)) == "http://127.0.0.1:8000"
    assert pages.extension_origin_for(_request("localhost", 18600)) == "http://localhost:18600"
    assert pages.extension_origin_for(_request("karivio.id")) == "https://karivio.id"
    # a forged Host header never decides where the package sends data
    assert pages.extension_origin_for(_request("evil.example")) == "https://karivio.id"


class _Issuer:
    def __init__(self):
        self.issued = []

    def issue(self, user_id):
        self.issued.append(user_id)
        return "tok_" + user_id


def test_only_a_dashboard_cookie_session_can_mint_an_extension_token():
    issuer, logged = _Issuer(), []
    usecase = LinkExtension(issuer, lambda uid, msg: logged.append(uid))
    with pytest.raises(PermissionDeniedError):
        usecase.execute({"id": "usr_a"}, via_cookie=False)
    assert usecase.execute({"id": "usr_a"}, via_cookie=True) == "tok_usr_a"
    assert issuer.issued == ["usr_a"] and logged == ["usr_a"]


def test_dashboard_links_the_extension_only_when_it_is_signed_in_elsewhere_or_not_at_all():
    from core.dashboard_page import get_dashboard_html
    html = get_dashboard_html(user={"full_name": "Budi", "email": "Budi@X.test", "tier": "STANDAR"})
    assert 'const KARIVIO_USER_EMAIL = "budi@x.test";' in html
    assert "'X-Karivio-Ext-Link': '1'" in html
    assert "window.postMessage({ type: 'KARIVIO_EXT_TOKEN', token: data.token }, window.location.origin)" in html


NEW_USER = {"id": "usr_x", "full_name": "Nadia Putri", "tier": "UNPAID", "subscription_expires_at": None}


def test_paid_sign_up_sets_up_the_profile_then_goes_to_its_checkout():
    html = render_welcome_page(NEW_USER, "en", False, False, plan="platinum")
    assert "Continue to Platinum checkout" in html
    assert 'const FINISH_URL = "/en/pricing?plan=platinum" || APP_URL;' in html
    assert "const OFFER_TRIAL = false" in html
    assert 'href="/welcome?plan=platinum"' in html


def test_unknown_plan_is_ignored():
    html = render_welcome_page(NEW_USER, "id", False, False, plan="vip<script>")
    assert "<script>" not in html.split("<body", 1)[1].split("<script>", 1)[0]
    assert 'const FINISH_URL = "" || APP_URL;' in html and "const OFFER_TRIAL = true" in html
