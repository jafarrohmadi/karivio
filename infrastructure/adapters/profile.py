"""
infrastructure/adapters/profile.py
Adapters for the profile ports: keyring, config file, CV reading, ATS PDF rendering, generated files.
"""
import json
import os
from typing import Any, Dict, Optional


class DictKeyring:
    """Unlocked vault PINs live only in this process-local dict (never persisted)."""

    def __init__(self, keys: Dict[str, str]):
        self._keys = keys

    def get(self, user_id: str) -> Optional[str]:
        return self._keys.get(user_id)

    def set(self, user_id: str, pin: str) -> None:
        self._keys[user_id] = pin

    def pop(self, user_id: str) -> None:
        self._keys.pop(user_id, None)


class JsonConfigStore:
    def __init__(self, path: str):
        self._path = path

    def load(self) -> Dict[str, Any]:
        if os.path.exists(self._path):
            try:
                with open(self._path, "r", encoding="utf-8") as fh:
                    return json.load(fh)
            except Exception:
                pass
        return {}

    def save(self, config: Dict[str, Any]) -> None:
        with open(self._path, "w", encoding="utf-8") as fh:
            json.dump(config, fh, indent=2, ensure_ascii=False)


class SqlCandidateRecords:
    def __init__(self, profiles):
        self._profiles = profiles

    def find(self, user_id: str) -> Optional[Dict[str, Any]]:
        return self._profiles.get_candidate_profile(user_id)


class AuthVaultCrypto:
    def decrypt(self, payload: str, pin: str) -> Optional[str]:
        from core.auth import decrypt_vault_payload
        return decrypt_vault_payload(payload, pin)


class CvParserDocuments:
    def extract_text(self, raw: bytes, filename: str) -> str:
        from core.cv_parser import extract_text_from_cv_bytes
        return extract_text_from_cv_bytes(raw, filename)

    def parse(self, raw_text: str, api_key: str, user_id: str, tier: str) -> Dict[str, Any]:
        from core.cv_parser import parse_cv_to_profile
        return parse_cv_to_profile(raw_text, api_key=api_key, user_id=user_id, tier=tier)


class PlaywrightAtsCvPdf:
    """Tailors the profile into the ATS layout and prints it to PDF with headless Chromium."""

    def render(self, profile: Dict[str, Any], output_path: str) -> None:
        from playwright.sync_api import sync_playwright

        from core.cv_tailor import analyze_and_tailor_cv, render_ats_cv_html
        personal = profile.get("personal_info") or {}
        top_role = (profile.get("target_keywords") or [personal.get("headline") or ""])[0]
        analyzed = analyze_and_tailor_cv(profile=profile, job_title=str(top_role or ""), company="", job_description="")
        html = render_ats_cv_html(profile=profile, tailored=analyzed["tailored"], template="executive")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            page.set_content(html, wait_until="load")
            page.pdf(path=output_path, format="A4", print_background=True,
                     margin={"top": "12mm", "bottom": "12mm", "left": "14mm", "right": "14mm"})
            browser.close()


class OutputDirFiles:
    def __init__(self, output_dir: str, generated_forms):
        self._dir, self._forms = output_dir, generated_forms
        os.makedirs(self._dir, exist_ok=True)

    def path_for(self, filename: str) -> str:
        return os.path.join(self._dir, filename)

    def write(self, filename: str, content: bytes) -> str:
        path = self.path_for(filename)
        with open(path, "wb") as fh:
            fh.write(content)
        return path

    def record(self, user_id: str, original_filename: str, output_filename: str, path: str, matched_count: int) -> None:
        self._forms.record_generated_form(
            original_filename=original_filename, output_filename=output_filename, file_path=path,
            matched_count=matched_count, matched_details=[], user_id=user_id,
        )
