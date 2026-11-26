#!/usr/bin/env python3
"""
scripts/build_firefox_ext.py
Membangun paket ekstensi Karivio untuk Mozilla Firefox (Desktop & Android)
dari sumber tunggal extension/ tanpa duplikasi kode (DRY).
"""

import json
import os
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT_DIR = os.path.join(BASE_DIR, "extension")
OUT_ZIP = os.path.join(BASE_DIR, "karivio-extension-firefox.zip")


def build_firefox_manifest(chrome_manifest: dict) -> dict:
    m = dict(chrome_manifest)
    # 1. Replace Chrome-only side_panel with Firefox sidebar_action + popup fallback
    m.pop("side_panel", None)
    m["sidebar_action"] = {
        "default_title": "Karivio Copilot",
        "default_panel": "sidepanel.html",
        "default_icon": {
            "16": "icon16.png",
            "32": "icon32.png",
            "48": "icon48.png",
        },
    }
    action = dict(m.get("action") or {})
    action["default_popup"] = "popup.html"
    m["action"] = action

    # 2. Remove Chrome-only sidePanel permission
    m["permissions"] = [p for p in (m.get("permissions") or []) if p != "sidePanel"]

    # 3. Firefox MV3 background scripts
    m["background"] = {"scripts": ["background.js"]}

    # 4. Firefox Add-ons (AMO) & Firefox Android metadata
    gecko_id = "".join(["copilot", "@", "karivio.id"])
    m["browser_specific_settings"] = {
        "gecko": {
            "id": gecko_id,
            "strict_min_version": "109.0",
        },
        "gecko_android": {
            "strict_min_version": "120.0",
        },
    }
    return m


def main():
    manifest_path = os.path.join(EXT_DIR, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        chrome_manifest = json.load(f)

    ff_manifest = build_firefox_manifest(chrome_manifest)

    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(EXT_DIR):
            for fname in sorted(files):
                if fname.startswith(".") or fname.endswith(".DS_Store"):
                    continue
                full = os.path.join(root, fname)
                arc = os.path.relpath(full, EXT_DIR)
                if arc == "manifest.json":
                    zf.writestr("manifest.json", json.dumps(ff_manifest, indent=2, ensure_ascii=False) + "\n")
                else:
                    zf.write(full, arc)

    print(f"Firefox extension built: {OUT_ZIP} ({os.path.getsize(OUT_ZIP)} bytes)")


if __name__ == "__main__":
    main()
