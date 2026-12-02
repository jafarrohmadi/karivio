"""
Exercise get_profile_data / save_profile_data through every vault state and dump the observable
results. Run before and after a refactor and diff the two JSON files.

    python tests/golden/capture_vault.py /tmp/vault_before.json
"""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from fastapi import HTTPException  # noqa: E402

from core import deps  # noqa: E402
from core.database import db  # noqa: E402

PII = {"full_name": "Budi Santoso", "headline": "Finance Staff", "email": "budi@example.com", "phone": "081234567890",
       "city": "Bandung", "ktp_number": "3201010101010001", "address": "Jl. Mawar 1", "birth_date": "1999-05-04", "about": "Halo"}
CLEAN = {"full_name": "Budi Santoso", "headline": "Finance Staff", "city": "Bandung", "about": "Halo"}


def view(profile):
    """Stable view of a profile result (ciphertext is random, so only plaintext/masked values count)."""
    pi = profile.get("personal_info", {})
    return {"pi": {k: pi.get(k) for k in sorted(pi) if not k.startswith("_vault")}, "vault": profile.get("vault_security"),
            "edu": len(profile.get("education", [])), "skills": profile.get("skills"), "salary": profile.get("expected_salary"),
            "blacklist": profile.get("blacklist_keywords")}


def attempt(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except HTTPException as exc:
        return {"http": exc.status_code, "detail": exc.detail}


def run():
    out = {}
    uid = f"usr_vault_{uuid.uuid4().hex[:8]}"
    db.users.create_user(uid, f"{uid}@karivio.test", "Vault Tester", "h", whatsapp="0812999", tier="STANDAR")
    user = {"id": uid, "full_name": "Vault Tester", "email": f"{uid}@karivio.test", "whatsapp": "0812999"}
    try:
        out["01_new_user_profile"] = view(deps.get_profile_data(user=user))
        out["02_save_pii_without_pin"] = attempt(deps.save_profile_data, {"personal_info": dict(PII), "skills": ["Excel"]}, user=user)
        out["03_save_clean_without_pin"] = attempt(deps.save_profile_data, {"personal_info": dict(CLEAN), "skills": ["Excel"], "expected_salary": "9000000"}, user=user)
        out["04_read_plain"] = view(deps.get_profile_data(user=user))
        out["05_enable_vault"] = attempt(deps.save_profile_data, {"personal_info": dict(PII), "skills": ["Excel", "Tax"], "blacklist_keywords": ["magang"]}, user=user, vault_key="1234")
        out["06_read_locked"] = view(deps.get_profile_data(user=user, vault_key=""))
        out["07_read_wrong_pin"] = view(deps.get_profile_data(user=user, vault_key="9999"))
        out["08_read_right_pin"] = view(deps.get_profile_data(user=user, vault_key="1234"))
        out["09_is_encrypted"] = deps.is_profile_vault_encrypted(db.profiles.get_candidate_profile(uid))
        deps.unlocked_vault_keys[uid] = "1234"
        out["10_read_via_keyring"] = view(deps.get_profile_data(user=user))
        out["11_active_key"] = deps.get_active_vault_key(user)
        deps.unlocked_vault_keys.pop(uid, None)
        masked = deps.get_profile_data(user=user, vault_key="")
        out["12_save_locked_keeps_secrets"] = attempt(deps.save_profile_data, {"personal_info": dict(masked["personal_info"], headline="Senior"), "skills": ["Excel"]}, user=user, vault_key="")
        out["13_read_after_locked_save"] = view(deps.get_profile_data(user=user, vault_key="1234"))
        out["14_edit_with_pin_keeps_other_secret"] = attempt(deps.save_profile_data, {"personal_info": {"city": "Jakarta", "phone": "0899"}}, user=user, vault_key="1234")
        out["15_read_after_edit"] = view(deps.get_profile_data(user=user, vault_key="1234"))
        out["16_unencrypted_migration_read"] = None
    finally:
        db.users.delete_user_account_and_data(uid)
    # legacy plaintext row migrated on first PIN
    uid2 = f"usr_vault_{uuid.uuid4().hex[:8]}"
    db.users.create_user(uid2, f"{uid2}@karivio.test", "Legacy User", "h", whatsapp="0812888", tier="STANDAR")
    user2 = {"id": uid2, "full_name": "Legacy User", "email": f"{uid2}@karivio.test", "whatsapp": "0812888"}
    try:
        db.profiles.save_candidate_profile(uid2, {"personal_info": {"full_name": "Legacy User", "email": "legacy@x.id", "phone": "0812888", "city": "Solo"}})
        out["16_unencrypted_migration_read"] = view(deps.get_profile_data(user=user2, _allow_unencrypted_init=True))
        out["17_locked_view_of_legacy"] = view(deps.get_profile_data(user=user2))
    finally:
        db.users.delete_user_account_and_data(uid2)
    return out


if __name__ == "__main__":
    data = run()
    with open(sys.argv[1], "w") as fh:
        json.dump(data, fh, indent=1, sort_keys=True, default=str)
    print(f"captured {len(data)} scenarios")
    for k in ("02_save_pii_without_pin", "05_enable_vault", "12_save_locked_keeps_secrets"):
        print(" ", k, "->", str(data[k])[:90])
