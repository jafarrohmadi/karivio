#!/usr/bin/env python3
"""
scripts/build_prod_ext.py
1-click production store packager for Chrome Web Store & Firefox Add-ons (AMO).
Strips localhost / 127.0.0.1 permissions and rewrites default API URL to the target production domain.

Usage:
  ./venv/bin/python scripts/build_prod_ext.py --domain https://karivio.id
"""

import argparse
import json
import os
import shutil
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_SRC = os.path.join(ROOT, "extension")
DIST_DIR = os.path.join(ROOT, "dist")


def _clean_hosts(items):
    return [h for h in (items or []) if "localhost" not in h and "127.0.0.1" not in h]


def _rewrite_js_domain(path: str, domain: str):
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    txt = txt.replace("http://localhost:8000", domain).replace("http://127.0.0.1:8000", domain)
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)


def _zip_dir(src_dir: str, out_zip: str):
    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    if os.path.exists(out_zip):
        os.remove(out_zip)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(src_dir):
            for fn in sorted(files):
                if fn.startswith(".") or fn.endswith(".map"):
                    continue
                full = os.path.join(root, fn)
                rel = os.path.relpath(full, src_dir)
                zf.write(full, rel)


def build_prod(domain: str):
    domain = domain.rstrip("/")
    origin_pattern = f"{domain}/*"
    os.makedirs(DIST_DIR, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        chrome_dir = os.path.join(tmp, "chrome")
        shutil.copytree(EXT_SRC, chrome_dir)

        # Rewrite default API base URLs across JS & HTML
        for fn in os.listdir(chrome_dir):
            if fn.endswith((".js", ".html")):
                _rewrite_js_domain(os.path.join(chrome_dir, fn), domain)

        # Clean Chrome manifest.json (remove localhost, ensure production domain)
        mf_path = os.path.join(chrome_dir, "manifest.json")
        with open(mf_path, "r", encoding="utf-8") as f:
            mf = json.load(f)

        hp = _clean_hosts(mf.get("host_permissions", []))
        if origin_pattern not in hp:
            hp.insert(0, origin_pattern)
        mf["host_permissions"] = hp

        if "externally_connectable" in mf and "matches" in mf["externally_connectable"]:
            ec = _clean_hosts(mf["externally_connectable"]["matches"])
            if origin_pattern not in ec:
                ec.insert(0, origin_pattern)
            mf["externally_connectable"]["matches"] = ec

        for cs in mf.get("content_scripts", []):
            matches = _clean_hosts(cs.get("matches", []))
            if any("karivio" in m for m in cs.get("matches", [])) or any("localhost" in m for m in cs.get("matches", [])):
                if origin_pattern not in matches:
                    matches.append(origin_pattern)
            cs["matches"] = matches

        with open(mf_path, "w", encoding="utf-8") as f:
            json.dump(mf, f, indent=2)

        chrome_zip = os.path.join(DIST_DIR, "karivio-chrome-prod.zip")
        _zip_dir(chrome_dir, chrome_zip)

        # Firefox MV3 production copy
        ff_dir = os.path.join(tmp, "firefox")
        shutil.copytree(chrome_dir, ff_dir)
        ff_mf_path = os.path.join(ff_dir, "manifest.json")
        with open(ff_mf_path, "r", encoding="utf-8") as f:
            ff_mf = json.load(f)
        ff_mf.pop("side_panel", None)
        ff_mf["permissions"] = [p for p in ff_mf.get("permissions", []) if p != "sidePanel"]
        ff_mf["background"] = {"scripts": ["background.js"]}
        ff_mf["sidebar_action"] = {
            "default_title": "Karivio Autopilot",
            "default_panel": "sidepanel.html",
            "default_icon": ff_mf.get("icons", {"48": "icons/icon48.png"}),
        }
        ff_mf["browser_specific_settings"] = {
            "gecko": {
                "id": "karivio-autopilot" + chr(64) + "karivio.id",
                "strict_min_version": "121.0",
            }
        }
        with open(ff_mf_path, "w", encoding="utf-8") as f:
            json.dump(ff_mf, f, indent=2)

        ff_zip = os.path.join(DIST_DIR, "karivio-firefox-prod.zip")
        _zip_dir(ff_dir, ff_zip)

        print(f"PROD_CHROME_BUILT:  {chrome_zip} ({os.path.getsize(chrome_zip)} bytes) -> {domain}")
        print(f"PROD_FIREFOX_BUILT: {ff_zip} ({os.path.getsize(ff_zip)} bytes) -> {domain}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", default=os.environ.get("DOMAIN", "https://karivio.id"))
    args = parser.parse_args()
    build_prod(args.domain)
