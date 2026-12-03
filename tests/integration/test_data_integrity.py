"""
Per-user keys, no implicit owner, hashed tokens, safe payment confirmation and a complete erasure.
Runs against the dev database like the rest of tests/integration; every row it makes is removed again.
"""
import hashlib
import os
import uuid
from datetime import datetime, timedelta

import psycopg2
import pytest

from domain.auth import TRIAL_CLAIM_TOMBSTONE
from domain.exceptions import ValidationFailedError

JOB = dict(platform="JobStreet", title="Finance Staff", company="PT Astra", location="Jakarta", url="https://jobstreet.co.id/job/76543210")


def _future(hours=1):
    return (datetime.now() + timedelta(hours=hours)).isoformat()


# ---- two people, one portal job id ---------------------------------------------------------------------------
def test_two_people_can_apply_to_the_same_portal_job(db, make_user):
    a, b = make_user(), make_user()
    job_id = f"it-{uuid.uuid4().hex[:10]}"
    assert db.applications.record_application(job_id, user_id=a, **JOB) == job_id
    assert db.applications.record_application(job_id, user_id=b, **JOB) == job_id
    assert db.applications.get_application_by_job_id(job_id, a) and db.applications.get_application_by_job_id(job_id, b)
    # the daily quota counts the second person's application too (it used to vanish, so it was never counted)
    assert db.applications.get_today_applied_count(user_id=b) == 1
    assert db.applications.get_applications(user_id=b)["total"] == 1


def test_changing_or_deleting_your_row_never_touches_the_other_persons(db, make_user):
    a, b = make_user(), make_user()
    job_id = f"it-{uuid.uuid4().hex[:10]}"
    db.applications.record_application(job_id, user_id=a, **JOB)
    db.applications.record_application(job_id, user_id=b, **JOB)
    assert db.applications.update_application_status(job_id, "INTERVIEW", notes="a only", user_id=a) is True
    assert db.applications.get_application_by_job_id(job_id, b)["status"] == "APPLIED"
    assert db.applications.update_application_details(job_id, {"company": "Changed"}, user_id=a) is True
    assert db.applications.get_application_by_job_id(job_id, b)["company"] == "PT Astra"
    assert db.applications.delete_application(job_id, user_id=a) is True
    assert db.applications.get_application_by_job_id(job_id, a) is None
    assert db.applications.get_application_by_job_id(job_id, b) is not None


def test_recording_the_same_posting_again_updates_your_own_row_and_keeps_a_later_stage(db, uid):
    job_id = f"it-{uuid.uuid4().hex[:10]}"
    db.applications.record_application(job_id, user_id=uid, **JOB)
    db.applications.update_application_status(job_id, "INTERVIEW", user_id=uid)
    # same job id, a different title: it takes the upsert path, which must not move the stage backwards
    db.applications.record_application(job_id, platform="JobStreet", title="Other Title", company="Other Co", location="", url="https://x.id/other", user_id=uid)
    row = db.applications.get_application_by_job_id(job_id, uid)
    assert row["status"] == "INTERVIEW" and row["title"] == "Other Title"


def test_a_job_id_that_does_not_fit_the_column_is_refused_up_front(db, uid):
    with pytest.raises(ValueError):
        db.applications.record_application("x" * 101, user_id=uid, **JOB)
    with pytest.raises(ValueError):
        db.applications.record_application("   ", user_id=uid, **JOB)


# ---- no implicit owner -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("call", [
    lambda db: db.applications.get_applications(),
    lambda db: db.applications.get_all_applications(),
    lambda db: db.applications.get_today_applied_count(),
    lambda db: db.applications.update_application_status("j", "APPLIED"),
    lambda db: db.applications.update_application_details("j", {"notes": "x"}),
    lambda db: db.applications.delete_application("j"),
    lambda db: db.applications.record_application("j", user_id="", **JOB),
    lambda db: db.qa.get_qa_list(),
    lambda db: db.qa.get_qa_list(category="Umum"),
    lambda db: db.qa.add_qa("q", "a"),
    lambda db: db.qa.update_qa(1, "q", "a"),
    lambda db: db.qa.delete_qa(1),
    lambda db: db.qa.get_pending_questions(),
    lambda db: db.qa.answer_question(1, "a"),
    lambda db: db.activity.get_recent_logs(),
    lambda db: db.generated_forms.get_generated_forms(),
    lambda db: db.generated_forms.record_generated_form("a", "b", "/x", 0, []),
    lambda db: db.payments.get_payments(),
    lambda db: db.sessions.create_session("t", "", _future()),
])
def test_a_query_without_an_owner_fails_instead_of_reaching_everyone(db, call):
    with pytest.raises(ValueError):
        call(db)


def test_the_database_itself_refuses_rows_with_no_owner_or_an_owner_that_does_not_exist(db):
    with pytest.raises(psycopg2.errors.NotNullViolation):
        with db.get_conn() as conn:
            conn.execute("INSERT INTO qa_bank (question, answer) VALUES ('q', 'a')")
    with pytest.raises(psycopg2.errors.ForeignKeyViolation):
        with db.get_conn() as conn:
            conn.execute("INSERT INTO user_sessions (token, user_id, expires_at, created_at) VALUES (%s, 'no_such_user', NOW(), NOW())", (uuid.uuid4().hex,))


def test_an_event_that_belongs_to_nobody_is_stored_without_an_owner_and_shown_to_nobody(db, uid):
    marker = f"it-system-{uuid.uuid4().hex}"
    db.activity.log_activity("admin", "IT_SYSTEM", marker)
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM activity_logs WHERE message = %s", (marker,))
        rows = cur.fetchall()
        cur.execute("DELETE FROM activity_logs WHERE message = %s", (marker,))
    assert [r["user_id"] for r in rows] == [None]
    assert all(marker not in (log["message"] or "") for log in db.activity.get_recent_logs(user_id=uid))


# ---- tokens at rest are hashes ---------------------------------------------------------------------------------
def test_session_tokens_are_stored_as_hashes_and_still_work(db, uid):
    token = uuid.uuid4().hex + uuid.uuid4().hex
    db.sessions.create_session(token, uid, _future())
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT token FROM user_sessions WHERE user_id = %s", (uid,))
        stored = [r["token"] for r in cur.fetchall()]
    assert stored == [hashlib.sha256(token.encode()).hexdigest()] and token not in stored
    assert db.sessions.get_session_user(token)["id"] == uid
    assert db.sessions.get_session_user(stored[0]) is None        # the stored hash is not a usable credential
    db.sessions.delete_session(token)
    assert db.sessions.get_session_user(token) is None


def test_a_repeated_session_token_cannot_move_a_session_to_another_user(db, make_user):
    a, b = make_user(), make_user()
    token = uuid.uuid4().hex
    db.sessions.create_session(token, a, _future())
    db.sessions.create_session(token, b, _future(2))
    assert db.sessions.get_session_user(token)["id"] == a


def test_a_password_reset_link_works_once_and_is_stored_hashed(db, uid):
    token = uuid.uuid4().hex
    db.sessions.create_password_reset(token, uid, _future())
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT token FROM password_resets WHERE user_id = %s", (uid,))
        assert [r["token"] for r in cur.fetchall()] == [hashlib.sha256(token.encode()).hexdigest()]
    assert db.sessions.consume_password_reset(token, "new-hash") == uid
    assert db.sessions.consume_password_reset(token, "another-hash") is None
    assert db.users.get_user_by_id(uid)["password_hash"] == "new-hash"


# ---- confirming a payment --------------------------------------------------------------------------------------
def _invoice(db, user, plan, amount, tag=""):
    inv = f"INV-IT-{uuid.uuid4().hex[:8].upper()}{tag}"
    db.payments.create_payment(inv, user, "IT User", f"{user}@karivio.test", plan, amount, 111, amount + 111)
    return inv


def test_only_a_pending_invoice_can_be_confirmed_and_a_second_click_grants_nothing(db, make_user):
    user = make_user(tier="UNPAID")
    inv = _invoice(db, user, "Gold", 49000)
    assert db.payments.confirm_payment(inv) is True
    first = db.users.get_user_by_id(user)["subscription_expires_at"]
    with db.get_conn() as conn:                                   # pretend a day has passed
        conn.execute("UPDATE users SET subscription_expires_at = subscription_expires_at - interval '1 day' WHERE id = %s", (user,))
    with pytest.raises(ValidationFailedError, match="CONFIRMED"):
        db.payments.confirm_payment(inv)
    assert db.users.get_user_by_id(user)["subscription_expires_at"] == first - timedelta(days=1)   # not extended again


def test_a_rejected_invoice_cannot_be_confirmed_and_a_confirmed_one_cannot_be_rejected(db, make_user):
    user = make_user(tier="UNPAID")
    rejected, paid = _invoice(db, user, "Gold", 49000, "R"), _invoice(db, user, "Gold", 49000, "P")
    assert db.payments.reject_payment(rejected, "no transfer", datetime.now().isoformat()) is True
    with pytest.raises(ValidationFailedError, match="REJECTED"):
        db.payments.confirm_payment(rejected)
    assert db.users.get_user_by_id(user)["tier"] == "UNPAID"
    db.payments.confirm_payment(paid)
    with pytest.raises(ValidationFailedError, match="CONFIRMED"):
        db.payments.reject_payment(paid, "oops", datetime.now().isoformat())
    assert db.payments.reject_payment("INV-MISSING", "n", datetime.now().isoformat()) is False


def test_an_old_cheaper_invoice_does_not_downgrade_a_paying_customer(db, make_user):
    user = make_user(tier="UNPAID")
    gold, platinum = _invoice(db, user, "Gold", 49000, "G"), _invoice(db, user, "Platinum", 99000, "P")
    db.payments.confirm_payment(platinum)
    expires = db.users.get_user_by_id(user)["subscription_expires_at"]
    assert db.payments.confirm_payment(gold) is True               # the money arrived, the invoice is settled...
    row = db.users.get_user_by_id(user)
    assert row["tier"] == "PRO" and row["subscription_expires_at"] == expires   # ...but the plan stays
    assert "tidak diturunkan" in db.payments.get_payment(gold)["notes"]


def test_an_expired_higher_plan_does_not_block_a_new_lower_one(db, make_user):
    user = make_user(tier="PRO")
    with db.get_conn() as conn:
        conn.execute("UPDATE users SET subscription_expires_at = NOW() - interval '1 day' WHERE id = %s", (user,))
    assert db.payments.confirm_payment(_invoice(db, user, "Gold", 49000)) is True
    assert db.users.get_user_by_id(user)["tier"] == "STANDAR"


# ---- who owns a generated file ---------------------------------------------------------------------------------
def test_a_file_name_recorded_for_two_people_belongs_to_nobody(db, make_user):
    a, b = make_user(), make_user()
    name = f"it_same_{uuid.uuid4().hex}.xlsx"
    db.generated_forms.record_generated_form("in.xlsx", name, "/tmp/it-a", 1, [], user_id=a)
    assert db.generated_forms.get_form_owner(name) == a
    db.generated_forms.record_generated_form("in.xlsx", name, "/tmp/it-b", 1, [], user_id=b)
    assert db.generated_forms.get_form_owner(name) is None
    assert db.generated_forms.get_form_owner("it_unknown.xlsx") is None


# ---- erasing an account ----------------------------------------------------------------------------------------
def test_deleting_an_account_removes_its_files_and_cv_variants_but_never_a_file_outside_the_output_folder(db, make_user, tmp_path, monkeypatch):
    from core import multi_cv
    from infrastructure.repositories import users as users_repo
    monkeypatch.setattr(multi_cv, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(multi_cv, "VARIANTS_FILE", str(tmp_path / "cv_variants.json"))
    monkeypatch.setattr(multi_cv, "LOCK_FILE", str(tmp_path / "cv_variants.lock"))

    uid = make_user(tier="UNPAID")
    other = make_user(tier="UNPAID")
    inside = os.path.join(users_repo.OUTPUT_DIR, f"it_erase_{uuid.uuid4().hex}.pdf")
    os.makedirs(users_repo.OUTPUT_DIR, exist_ok=True)
    with open(inside, "w") as fh:
        fh.write("personal data")
    outside = tmp_path / "outside.pdf"
    outside.write_text("not ours to delete")
    db.generated_forms.record_generated_form("a", os.path.basename(inside), inside, 1, [], user_id=uid)
    db.generated_forms.record_generated_form("b", "outside.pdf", str(outside), 1, [], user_id=uid)
    multi_cv.list_cv_variants(uid, {"headline": "Staff"})
    multi_cv.list_cv_variants(other, {"headline": "Other"})

    try:
        db.users.delete_user_account_and_data(uid)
        assert not os.path.exists(inside)                       # the generated file is gone with the account
        assert outside.exists()                                 # a path outside generated_forms/ is never touched
        store = multi_cv._load_store()
        assert uid not in store and other in store              # only this user's variants went
    finally:
        if os.path.exists(inside):
            os.remove(inside)


def test_deleting_an_account_keeps_a_financial_record_without_anyone_in_it(db, make_user):
    referrer = make_user(tier="UNPAID")
    uid = make_user(tier="UNPAID", referred_by=referrer)
    inv = _invoice(db, uid, "Gold", 49000)
    db.payments.confirm_payment(inv)
    db.users.delete_user_account_and_data(uid)
    row = db.payments.get_payment(inv)
    try:
        assert row["amount"] == 49000 and row["plan_name"] == "Gold" and row["status"] == "CONFIRMED" and row["confirmed_at"]
        assert row["user_id"] == TRIAL_CLAIM_TOMBSTONE
        assert (row["user_name"], row["user_email"], row["wa_link"], row["notes"]) == ("", "", "", "")
    finally:
        with db.get_conn() as conn:
            conn.execute("DELETE FROM payments WHERE invoice_no = %s", (inv,))


def test_deleting_a_referrer_clears_the_id_from_the_people_they_referred(db, make_user):
    referrer = make_user(tier="UNPAID")
    friend = make_user(tier="UNPAID", referred_by=referrer)
    db.users.delete_user_account_and_data(referrer)
    assert db.users.get_user_by_id(friend)["referred_by"] is None
    with db.get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS n FROM users WHERE referred_by = %s", (referrer,))
        assert cur.fetchone()["n"] == 0


def test_the_database_cascades_when_a_user_row_is_removed(db, make_user):
    uid = make_user(tier="UNPAID")
    db.qa.add_qa("q", "a", user_id=uid)
    db.applications.record_application(f"it-{uuid.uuid4().hex[:8]}", user_id=uid, **JOB)
    db.sessions.create_session(uuid.uuid4().hex, uid, _future())
    with db.get_conn() as conn:
        conn.execute("DELETE FROM users WHERE id = %s", (uid,))
        cur = conn.cursor()
        for table in ("qa_bank", "applied_jobs", "user_sessions"):
            cur.execute(f"SELECT COUNT(*) AS n FROM {table} WHERE user_id = %s", (uid,))
            assert cur.fetchone()["n"] == 0, table
