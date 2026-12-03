from datetime import datetime, timedelta
import pytest
from domain.exceptions import ValidationFailedError


# ---- users -------------------------------------------------------------------------------------

def test_normalize_wa_handles_local_and_international_formats(db):
    norm = db.users._normalize_wa
    assert norm("0812-3456-7890") == "6281234567890"
    assert norm("81234567890") == "6281234567890"
    assert norm("+62 812 3456 7890") == "6281234567890"
    assert norm("123") == ""
    assert norm(None) == ""


def test_trial_activates_once_and_locks_the_whatsapp_number(db, make_user):
    wa = "08" + "7" + str(int(datetime.now().timestamp()))[-8:]
    first, second = make_user(tier="UNPAID", whatsapp=wa), make_user(tier="UNPAID", whatsapp=wa)
    res = db.users.activate_user_trial(first, days=7, whatsapp=wa)
    assert res["ok"] is True and db.users.get_user_by_id(first)["tier"] == "TRIAL"
    again = db.users.activate_user_trial(first, days=7, whatsapp=wa)
    assert again["ok"] is False and again["reason"] == "already_claimed"
    other = db.users.activate_user_trial(second, days=7, whatsapp=wa)
    assert other["ok"] is False and other["reason"] == "wa_used"
    assert db.users.get_user_by_id(second)["tier"] == "UNPAID"


def test_paid_user_cannot_claim_a_trial(db, make_user):
    paid = make_user(tier="STANDAR")
    res = db.users.activate_user_trial(paid, days=7, whatsapp="0812" + datetime.now().strftime("%H%M%S%f")[:8])
    assert res["ok"] is False and res["reason"] == "already_claimed"
    assert db.users.get_user_by_id(paid)["tier"] == "STANDAR"


def test_portal_trial_binds_one_portal_account_to_one_user(db, make_user):
    a, b = make_user(), make_user()
    phash = "ab" * 20 + datetime.now().strftime("%f")
    assert db.users.bind_or_verify_portal_trial(a, "jobstreet", phash) == {"allowed": True, "bound": True}
    assert db.users.bind_or_verify_portal_trial(a, "jobstreet", phash)["allowed"] is True
    denied = db.users.bind_or_verify_portal_trial(b, "jobstreet", phash)
    assert denied["allowed"] is False and "JobStreet" in denied["detail"]
    assert db.users.bind_or_verify_portal_trial(b, "jobstreet", "short") == {"allowed": True, "bound": False}


def test_update_user_tier_last_login_and_admin_listing(db, uid):
    assert db.users.update_user_tier(uid, "VIP") is True
    assert db.users.get_user_by_id(uid)["tier"] == "VIP"
    db.users.update_last_login(uid)
    assert any(u["id"] == uid for u in db.users.list_users_for_admin(limit=500))


# ---- sessions & password reset -----------------------------------------------------------------

def test_password_reset_token_is_single_use(db, uid):
    token = f"rst_{uid}"
    db.sessions.create_password_reset(token, uid, (datetime.now() + timedelta(minutes=30)).isoformat())
    assert db.sessions.consume_password_reset(token, "new-hash") == uid
    assert db.users.get_user_by_id(uid)["password_hash"] == "new-hash"
    assert db.sessions.consume_password_reset(token, "again") is None


def test_expired_password_reset_token_is_rejected(db, uid):
    token = f"old_{uid}"
    db.sessions.create_password_reset(token, uid, (datetime.now() - timedelta(minutes=1)).isoformat())
    assert db.sessions.consume_password_reset(token, "x") is None


def test_deleting_all_sessions_logs_the_user_out_everywhere(db, uid):
    future = (datetime.now() + timedelta(hours=1)).isoformat()
    for n in range(2):
        db.sessions.create_session(f"s{n}_{uid}", uid, future)
    db.sessions.delete_all_user_sessions(uid)
    assert db.sessions.get_session_user(f"s0_{uid}") is None and db.sessions.get_session_user(f"s1_{uid}") is None


# ---- applications ------------------------------------------------------------------------------

def test_application_listing_filters_and_details_update(db, uid):
    db.applications.record_application("a1", "Jobstreet", "Finance Staff", "PT Alpha", "Jakarta", "https://x.id/a1", user_id=uid)
    db.applications.record_application("a2", "LinkedIn", "Tax Officer", "PT Beta", "Bandung", "https://x.id/a2", user_id=uid)
    listing = db.applications.get_applications(user_id=uid)
    assert len(db.applications.get_all_applications(user_id=uid)) == 2
    assert listing is not None
    only = db.applications.get_applications(user_id=uid, search="Tax")
    rows = only.get("jobs", only.get("applications", []))
    assert [r["job_id"] for r in rows] == ["a2"]
    assert db.applications.update_application_details("a1", {"notes": "call HR"}, user_id=uid) is True
    assert db.applications.get_application_by_job_id("a1", uid)["notes"] == "call HR"
    assert db.applications.update_application_details("missing", {"notes": "x"}, user_id=uid) is False


# ---- Q&A / pending questions ------------------------------------------------------------------

def test_pending_question_is_answered_and_readable_only_by_owner(db, make_user):
    owner, other = make_user(), make_user()
    now = datetime.now()
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO pending_questions (platform, question_text, user_id, created_at) VALUES ('jobstreet', 'Gaji harapan', %s, %s) RETURNING id",
            (owner, now),
        )
        qid = cur.fetchone()["id"]
    assert [q["id"] for q in db.qa.get_pending_questions(user_id=owner)] == [qid]
    assert db.qa.get_pending_question_text(qid, owner) == "Gaji harapan"
    assert db.qa.get_pending_question_text(qid, other) is None
    assert db.qa.answer_question(qid, "Rp 8 juta", user_id=other) is False
    assert db.qa.answer_question(qid, "Rp 8 juta", user_id=owner) is True
    assert db.qa.get_pending_questions(user_id=owner) == []


# ---- generated forms ---------------------------------------------------------------------------

def test_generated_forms_are_listed_per_user(db, make_user):
    a, b = make_user(), make_user()
    db.generated_forms.record_generated_form("in.xlsx", f"out_{a}.xlsx", "/tmp/x", 2, ["x"], user_id=a)
    assert [f["output_filename"] for f in db.generated_forms.get_generated_forms(user_id=a)] == [f"out_{a}.xlsx"]
    assert db.generated_forms.get_generated_forms(user_id=b) == []


# ---- payments & referrals ----------------------------------------------------------------------

def _invoice(db, user, plan, amount):
    inv = f"INV-IT-{user[-8:]}-{plan}"
    db.payments.create_payment(inv, user, "IT User", f"{user}@karivio.test", plan, amount, 111, amount + 111)
    return inv


def test_confirming_a_payment_activates_the_matching_tier_for_30_days(db, make_user):
    for plan, amount, tier in [("Gold", 49000, "STANDAR"), ("Platinum", 99000, "PRO"), ("VIP", 149000, "VIP")]:
        user = make_user(tier="UNPAID")
        assert db.payments.confirm_payment(_invoice(db, user, plan, amount)) is True
        row = db.users.get_user_by_id(user)
        assert row["tier"] == tier and row["subscription_expires_at"] is not None
    assert db.payments.confirm_payment("INV-MISSING") is False


def test_referral_commission_is_paid_once_on_first_confirmed_payment(db, make_user):
    referrer = make_user()
    code = db.referrals.ensure_referral_code(referrer, "Referrer")
    friend = make_user(tier="UNPAID")
    assert db.referrals.apply_referral_signup(friend, "Friend", code) is True
    assert db.referrals.apply_referral_signup(friend, "Friend", "NOPE0000") is False
    inv = _invoice(db, friend, "Gold", 49000)
    db.payments.confirm_payment(inv)
    summary = db.referrals.get_referral_summary(referrer, "Referrer")
    assert (summary["total_invited"], summary["paid_referrals"], summary["total_commission"], summary["bonus_quota"]) == (1, 1, 9800, 10)
    with pytest.raises(ValidationFailedError):
        db.payments.confirm_payment(inv)  # confirming again must not pay twice, nor grant another 30 days
    assert db.referrals.get_referral_summary(referrer, "Referrer")["total_commission"] == 9800


def test_admin_payment_listing_puts_pending_first(db, make_user):
    user = make_user()
    pending = _invoice(db, user, "Gold", 49000)
    done = _invoice(db, make_user(), "Platinum", 99000)
    db.payments.confirm_payment(done)
    ids = [p["invoice_no"] for p in db.payments.list_payments_for_admin(limit=500)]
    assert pending in ids and done in ids
    assert ids.index(pending) < ids.index(done)


def test_trial_requires_a_valid_whatsapp_number(db, make_user):
    user = make_user(tier="UNPAID")
    res = db.users.activate_user_trial(user, days=7, whatsapp="")
    assert res["ok"] is False and res["reason"] == "wa_required"
    assert db.users.get_user_by_id(user)["tier"] == "UNPAID"
