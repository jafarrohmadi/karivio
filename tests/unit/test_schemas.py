import pytest
from pydantic import ValidationError

from schemas.admin import PaymentNotesRequest, UserTierRequest
from schemas.auth import LoginRequest, RegisterRequest, ResetPasswordRequest
from schemas.billing import CreatePaymentRequest
from schemas.bot import SafetyUpdateRequest, StartBotRequest
from schemas.forms import AutofillLinkRequest, CvExportRequest
from schemas.tracker import ApplicationCreateRequest, JobCheckRequest, StatusUpdateRequest


def test_empty_body_uses_defaults():
    assert LoginRequest().email == ""
    assert CreatePaymentRequest().plan_name == "Platinum"
    assert ApplicationCreateRequest().platform == "Jobstreet"


def test_null_text_fields_become_empty_strings():
    req = RegisterRequest(email=None, full_name=None, password=None)
    assert (req.email, req.full_name, req.password) == ("", "", "")


def test_unknown_fields_are_ignored():
    req = LoginRequest(email="a@b.id", password="x", junk=1)
    assert not hasattr(req, "junk")


def test_wrong_type_for_text_is_rejected():
    with pytest.raises(ValidationError):
        LoginRequest(email=123, password="x")


def test_scalar_fields_accept_numbers():
    assert JobCheckRequest(job_id=12345).job_id == "12345"
    assert JobCheckRequest(job_id=None).job_id == ""


def test_legacy_aliases_are_kept_as_separate_fields():
    assert RegisterRequest(name="Budi").name == "Budi"
    assert ResetPasswordRequest(password="secret1").password == "secret1"


def test_status_update_keeps_none_for_optional_fields():
    req = StatusUpdateRequest(status="INTERVIEW")
    assert req.notes is None and req.interview_date is None


def test_bot_numeric_and_boolean_coercion():
    req = StartBotRequest(max_applies="7", dry_run="false")
    assert req.max_applies == 7 and req.dry_run is False
    with pytest.raises(ValidationError):
        SafetyUpdateRequest(daily_quota="abc")
    assert SafetyUpdateRequest(daily_quota=None).daily_quota is None


def test_cv_export_requires_dict_for_tailored():
    assert CvExportRequest(template="executive").tailored is None
    with pytest.raises(ValidationError):
        CvExportRequest(tailored="not-a-dict")


def test_autofill_defaults_to_recording_in_crm():
    assert AutofillLinkRequest().record_to_crm is True


def test_admin_models_allow_missing_values():
    assert PaymentNotesRequest().notes is None
    assert UserTierRequest().tier is None
