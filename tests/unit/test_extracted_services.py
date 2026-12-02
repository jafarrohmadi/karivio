"""Focused tests for the collaborators extracted from Register, Login and ExportCvPdf."""
from datetime import datetime

import pytest

from application.usecases.auth.onboarding import OnboardNewAccount
from application.usecases.auth.session_issuer import SessionIssuer
from application.usecases.forms.pdf_publisher import PublishPdf
from domain.auth import STARTER_ANSWERS
from domain.entities.user import User
from domain.exceptions import ServiceFailureError
from tests.unit.auth.fakes import FakeProfiles, FakeReferrals, FakeSessions, FakeStarters

NOW = datetime(2030, 1, 1, 12, 0, 0)


# ---- SessionIssuer -----------------------------------------------------------------------------

def test_issue_stores_a_30_day_session_and_returns_its_token():
    sessions = FakeSessions()
    token = SessionIssuer(sessions, lambda: "tok-1", lambda: NOW).issue("usr_9")
    assert token == "tok-1" and sessions.sessions == {"tok-1": ("usr_9", "2030-01-31T12:00:00")}


def test_each_issue_creates_a_fresh_token():
    sessions, tokens = FakeSessions(), iter(["a", "b"])
    issuer = SessionIssuer(sessions, lambda: next(tokens), lambda: NOW)
    assert (issuer.issue("u"), issuer.issue("u")) == ("a", "b") and set(sessions.sessions) == {"a", "b"}


# ---- OnboardNewAccount -------------------------------------------------------------------------

USER = User(id="usr_abcd", email="s@x.id", full_name="Siti")


def make_onboarding(valid_codes=()):
    parts = dict(profiles=FakeProfiles(), starters=FakeStarters(), referrals=FakeReferrals(valid_codes))
    return OnboardNewAccount(parts["profiles"], parts["starters"], parts["referrals"]), parts


def test_onboarding_creates_profile_starter_answers_and_a_referral_code():
    uc, p = make_onboarding()
    user = uc.execute(USER)
    assert p["profiles"].initialized == ["usr_abcd"]
    assert [a[1] for a in p["starters"].added] == [c for c, _, _ in STARTER_ANSWERS]
    assert user.referral_code == "REF-abcd" and USER.referral_code is None       # the input is not mutated
    assert p["referrals"].applied == []


def test_an_invitation_code_is_normalised_and_credited():
    uc, p = make_onboarding(valid_codes={"FRIEND1"})
    uc.execute(USER, "  friend1 ")
    assert p["referrals"].applied == [("usr_abcd", "FRIEND1")]


@pytest.mark.parametrize("code", ["", "   ", None])
def test_blank_invitation_codes_are_ignored(code):
    uc, p = make_onboarding()
    uc.execute(USER, code)
    assert p["referrals"].applied == []


def test_an_unknown_invitation_code_does_not_fail_onboarding():
    uc, p = make_onboarding(valid_codes=set())
    assert uc.execute(USER, "NOPE").referral_code == "REF-abcd" and p["referrals"].applied == [("usr_abcd", "NOPE")]


# ---- PublishPdf --------------------------------------------------------------------------------

class Renderer:
    def __init__(self, fail=False):
        self.fail, self.calls = fail, []

    def render(self, html, path):
        if self.fail:
            raise RuntimeError("chromium missing at /opt/secret/path")
        self.calls.append((html, path))


class Files:
    def output_path(self, name):
        return f"/out/{name}"


class Forms:
    def __init__(self, fail=False):
        self.fail, self.records = fail, []

    def record(self, user_id, original, output, path, matched, details):
        if self.fail:
            raise RuntimeError("db down")
        self.records.append((user_id, original, output, path, matched, details))


def test_publish_renders_names_and_records_ownership():
    renderer, forms = Renderer(), Forms()
    pdf = PublishPdf(renderer, Files(), forms, now=lambda: NOW).execute("u1", "<html/>", "Budi S/antoso", "CV_ATS_modern.pdf")
    assert pdf.filename == "CV_ATS_Budi_S_antoso_20300101_120000.pdf" and pdf.path == f"/out/{pdf.filename}"
    assert renderer.calls == [("<html/>", pdf.path)]
    assert forms.records == [("u1", "CV_ATS_modern.pdf", pdf.filename, pdf.path, 0, [])]


def test_a_render_failure_is_reported_safely_and_nothing_is_recorded():
    forms = Forms()
    with pytest.raises(ServiceFailureError) as err:
        PublishPdf(Renderer(fail=True), Files(), forms, now=lambda: NOW).execute("u1", "<html/>", "Budi", "x.pdf")
    assert "/opt/secret" not in err.value.message and forms.records == []


def test_a_failed_ownership_record_still_returns_the_pdf():
    pdf = PublishPdf(Renderer(), Files(), Forms(fail=True), now=lambda: NOW).execute("u1", "<html/>", "", "x.pdf")
    assert pdf.filename == "CV_ATS_Kandidat_20300101_120000.pdf"
