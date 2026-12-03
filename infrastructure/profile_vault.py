"""
infrastructure/profile_vault.py
Reads and writes the candidate profile through the user-controlled vault (UU PDP): sensitive fields
are encrypted with the user's PIN, masked while the vault is locked, and plaintext PII is refused
until a PIN exists. The PIN itself lives only in the in-memory `keys` mapping, never on disk.
"""
import json
import os
from typing import Dict, Optional

from core.auth import VAULT_PREFIX, decrypt_vault_payload, encrypt_vault_payload, mask_sensitive_value
from domain.exceptions import VaultLockedError, WrongVaultPinError
from domain.vault import SENSITIVE_PI_KEYS


class VaultedProfileStore:
    def __init__(self, profiles, keys: Dict[str, str], profile_path: str, config_path: str):
        self._profiles = profiles          # repositories.profiles.ProfileRepository
        self._keys = keys                  # user_id -> unlocked PIN (process memory only)
        self._profile_path = profile_path  # legacy demo profile JSON
        self._config_path = config_path    # legacy demo config JSON

    def get(self, user: Optional[dict] = None, vault_key: Optional[str] = None, _allow_unencrypted_init: bool = False) -> dict:
        cand_id = user["id"] if user and user.get("id") else "demo"
        cand = self._profiles.get_candidate_profile(cand_id)
        if not cand and user and user.get("id"):
            # Inisialisasi profil kandidat baru (tanpa menyimpan PII plaintext sebelum PIN dibuat)
            p_name = user.get("full_name", "Kandidat").strip()
            parts = p_name.split()
            first_name = parts[0] if parts else "Kandidat"
            last_name = " ".join(parts[1:]) if len(parts) > 1 else ""
            new_prof = {
                "first_name": first_name,
                "last_name": last_name,
                "full_name": p_name,
                "headline": user.get("headline", ""),
                "email": "",
                "phone": "",
                "city": "Jakarta",
                "country": "Indonesia",
                "about": "",
                "education": [],
                "experiences": [],
                "skills": [],
                "target_keywords": [],
                "expected_salary": "8000000"
            }
            self._profiles.save_candidate_profile(user["id"], new_prof)
            cand = self._profiles.get_candidate_profile(user["id"])

        if cand:
            def_name = user.get("full_name") if user else "Kandidat"
            extra_pi = cand.get("personal_info_extra") if isinstance(cand.get("personal_info_extra"), dict) else {}
            vault_enabled = self.is_encrypted(cand)
            active_key = vault_key if vault_key is not None else self._keys.get(cand_id)
            vault_unlocked = False

            merged_pi = {k: v for k, v in extra_pi.items() if not k.startswith("_vault")}
            if vault_enabled:
                blob = str(extra_pi.get("_vault_blob", ""))
                decoded_json_str = decrypt_vault_payload(blob, active_key) if (blob and active_key) else None
                if decoded_json_str:
                    try:
                        secret_dict = json.loads(decoded_json_str)
                        if isinstance(secret_dict, dict):
                            merged_pi.update(secret_dict.get("personal_info", {}))
                            vault_unlocked = True
                    except Exception:
                        pass
            elif _allow_unencrypted_init:
                # Internal-only path used strictly when migrating legacy unencrypted row during first PIN setup
                vault_unlocked = True

            raw_phone = cand.get("phone", user.get("whatsapp", "") if (user and _allow_unencrypted_init) else "") or merged_pi.get("phone", "")
            if str(raw_phone).startswith(VAULT_PREFIX):
                dec_p = decrypt_vault_payload(str(raw_phone), active_key) if active_key else None
                if dec_p is not None:
                    raw_phone = dec_p
                    vault_unlocked = True
                else:
                    raw_phone = mask_sensitive_value("", "phone")

            raw_email = cand.get("email", user.get("email", "") if (user and _allow_unencrypted_init) else "") or merged_pi.get("email", "")
            if str(raw_email).startswith(VAULT_PREFIX):
                dec_e = decrypt_vault_payload(str(raw_email), active_key) if active_key else None
                if dec_e is not None:
                    raw_email = dec_e
                    vault_unlocked = True
                else:
                    raw_email = mask_sensitive_value("", "generic")

            is_locked = not vault_unlocked
            merged_pi.update({
                "first_name": cand.get("first_name", "") or merged_pi.get("first_name", ""),
                "last_name": cand.get("last_name", "") or merged_pi.get("last_name", ""),
                "full_name": cand.get("full_name", def_name) or merged_pi.get("full_name", def_name),
                "headline": cand.get("headline", "") or merged_pi.get("headline", ""),
                "email": raw_email if not is_locked else mask_sensitive_value("", "generic"),
                "phone": raw_phone if not is_locked else mask_sensitive_value("", "phone"),
                "city": cand.get("city", "Jakarta") or merged_pi.get("city", "Jakarta"),
                "country": cand.get("country", "Indonesia") or merged_pi.get("country", "Indonesia"),
                "about": cand.get("about", "") or merged_pi.get("about", ""),
            })

            # Mandatory Zero-Knowledge PII Guard (UU PDP):
            # SEBELUM user input PIN pengaman, seluruh field PII WAJIB tersensor (tidak pernah tampil)
            if is_locked:
                for sk in SENSITIVE_PI_KEYS:
                    merged_pi[sk] = mask_sensitive_value(
                        "",
                        "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk in ("phone", "whatsapp") else "generic"),
                    )

            return {
                "personal_info": merged_pi,
                "education": cand.get("education", []) if not is_locked else [],
                "experiences": cand.get("experiences", []) if not is_locked else [],
                "skills": cand.get("skills", []),
                "target_keywords": cand.get("target_keywords", []),
                "blacklist_keywords": extra_pi.get("blacklist_keywords", []),
                "expected_salary": cand.get("expected_salary", "8000000"),
                "vault_security": {
                    "enabled": vault_enabled,
                    "needs_setup": not vault_enabled,
                    "locked": is_locked,
                    "unlocked": bool(vault_unlocked),
                }
            }

        if os.path.exists(self._profile_path):
            with open(self._profile_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save(self, data: dict, user: Optional[dict] = None, vault_key: Optional[str] = None):
        cand_id = user["id"] if user and user.get("id") else "demo"
        active_key = vault_key if vault_key is not None else self._keys.get(cand_id)
        existing_cand = self._profiles.get_candidate_profile(cand_id)
        existing_extra = (existing_cand.get("personal_info_extra") if (existing_cand and isinstance(existing_cand.get("personal_info_extra"), dict)) else {}) or {}
        was_vault_encrypted = self.is_encrypted(existing_cand)

        # Jika user memiliki active_key (Brankas Data diaktifkan), enkripsi field sensitif sebelum masuk ke DB!
        to_save = json.loads(json.dumps(data))
        p_info = to_save.get("personal_info", to_save) or {}
        if "blacklist_keywords" in to_save and isinstance(to_save.get("blacklist_keywords"), list):
            p_info["blacklist_keywords"] = to_save["blacklist_keywords"]
        elif "blacklist_keywords" not in p_info and "blacklist_keywords" in existing_extra:
            p_info["blacklist_keywords"] = existing_extra["blacklist_keywords"]

        old_blob = str(existing_extra.get("_vault_blob", ""))
        old_dec = decrypt_vault_payload(old_blob, active_key) if (active_key and old_blob.startswith(VAULT_PREFIX)) else None
        if active_key and was_vault_encrypted and old_blob.startswith(VAULT_PREFIX) and old_dec is None:
            # A wrong PIN must never re-key the vault: that would drop every stored secret for good.
            raise WrongVaultPinError("Kode Keamanan / PIN salah! Data tidak disimpan.")
        if not active_key or (was_vault_encrypted and old_dec is None):
            # The caller only saw the locked view, where education/experiences are hidden as []. Keep
            # the stored lists instead of overwriting them with that empty placeholder.
            for list_key in ("education", "experiences"):
                if not to_save.get(list_key) and existing_cand and existing_cand.get(list_key):
                    to_save[list_key] = existing_cand[list_key]

        if active_key:
            secret_pi = {}
            # Muat secret lama terlebih dahulu agar field yang sedang ter-mask tidak hilang
            if old_blob.startswith(VAULT_PREFIX):
                if old_dec:
                    try:
                        secret_pi.update(json.loads(old_dec).get("personal_info", {}))
                    except Exception:
                        pass
            for sk in SENSITIVE_PI_KEYS:
                val = p_info.get(sk, "")
                if val and not str(val).startswith("🔒") and "•" not in str(val):
                    secret_pi[sk] = val
                elif sk in secret_pi:
                    val = secret_pi[sk]
                if val:
                    p_info[sk] = mask_sensitive_value(str(val), "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk == "phone" else "generic"))
            blob_plain = json.dumps({"personal_info": secret_pi}, ensure_ascii=False)
            p_info["_vault_blob"] = encrypt_vault_payload(blob_plain, active_key)
            p_info["_vault_enabled"] = True
            if secret_pi.get("phone"):
                p_info["phone"] = encrypt_vault_payload(str(secret_pi["phone"]), active_key)
            if secret_pi.get("email"):
                p_info["email"] = encrypt_vault_payload(str(secret_pi["email"]), active_key)
            to_save["personal_info"] = p_info
        elif was_vault_encrypted:
            # Brankas sedang terkunci (locked): JANGAN timpa _vault_blob dengan teks '🔒 [Terkunci]'!
            p_info["_vault_blob"] = existing_extra.get("_vault_blob")
            p_info["_vault_enabled"] = True
            for sk in SENSITIVE_PI_KEYS:
                val = str(p_info.get(sk, "")).strip()
                if val and not val.startswith("🔒") and "•" not in val and val != str(existing_extra.get(sk, "")).strip():
                    # A new raw value while locked cannot be encrypted, and must not land in plaintext.
                    raise VaultLockedError(
                        "🔒 Brankas Data Pribadi sedang terkunci. Masukkan PIN Pengaman Anda untuk mengubah data pribadi.",
                    )
                p_info[sk] = existing_extra.get(sk, mask_sensitive_value("", "ktp" if sk in ("ktp_number", "nik") else ("phone" if sk in ("phone", "whatsapp") else "generic")))
            if existing_cand and str(existing_cand.get("phone", "")).startswith(VAULT_PREFIX):
                p_info["phone"] = existing_cand["phone"]
            if existing_cand and str(existing_cand.get("email", "")).startswith(VAULT_PREFIX):
                p_info["email"] = existing_cand["email"]
            to_save["personal_info"] = p_info
        else:
            # Mandatory Zero-Knowledge PII Policy: tolak penyimpanan PII plaintext ke DB tanpa PIN pengaman!
            has_raw_pii = any(
                str(p_info.get(sk, "")).strip()
                and not str(p_info.get(sk, "")).strip().startswith("🔒")
                and "•" not in str(p_info.get(sk, ""))
                for sk in SENSITIVE_PI_KEYS
            )
            if has_raw_pii:
                raise VaultLockedError(
                    "🔒 Wajib buat / masukkan PIN Pengaman Data (Brankas UU PDP) terlebih dahulu sebelum menyimpan data pribadi Anda ke database.",
                )

        # Simpan ke DB terlebih dahulu
        self._profiles.save_candidate_profile(cand_id, to_save)
        if cand_id in ("demo", "usr_demo"):
            other_id = "demo" if cand_id == "usr_demo" else "usr_demo"
            self._profiles.save_candidate_profile(other_id, to_save)

        # Sinkronisasi ke profile_data.json dan config.json HANYA untuk akun demo
        if cand_id in ("demo", "usr_demo"):
            with open(self._profile_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            if os.path.exists(self._config_path):
                try:
                    with open(self._config_path, "r", encoding="utf-8") as f:
                        cfg = json.load(f)
                    p = data.get("personal_info", data)
                    cfg["profile"]["first_name"] = p.get("first_name", "Alex")
                    cfg["profile"]["last_name"] = p.get("last_name", "Morgan")
                    cfg["profile"]["full_name"] = f"{p.get('first_name', '')} {p.get('last_name', '')}".strip() or "Alex Morgan"
                    cfg["profile"]["phone"] = p.get("phone", "")
                    cfg["profile"]["email"] = p.get("email", "")
                    cfg["profile"]["city"] = p.get("city", "Jakarta")
                    with open(self._config_path, "w", encoding="utf-8") as f:
                        json.dump(cfg, f, indent=2, ensure_ascii=False)
                except Exception:
                    pass

    def is_encrypted(self, cand: Optional[dict]) -> bool:
        if not cand:
            return False
        extra = cand.get("personal_info_extra")
        if isinstance(extra, dict) and str(extra.get("_vault_blob", "")).startswith(VAULT_PREFIX):
            return True
        if str(cand.get("phone", "")).startswith(VAULT_PREFIX):
            return True
        return False
