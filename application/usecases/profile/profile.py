"""
application/usecases/profile/profile.py
Read and save the candidate profile, open/lock the personal-data vault, profile picker, AI settings.
"""
import logging
import os
from dataclasses import dataclass
from typing import Any, Callable, Dict, Mapping, Optional

from application.interfaces.common import ActivityLog
from application.interfaces.profile import CandidateRecords, ConfigStore, Keyring, ProfileStore, VaultCrypto
from domain.exceptions import WrongVaultPinError
from domain.profile import describe_profile, profile_view
from domain.vault import validate_pin

log = logging.getLogger(__name__)
DEMO_ACCOUNTS = ("demo", "usr_demo")


class GetProfile:
    def __init__(self, store: ProfileStore):
        self._store = store

    def execute(self, user: Mapping[str, Any], vault_key: Optional[str]) -> Dict[str, Any]:
        return profile_view(self._store.get(user=user, vault_key=vault_key))


class SaveProfile:
    def __init__(self, store: ProfileStore, keyring: Keyring, config: ConfigStore, activity: ActivityLog):
        self._store, self._keyring, self._config, self._activity = store, keyring, config, activity

    def execute(self, user: Mapping[str, Any], payload: Dict[str, Any], header_vault_key: Optional[str]) -> bool:
        """Returns True when a vault PIN was in effect."""
        uid = user["id"]
        vkey = (payload.get("vault_key") or header_vault_key or "").strip() or None
        data = payload.get("profile", payload)
        settings = payload.get("search_settings")
        if isinstance(settings, dict) and "blacklist_keywords" in settings:
            data["blacklist_keywords"] = settings["blacklist_keywords"]
        # save() rejects a PIN that does not open the existing vault, so only remember it afterwards.
        self._store.save(data, user=user, vault_key=vkey)
        if vkey:
            self._keyring.set(uid, vkey)
        if uid in DEMO_ACCOUNTS and ("search_settings" in payload or "answers_mapping" in payload):
            cfg = self._config.load()
            for key in ("search_settings", "answers_mapping"):
                if key in payload:
                    cfg[key] = payload[key]
            self._config.save(cfg)
        name = data.get("personal_info", {}).get("full_name", "kandidat")
        self._activity.record("user", "PROFILE_UPDATE", f"Profil & CV untuk {name} berhasil diperbarui.", user_id=uid)
        return bool(vkey)


@dataclass(frozen=True)
class VaultOpened:
    created: bool                    # True when this call enabled encryption for the first time
    profile: Dict[str, Any]


class UnlockVault:
    def __init__(self, store: ProfileStore, keyring: Keyring, records: CandidateRecords, crypto: VaultCrypto, activity: ActivityLog):
        self._store, self._keyring, self._records, self._crypto, self._activity = store, keyring, records, crypto, activity

    def execute(self, user: Mapping[str, Any], raw_pin: str) -> VaultOpened:
        uid = user["id"]
        pin = validate_pin(raw_pin)
        record = self._records.find(uid)
        if record and self._store.is_encrypted(record):
            extra = record.get("personal_info_extra") if isinstance(record.get("personal_info_extra"), dict) else {}
            blob = str(extra.get("_vault_blob", ""))
            probe = self._crypto.decrypt(blob, pin) if blob else self._crypto.decrypt(str(record.get("phone", "")), pin)
            if probe is None:
                raise WrongVaultPinError("Kode Keamanan / PIN salah! Data tidak dapat di-decode.")
            self._keyring.set(uid, pin)
            profile = self._store.get(user=user, vault_key=pin)
            self._activity.record("security", "VAULT_DECODED", "Brankas data pribadi berhasil dibuka & di-decode oleh pemilik akun.", user_id=uid)
            return VaultOpened(created=False, profile=profile)
        # first PIN: migrate the plaintext profile into the encrypted format
        legacy = self._store.get(user=user, _allow_unencrypted_init=True)
        self._keyring.set(uid, pin)
        self._store.save(legacy, user=user, vault_key=pin)
        profile = self._store.get(user=user, vault_key=pin)
        self._activity.record("security", "VAULT_ENABLED", "Enkripsi Brankas Data Pribadi (PBKDF2-SHA256) berhasil diaktifkan.", user_id=uid)
        return VaultOpened(created=True, profile=profile)


class LockVault:
    def __init__(self, store: ProfileStore, keyring: Keyring):
        self._store, self._keyring = store, keyring

    def execute(self, user: Mapping[str, Any]) -> Dict[str, Any]:
        self._keyring.pop(user["id"])
        return self._store.get(user=user, vault_key="")


class DescribeActiveProfile:
    """Backs the legacy multi-profile endpoints; every account has exactly one profile."""

    def __init__(self, store: ProfileStore):
        self._store = store

    def execute(self, user: Mapping[str, Any], combine_first_last: bool = True) -> Dict[str, str]:
        name, headline = describe_profile(self._store.get(user=user), user.get("full_name", "Kandidat"), combine_first_last)
        return {"id": user["id"], "name": name, "role": headline}


class GetAiSettings:
    def __init__(self, config: ConfigStore, env: Callable[[str, str], str] = lambda key, default="": os.environ.get(key, default)):
        self._config, self._env = config, env

    def execute(self) -> Dict[str, Any]:
        key = self._config.load().get("ai_settings", {}).get("gemini_api_key") or self._env("GEMINI_API_KEY", "")
        has_key = bool(key and len(key.strip()) > 8)
        return {
            "has_gemini_key": has_key,
            "model": self._env("GEMINI_MODEL", "gemini-flash-lite-latest") if has_key else "local-qa-engine",
            "provider": "Google Gemini 2.5 Flash" if has_key else "Karivio Knowledge Engine",
        }
