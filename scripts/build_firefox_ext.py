#!/usr/bin/env python3
"""
scripts/build_firefox_ext.py
Builds the local Firefox package (Desktop & Android) from the single extension/ source.
The manifest rules live in core/extension_package.py.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from core.extension_package import build_zip, firefox_manifest  # noqa: E402,F401  (firefox_manifest kept for importers)

OUT_ZIP = os.path.join(BASE_DIR, "karivio-extension-firefox.zip")


def main():
    with open(OUT_ZIP, "wb") as fh:
        fh.write(build_zip(None, "firefox"))
    print(f"Firefox extension built: {OUT_ZIP} ({os.path.getsize(OUT_ZIP)} bytes)")


if __name__ == "__main__":
    main()
