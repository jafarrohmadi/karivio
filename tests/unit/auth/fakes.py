"""In-memory fakes for the authentication ports."""
from dataclasses import replace
from datetime import datetime

from domain.entities.user import User
from domain.exceptions import RateLimitedError


class FakeHasher:
    """Deterministic stand-in: 'h(<password>)'."""

    def hash(self, password):
        return f"h({password})"

    def verify(self, password, hashed):
        return hashed == f"h({password})"


class FakeUsers:
    def __init__(self, users=()):
        self.by_email = {u.email: u for u in users}
        self.logins, self.deleted, self.fail_create_with = [], [], None

    def get_by_email(self, email):
        return self.by_email.get(email)

    def create(self, user_id, email, full_name, password_hash, whatsapp, tier):
        if self.fail_create_with:
            raise self.fail_create_with
        user = User(id=user_id, email=email, full_name=full_name, password_hash=password_hash, whatsapp=whatsapp, tier=tier)
        self.by_email[email] = user
        return user

    def touch_last_login(self, user_id):
        self.logins.append(user_id)

    def delete_account(self, user_id):
        self.deleted.append(user_id)


class FakeSessions:
    def __init__(self, reset_owner=None):
        self.sessions, self.deleted, self.resets = {}, [], {}
        self.reset_owner = reset_owner

    def create(self, token, user_id, expires_at):
        self.sessions[token] = (user_id, expires_at)

    def delete(self, token):
        self.deleted.append(token)

    def create_password_reset(self, token, user_id, expires_at):
        self.resets[token] = (user_id, expires_at)

    def consume_password_reset(self, token, new_password_hash):
        if self.reset_owner and token == "t" * 24:
            self.resets["consumed"] = new_password_hash
            return self.reset_owner
        return None


class FakeThrottle:
    def __init__(self, blocked=()):
        self.blocked, self.failures, self.resets = set(blocked), [], []

    def check(self, key):
        if key in self.blocked:
            raise RateLimitedError("Terlalu banyak percobaan login gagal.")

    def record_failure(self, key):
        self.failures.append(key)

    def reset(self, key):
        self.resets.append(key)


class FakeActivity:
    def __init__(self):
        self.events = []

    def record(self, source, event_type, message, user_id="usr_demo"):
        self.events.append((source, event_type, message, user_id))


class FakeProfiles:
    def __init__(self):
        self.initialized = []

    def initialize(self, user):
        self.initialized.append(user.id)


class FakeStarters:
    def __init__(self):
        self.added = []

    def add(self, user_id, category, question, answer):
        self.added.append((user_id, category, question))


class FakeReferrals:
    def __init__(self, valid_codes=()):
        self.valid, self.applied = set(valid_codes), []

    def ensure_code(self, user_id, full_name):
        return f"REF-{user_id[-4:]}"

    def apply_signup(self, user_id, full_name, code):
        self.applied.append((user_id, code))
        return code in self.valid

    def summary(self, user_id, full_name):
        return {"referral_code": "X", "total_invited": 0}


class FakeSender:
    def __init__(self, ok=True):
        self.ok, self.sent = ok, []

    def send(self, to_email, reset_url):
        self.sent.append((to_email, reset_url))
        return self.ok


FIXED_NOW = datetime(2030, 1, 1, 12, 0, 0)


def make_user(email="budi@x.id", password="secret1", **kw):
    base = User(id="usr_1", email=email, full_name="Budi", password_hash=f"h({password})", tier="UNPAID")
    return replace(base, **kw)
