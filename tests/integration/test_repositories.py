from datetime import datetime, timedelta


def test_database_exposes_one_repository_per_entity(db):
    for name in ("profiles", "qa", "applications", "activity", "app_settings",
                 "generated_forms", "users", "sessions", "payments", "referrals"):
        assert hasattr(db, name)


def test_users_create_lookup_and_tier_change(db, uid):
    user = db.users.get_user_by_id(uid)
    assert user["email"] == f"{uid}@karivio.test"
    assert db.users.get_user_by_email(f"{uid}@karivio.test")["id"] == uid
    assert db.users.set_user_tier(uid, "PRO", None) is True
    assert db.users.get_user_by_id(uid)["tier"] == "PRO"
    assert db.users.set_user_tier("usr_missing", "PRO", None) is False


def test_session_lifecycle(db, uid):
    token = f"tok_{uid}"
    future = (datetime.now() + timedelta(hours=1)).isoformat()
    db.sessions.create_session(token, uid, future)
    assert db.sessions.get_session_user(token)["id"] == uid
    db.sessions.delete_session(token)
    assert db.sessions.get_session_user(token) is None


def test_profile_round_trip(db, uid):
    db.profiles.save_candidate_profile(uid, {"personal_info": {"full_name": "IT User", "city": "Bandung"}})
    loaded = db.profiles.get_candidate_profile(uid)
    assert loaded["city"] == "Bandung"
    assert loaded["full_name"] == "IT User"
    assert loaded["personal_info_extra"]["city"] == "Bandung"


def test_application_lifecycle_and_isolation(db, uid):
    db.applications.record_application("it-1", "Jobstreet", "Staff", "PT X", "Jakarta", "https://x.id/1", user_id=uid)
    assert db.applications.has_applied_job(user_id=uid, job_id="it-1")
    assert db.applications.has_applied_job(user_id="someone_else", job_id="it-1") is None
    assert db.applications.get_application_by_job_id("it-1", uid)["title"] == "Staff"
    assert db.applications.get_application_counts(uid)["platform_counts"] == {"JobStreet": 1}  # platform name is normalised on save
    assert db.applications.get_today_applied_count(user_id=uid) == 1
    assert db.applications.get_today_applied_by_platform(uid) == {"jobstreet": 1}
    assert db.applications.update_application_status("it-1", "INTERVIEW", user_id=uid) is True
    assert db.applications.get_application_by_job_id("it-1", uid)["status"] == "INTERVIEW"
    assert db.applications.delete_application("it-1", user_id=uid) is True
    assert db.applications.get_application_by_job_id("it-1", uid) is None


def test_today_applied_by_platform_does_not_error_on_empty_user(db):
    assert db.applications.get_today_applied_by_platform("usr_nobody_here") == {}


def test_qa_bank_crud_and_scoping(db, uid):
    qa_id = db.qa.add_qa("Gaji harapan?", "Rp 8 juta", user_id=uid)
    rows = db.qa.get_qa_list(user_id=uid)
    assert [r["id"] for r in rows] == [qa_id]
    assert db.qa.update_qa(qa_id, "Gaji harapan?", "Rp 9 juta", user_id=uid) is True
    assert db.qa.get_qa_list(user_id=uid)[0]["answer"] == "Rp 9 juta"
    assert db.qa.delete_qa(qa_id, user_id="someone_else") is False
    assert db.qa.delete_qa(qa_id, user_id=uid) is True


def test_activity_log_and_bot_log_clearing(db, uid):
    db.activity.log_activity("bot", "STEP", "hello", user_id=uid)
    db.activity.log_activity("user", "NOTE", "keep me", user_id=uid)
    db.activity.clear_bot_logs(uid)
    sources = {r["source"] for r in db.activity.get_recent_logs(user_id=uid)}
    assert sources == {"user"}


def test_app_settings_round_trip(db):
    key = f"it_{datetime.now().timestamp()}"
    assert db.app_settings.get_setting(key, "fallback") == "fallback"
    db.app_settings.set_setting(key, "value")
    assert db.app_settings.get_setting(key) == "value"


def test_payment_create_get_and_reject(db, uid):
    inv = f"INV-IT-{uid[-6:]}"
    db.payments.create_payment(inv, uid, "IT User", f"{uid}@karivio.test", "Gold", 49000, 123, 49123)
    assert db.payments.get_payment(inv)["status"].upper() == "PENDING"
    assert any(p["invoice_no"] == inv for p in db.payments.get_payments(user_id=uid))
    assert db.payments.reject_payment(inv, "no proof", datetime.now().isoformat()) is True
    assert db.payments.get_payment(inv)["status"] == "REJECTED"
    assert db.payments.reject_payment("INV-MISSING", "n", "2026-01-01") is False


def test_referral_code_is_stable_per_user(db, uid):
    first = db.referrals.ensure_referral_code(uid, "IT User")
    assert first and db.referrals.ensure_referral_code(uid, "IT User") == first
    summary = db.referrals.get_referral_summary(uid, "IT User")
    assert summary["referral_code"] == first and summary["total_invited"] == 0


def test_generated_form_owner_is_recorded(db, uid):
    db.generated_forms.record_generated_form("in.xlsx", f"out_{uid}.xlsx", "/tmp/x", 3, ["a"], user_id=uid)
    assert db.generated_forms.get_form_owner(f"out_{uid}.xlsx") == uid


def test_deleting_account_removes_user_and_related_rows(db, uid):
    db.applications.record_application("it-del", "Jobstreet", "T", "C", "L", "https://x.id/2", user_id=uid)
    db.users.delete_user_account_and_data(uid)
    assert db.users.get_user_by_id(uid) is None
    assert db.applications.get_application_by_job_id("it-del", uid) is None
