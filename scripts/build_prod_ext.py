#!/usr/bin/env python3
"""
scripts/build_prod_ext.py
Store packages (Chrome Web Store and Firefox Add-ons) pointed at a production domain.
The packaging rules live in core/extension_package.py, which /download/extension also uses.

Usage:
  ./venv/bin/python scripts/build_prod_ext.py --domain https://karivio.crediq.id
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from core.extension_package import build_zip  # noqa: E402

DIST_DIR = os.path.join(ROOT, "dist")


def build_prod(domain: str):
    domain = domain.rstrip("/")
    os.makedirs(DIST_DIR, exist_ok=True)
    for target, name in (("chrome", "karivio-chrome-prod.zip"), ("firefox", "karivio-firefox-prod.zip")):
        path = os.path.join(DIST_DIR, name)
        with open(path, "wb") as fh:
            fh.write(build_zip(domain, target))
        print(f"PROD_{target.upper()}_BUILT: {path} ({os.path.getsize(path)} bytes) -> {domain}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", default=os.environ.get("DOMAIN", "https://karivio.crediq.id"))
    build_prod(parser.parse_args().domain)
