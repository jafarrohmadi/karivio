"""Right to erasure (UU PDP): nothing that identifies a deleted user may remain, except an anonymous trial lock."""
from datetime import datetime, timedelta

from domain.auth import TRIAL_CLAIM_TOMBSTONE, phone_claim_key


def _rows_mentioning(db, needle):
    found = {}
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT table_name, column_name FROM information_schema.columns "
                    "WHERE table_schema='public' AND data_type IN ('character varying','text')")
        for col in cur.fetchall():
            cur.execute(f'SELECT COUNT(*) n FROM "{col["table_name"]}" WHERE "{col["column_name"]}"::text LIKE %s', (f"%{needle}%",))
            if cur.fetchone()["n"]:
                found[f"{col['table_name']}.{col['column_name']}"] = True
    return sorted(found)


def test_deleting_an_account_leaves_no_identifying_rows(db, make_user):
    phone = "08127" + str(int(datetime.now().timestamp()))[-7:]
    uid = make_user(tier="UNPAID", whatsapp=phone)
    email = f"{uid}@karivio.test"
    db.profiles.save_candidate_profile(uid, {"personal_info": {"full_name": "Erase Me", "email": email, "phone": phone}})
    db.qa.add_qa("Q", "A", user_id=uid)
    db.applications.record_application("er-1", "JobStreet", "T", "C", "L", "https://x.id/9", user_id=uid)
    db.activity.log_activity("auth", "LOGIN_SUCCESS", f"User Erase Me ({email}) berhasil masuk.", user_id=uid)
    db.sessions.create_session("tok_" + uid, uid, (datetime.now() + timedelta(days=1)).isoformat())
    db.sessions.create_password_reset("rst_" + uid, uid, (datetime.now() + timedelta(days=1)).isoformat())
    db.payments.create_payment("INV-ER-" + uid[-6:], uid, "Erase Me", email, "Gold", 49000, 1, 49001)
    db.referrals.ensure_referral_code(uid, "Erase Me")
    db.users.activate_user_trial(uid, days=7, whatsapp=phone)
    assert _rows_mentioning(db, uid)            # sanity: the probe data really is there
    lock = phone_claim_key(db.users._normalize_wa(phone), db.claim_salt)

    try:
        db.users.delete_user_account_and_data(uid)
        assert _rows_mentioning(db, uid) == []
        assert _rows_mentioning(db, email) == []
        assert _rows_mentioning(db, phone[-8:]) == []
    finally:
        with db.get_conn() as conn:             # the anonymous lock is meant to outlive the account; do not litter the dev DB
            conn.execute("DELETE FROM trial_claims WHERE claim_key = %s", (lock,))


def test_the_trial_lock_survives_deletion_but_is_anonymous(db, make_user):
    phone = "08128" + str(int(datetime.now().timestamp()))[-7:]
    uid = make_user(tier="UNPAID", whatsapp=phone)
    assert db.users.activate_user_trial(uid, days=7, whatsapp=phone)["ok"] is True
    key = phone_claim_key(db.users._normalize_wa(phone), db.claim_salt)
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (key,))
        assert cur.fetchone()["user_id"] == uid

    db.users.delete_user_account_and_data(uid)

    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM trial_claims WHERE claim_key = %s", (key,))
        assert cur.fetchone()["user_id"] == TRIAL_CLAIM_TOMBSTONE
        # a new account with the same number is still refused a second trial
    newcomer = make_user(tier="UNPAID", whatsapp=phone)
    assert db.users.activate_user_trial(newcomer, days=7, whatsapp=phone)["reason"] == "wa_used"
    with db.get_conn() as conn:
        conn.execute("DELETE FROM trial_claims WHERE claim_key = %s", (key,))


def test_phone_numbers_are_never_stored_in_the_clear_in_trial_claims(db, make_user):
    phone = "08129" + str(int(datetime.now().timestamp()))[-7:]
    uid = make_user(tier="UNPAID", whatsapp=phone)
    db.users.activate_user_trial(uid, days=7, whatsapp=phone)
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT claim_key FROM trial_claims WHERE user_id = %s", (uid,))
        keys = [r["claim_key"] for r in cur.fetchall()]
    assert keys and all(phone[-8:] not in k and len(k) == 67 for k in keys)


def test_legacy_plaintext_claims_are_migrated_to_hashes_by_the_schema_bootstrap(db, make_user):
    phone = "08120" + str(int(datetime.now().timestamp()))[-7:]
    uid = make_user(tier="UNPAID", whatsapp=phone)
    normalized = db.users._normalize_wa(phone)
    with db.get_conn() as conn:
        conn.execute("INSERT INTO trial_claims (claim_key, claim_type, user_id, created_at) VALUES (%s, 'whatsapp', %s, NOW())",
                     (f"wa:{normalized}", uid))
    db.init_schema()
    db.init_schema()                       # idempotent: a second run must not hash the hash again
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT claim_key FROM trial_claims WHERE user_id = %s", (uid,))
        assert [r["claim_key"] for r in cur.fetchall()] == [phone_claim_key(normalized, db.claim_salt)]
