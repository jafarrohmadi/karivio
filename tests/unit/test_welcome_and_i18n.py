"""Welcome page (PIN -> CV upload after sign-up), the dashboard's English strings, and the extension icons."""
import json
import os
import re
import struct

from core.welcome_page import render_welcome_page
from tests.unit.test_templates import _asgi_get

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
I18N = os.path.join(ROOT, "templates", "pages", "dashboard_i18n_en.json")
NEW_USER = {"id": "usr_x", "full_name": "Nadia Putri Rahma", "tier": "UNPAID", "subscription_expires_at": None}


def test_welcome_page_speaks_the_requested_language():
    en = render_welcome_page(NEW_USER, "en", vault_enabled=False, vault_open=False)
    idn = render_welcome_page(NEW_USER, "id", vault_enabled=False, vault_open=False)
    assert "Welcome, Nadia" in en and "Create a secure PIN" in en and 'lang="en"' in en
    assert "Selamat datang, Nadia" in idn and "Buat PIN pengaman" in idn and 'lang="id"' in idn
    assert '"/app?lang=en"' in en and '"/app"' in idn


def test_welcome_page_escapes_the_name():
    html = render_welcome_page({**NEW_USER, "full_name": "<script>x</script> B"}, "en", False, False)
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;" in html


def test_new_vault_asks_for_the_pin_twice_and_an_existing_one_once():
    assert 'id="pin2"' in render_welcome_page(NEW_USER, "id", vault_enabled=False, vault_open=False)
    assert 'id="pin2"' not in render_welcome_page(NEW_USER, "id", vault_enabled=True, vault_open=False)


def test_open_vault_starts_at_the_upload_step():
    html = render_welcome_page(NEW_USER, "id", vault_enabled=True, vault_open=True)
    assert "setStep(2)" in html


def test_trial_is_offered_only_to_accounts_that_never_had_a_plan():
    assert "const OFFER_TRIAL = true" in render_welcome_page(NEW_USER, "en", False, False)
    trial = {**NEW_USER, "tier": "TRIAL", "subscription_expires_at": "2099-01-01T00:00:00"}
    assert "const OFFER_TRIAL = false" in render_welcome_page(trial, "en", False, False)
    lapsed = {**NEW_USER, "subscription_expires_at": "2020-01-01T00:00:00"}
    assert "const OFFER_TRIAL = false" in render_welcome_page(lapsed, "en", False, False)


def test_welcome_requires_a_login():
    from server import app
    status, headers = _asgi_get(app, "/welcome")
    assert status == 303 and headers["location"] == "/login?next=/welcome"
    status, headers = _asgi_get(app, "/en/welcome")
    assert status == 303 and headers["location"] == "/en/login?next=/en/welcome"


def test_sign_up_continues_to_the_welcome_page():
    html = open(os.path.join(ROOT, "templates", "auth", "register.html"), encoding="utf-8").read()
    assert "REG_IS_EN ? '/en/welcome' : '/welcome'" in html


def _load_i18n():
    dupes = []

    def hook(pairs):
        keys = [k for k, _ in pairs]
        dupes.extend(k for k in set(keys) if keys.count(k) > 1)
        return dict(pairs)

    return json.load(open(I18N, encoding="utf-8"), object_pairs_hook=hook), dupes


def test_english_strings_file_is_valid_and_has_no_duplicate_keys():
    data, dupes = _load_i18n()
    assert not dupes
    assert set(data) == {"exact", "placeholders", "titles", "patterns"}
    for section in ("exact", "placeholders", "titles"):
        for key, value in data[section].items():
            assert key.strip() and value.strip(), (section, key)
    for pattern, out in data["patterns"]:
        compiled = re.compile(pattern)  # the patterns stay inside the subset JS and Python share
        assert pattern.startswith("^") and pattern.endswith("$")
        groups = {int(n) for n in re.findall(r"\$(\d)", out)}
        assert groups <= set(range(1, compiled.groups + 1)), pattern


def test_english_patterns_translate_dynamic_messages():
    data, _ = _load_i18n()

    def tr(text):
        for pattern, out in data["patterns"]:
            m = re.match(pattern, text)
            if m:
                return re.sub(r"\$(\d)", lambda g: m.group(int(g.group(1))), out)
        return None

    assert tr("Menampilkan 1–5 dari 8 lamaran") == "Showing 1–5 of 8 applications"
    assert tr("CV berhasil disesuaikan! Skor ATS naik dari 38% → 51%.") == "CV tailored! ATS score went from 38% → 51%."
    assert tr("Semua (12)") == "All (12)"


def test_dashboard_embeds_the_english_strings():
    from core.dashboard_page import get_dashboard_html
    html = get_dashboard_html(user={"full_name": "Budi", "email": "b@x.test", "tier": "STANDAR"})
    assert "const DASH_I18N_EXTRA = {" in html
    assert '"Ditinjau HRD": "Reviewed by HR"' in html
    assert "translateByPattern(trimmed)" in html


def _png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", head[16:24])


def test_extension_icons_exist_in_every_manifest_size():
    manifest = json.load(open(os.path.join(ROOT, "extension", "manifest.json"), encoding="utf-8"))
    for size, name in manifest["icons"].items():
        assert _png_size(os.path.join(ROOT, "extension", name)) == (int(size), int(size))
