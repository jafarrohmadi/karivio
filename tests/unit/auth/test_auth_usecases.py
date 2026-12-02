import pytest

from application.usecases.auth.account import DeleteAccount, RevokeSessions
from domain.auth import anonymous_reference
from application.usecases.auth.login import Login, LoginCommand
from application.usecases.auth.password_reset import RequestPasswordReset, ResetPassword
from application.usecases.auth.onboarding import OnboardNewAccount
from application.usecases.auth.register import Register, RegisterCommand
from application.usecases.auth.session_issuer import SessionIssuer
from domain.entities.user import User
from domain.exceptions import (
    EmailAlreadyRegisteredError,
    InvalidCredentialsError,
    InvalidEmailError,
    InvalidResetTokenError,
    MissingCredentialsError,
    MissingFieldsError,
    RateLimitedError,
    RegistrationFailedError,
    WeakPasswordError,
    WrongPasswordError,
)
from tests.unit.auth.fakes import (
    FIXED_NOW,
    FakeActivity,
    FakeHasher,
    FakeProfiles,
    FakeReferrals,
    FakeSender,
    FakeSessions,
    FakeStarters,
    FakeThrottle,
    FakeUsers,
    make_user,
)


# ---- login -------------------------------------------------------------------------------------

def make_login(users=None, throttle=None):
    users = users or FakeUsers([make_user()])
    parts = dict(users=users, sessions=FakeSessions(), throttle=throttle or FakeThrottle(), activity=FakeActivity())
    uc = Login(parts["users"], FakeHasher(), parts["throttle"], SessionIssuer(parts["sessions"], lambda: "tok123", lambda: FIXED_NOW),
               parts["activity"])
    return uc, parts


def test_login_success_opens_a_30_day_session_and_clears_the_failure_counters():
    uc, p = make_login()
    res = uc.execute(LoginCommand(" Budi@X.id ", "secret1", "1.2.3.4"))
    assert res.token == "tok123" and res.user.id == "usr_1"
    assert p["sessions"].sessions["tok123"] == ("usr_1", "2030-01-31T12:00:00")
    assert p["users"].logins == ["usr_1"]
    assert p["throttle"].resets == ["1.2.3.4:budi@x.id", "1.2.3.4"]
    assert p["activity"].events[0][1:] == ("LOGIN_SUCCESS", "User Budi (budi@x.id) berhasil masuk.", "usr_1")


@pytest.mark.parametrize("email,password", [("", "x"), ("a@b.id", ""), ("   ", "x")])
def test_login_requires_both_fields_before_touching_the_throttle(email, password):
    uc, p = make_login()
    with pytest.raises(MissingCredentialsError):
        uc.execute(LoginCommand(email, password, "ip"))
    assert p["throttle"].failures == [] and p["throttle"].resets == []


@pytest.mark.parametrize("email,password", [("nobody@x.id", "secret1"), ("budi@x.id", "wrong-password")])
def test_unknown_email_and_wrong_password_look_identical_and_count_as_failures(email, password):
    uc, p = make_login()
    with pytest.raises(InvalidCredentialsError, match="Email atau kata sandi tidak sesuai"):
        uc.execute(LoginCommand(email, password, "ip"))
    assert p["throttle"].failures == [f"ip:{email}", "ip"]
    assert p["sessions"].sessions == {} and p["users"].logins == []


def test_login_is_blocked_when_the_ip_is_throttled_even_with_correct_credentials():
    uc, p = make_login(throttle=FakeThrottle(blocked={"ip"}))
    with pytest.raises(RateLimitedError):
        uc.execute(LoginCommand("budi@x.id", "secret1", "ip"))
    assert p["sessions"].sessions == {}


def test_failed_attempts_are_not_counted_when_the_password_is_right():
    uc, p = make_login()
    uc.execute(LoginCommand("budi@x.id", "secret1", "ip"))
    assert p["throttle"].failures == []


# ---- register ----------------------------------------------------------------------------------

def make_register(users=None, referrals=None):
    parts = dict(users=users or FakeUsers(), sessions=FakeSessions(), profiles=FakeProfiles(), starters=FakeStarters(),
                 referrals=referrals or FakeReferrals(), activity=FakeActivity())
    uc = Register(parts["users"], FakeHasher(), OnboardNewAccount(parts["profiles"], parts["starters"], parts["referrals"]),
                  SessionIssuer(parts["sessions"], lambda: "tok_new", lambda: FIXED_NOW), parts["activity"],
                  new_user_id=lambda: "usr_new1")
    return uc, parts


def reg(**kw):
    base = dict(email="New@X.id ", full_name=" Siti ", whatsapp=" 0812 ", password="secret1")
    return RegisterCommand(**{**base, **kw})


def test_register_creates_an_unpaid_account_with_starter_data_and_a_session():
    uc, p = make_register()
    res = uc.execute(reg())
    assert (res.user.email, res.user.full_name, res.user.whatsapp, res.user.tier) == ("new@x.id", "Siti", "0812", "UNPAID")
    assert p["users"].by_email["new@x.id"].password_hash == "h(secret1)"
    assert p["profiles"].initialized == ["usr_new1"]
    assert [a[1] for a in p["starters"].added] == ["Gaji", "Umum"]
    assert res.user.referral_code == "REF-new1"
    assert p["sessions"].sessions["tok_new"] == ("usr_new1", "2030-01-31T12:00:00")
    assert p["activity"].events[0][1] == "REGISTER_SUCCESS" and p["activity"].events[0][3] == "usr_new1"


def test_register_response_can_never_expose_the_password_hash():
    uc, _ = make_register()
    res = uc.execute(reg())
    assert res.user.password_hash                      # the entity holds it internally
    assert "password_hash" not in res.user.to_public_dict()


@pytest.mark.parametrize("kw,error", [
    (dict(email=""), MissingFieldsError), (dict(full_name="  "), MissingFieldsError), (dict(password=""), MissingFieldsError),
    (dict(password="12345"), WeakPasswordError),
])
def test_register_validation(kw, error):
    uc, p = make_register()
    with pytest.raises(error):
        uc.execute(reg(**kw))
    assert p["users"].by_email == {}


def test_register_rejects_an_existing_email_case_insensitively():
    uc, _ = make_register(users=FakeUsers([make_user(email="new@x.id")]))
    with pytest.raises(EmailAlreadyRegisteredError):
        uc.execute(reg())


def test_unique_violation_during_insert_is_reported_as_duplicate():
    users = FakeUsers()
    users.fail_create_with = Exception('duplicate key value violates unique constraint "users_email_key"')
    uc, _ = make_register(users=users)
    with pytest.raises(EmailAlreadyRegisteredError):
        uc.execute(reg())


def test_unexpected_database_error_never_leaks_internal_details():
    users = FakeUsers()
    users.fail_create_with = Exception("connection to 10.0.0.5 refused: password=hunter2")
    uc, p = make_register(users=users)
    with pytest.raises(RegistrationFailedError) as err:
        uc.execute(reg())
    assert "hunter2" not in err.value.message and "10.0.0.5" not in err.value.message
    assert p["sessions"].sessions == {}


def test_referral_code_is_upper_cased_and_applied_only_when_given():
    uc, p = make_register(referrals=FakeReferrals(valid_codes={"ABC123"}))
    uc.execute(reg(referral_code=" abc123 "))
    assert p["referrals"].applied == [("usr_new1", "ABC123")]
    uc2, p2 = make_register()
    uc2.execute(reg())
    assert p2["referrals"].applied == []


def test_an_invalid_referral_code_does_not_block_registration():
    uc, p = make_register(referrals=FakeReferrals())
    assert uc.execute(reg(referral_code="BOGUS")).token == "tok_new"


# ---- account -----------------------------------------------------------------------------------

def test_delete_account_requires_the_correct_password():
    users, activity = FakeUsers(), FakeActivity()
    uc = DeleteAccount(users, FakeHasher(), activity)
    with pytest.raises(WrongPasswordError):
        uc.execute(make_user(), "nope")
    assert users.deleted == [] and activity.events == []


def test_delete_account_removes_data_and_logs_without_a_user_id():
    users, activity = FakeUsers(), FakeActivity()
    DeleteAccount(users, FakeHasher(), activity).execute(make_user(), "secret1")
    assert users.deleted == ["usr_1"]
    assert activity.events[0][1] == "ACCOUNT_DELETED" and activity.events[0][3] == "usr_demo"
    message = activity.events[0][2]
    assert "budi@x.id" not in message and "usr_1" not in message and "Budi" not in message   # no personal data in the audit trail
    assert anonymous_reference("usr_1") in message


def test_revoke_sessions_ignores_empty_and_duplicate_tokens():
    sessions = FakeSessions()
    RevokeSessions(sessions).execute(["a", None, "", "a", "b"])
    assert sorted(sessions.deleted) == ["a", "b"]


# ---- password reset ----------------------------------------------------------------------------

def make_reset(users=None, sender=None):
    parts = dict(users=users or FakeUsers([make_user()]), sessions=FakeSessions(), sender=sender or FakeSender())
    return RequestPasswordReset(parts["users"], parts["sessions"], parts["sender"], lambda: "rst_token", lambda: FIXED_NOW), parts


def test_reset_request_for_a_known_email_stores_a_30_minute_token_and_emails_the_link():
    uc, p = make_reset()
    res = uc.execute("Budi@x.id", "https://karivio.id/")
    assert res.reset_url == "https://karivio.id/reset-password?token=rst_token" and res.email_sent is True
    assert p["sessions"].resets["rst_token"] == ("usr_1", "2030-01-01T12:30:00")
    assert p["sender"].sent == [("budi@x.id", res.reset_url)]


def test_reset_request_for_an_unknown_email_reveals_nothing_and_sends_nothing():
    uc, p = make_reset()
    res = uc.execute("nobody@x.id", "https://karivio.id")
    assert (res.reset_url, res.email_sent) == (None, False)
    assert p["sessions"].resets == {} and p["sender"].sent == []


@pytest.mark.parametrize("email", ["", "no-at-sign"])
def test_reset_request_validates_the_email(email):
    uc, _ = make_reset()
    with pytest.raises(InvalidEmailError):
        uc.execute(email, "https://karivio.id")


def test_reset_request_reports_a_failed_send_but_keeps_the_token():
    uc, p = make_reset(sender=FakeSender(ok=False))
    res = uc.execute("budi@x.id", "https://karivio.id")
    assert res.email_sent is False and res.reset_url and "rst_token" in p["sessions"].resets


def test_reset_password_with_a_valid_token_changes_the_hash_and_returns_the_user():
    sessions = FakeSessions(reset_owner="usr_1")
    assert ResetPassword(sessions, FakeHasher()).execute("t" * 24, "newsecret") == "usr_1"
    assert sessions.resets["consumed"] == "h(newsecret)"


@pytest.mark.parametrize("token", ["", "short", "x" * 19])
def test_reset_password_rejects_short_tokens(token):
    with pytest.raises(InvalidResetTokenError, match="tidak valid"):
        ResetPassword(FakeSessions(), FakeHasher()).execute(token, "newsecret")


def test_reset_password_rejects_weak_passwords_before_consuming_the_token():
    sessions = FakeSessions(reset_owner="usr_1")
    with pytest.raises(WeakPasswordError):
        ResetPassword(sessions, FakeHasher()).execute("t" * 24, "12345")
    assert "consumed" not in sessions.resets


def test_reset_password_rejects_used_or_expired_tokens():
    with pytest.raises(InvalidResetTokenError, match="kedaluwarsa"):
        ResetPassword(FakeSessions(reset_owner=None), FakeHasher()).execute("t" * 24, "newsecret")


# ---- entity ------------------------------------------------------------------------------------

def test_user_entity_ignores_unknown_columns_and_hides_the_hash_publicly():
    user = User.from_row({"id": "u", "email": "e", "full_name": "n", "password_hash": "H", "extra_column": 1})
    assert user.password_hash == "H" and "password_hash" not in user.to_public_dict()
    assert user.to_dict()["password_hash"] == "H"
