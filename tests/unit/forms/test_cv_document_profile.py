"""A CV is rendered from decrypted personal data, never from the vault ciphertext in the stored row."""
import pytest

from application.usecases.forms.cv import document_profile
from domain.exceptions import VaultLockedError

CIPHER = "ENCv1$abc==$def=="


class FakeProfiles:
    def __init__(self, stored, vaulted):
        self._stored, self._vaulted = stored, vaulted

    def stored(self, user):
        return dict(self._stored)

    def vaulted(self, user, vault_key):
        return self._vaulted

    def save(self, profile, user):
        raise AssertionError("not expected")


USER = {"id": "usr_x"}
STORED = {"full_name": "Nadia Putri", "email": CIPHER, "phone": CIPHER, "skills": ["SQL"], "certifications": ["GDA"]}
OPEN = {"personal_info": {"full_name": "Nadia Putri", "email": "nadia@example.com", "phone": "+62 812"},
        "experiences": [{"title": "Data Analyst"}], "vault_security": {"enabled": True, "locked": False}}
LOCKED = {"personal_info": {"full_name": "Nadia Putri", "email": "•••", "phone": "•••"},
          "vault_security": {"enabled": True, "locked": True}}


def test_open_vault_replaces_ciphertext_and_keeps_other_fields():
    prof = document_profile(FakeProfiles(STORED, OPEN), USER, "1234", "x", require_unlocked=True)
    assert prof["personal_info"]["email"] == "nadia@example.com"
    assert prof["email"] == "" and prof["phone"] == ""
    assert prof["certifications"] == ["GDA"] and prof["skills"] == ["SQL"]
    assert prof["experiences"] == [{"title": "Data Analyst"}]
    assert CIPHER not in repr(prof)


def test_locked_vault_refuses_a_pdf():
    with pytest.raises(VaultLockedError):
        document_profile(FakeProfiles(STORED, LOCKED), USER, None, "membuat PDF CV", require_unlocked=True)


def test_locked_vault_preview_is_masked_not_ciphertext():
    prof = document_profile(FakeProfiles(STORED, LOCKED), USER, None, "x", require_unlocked=False)
    assert prof["personal_info"]["email"] == "•••"
    assert CIPHER not in repr(prof)


def test_profile_without_a_vault_is_used_as_stored():
    plain = {"full_name": "A", "email": "a@example.com"}
    prof = document_profile(FakeProfiles(plain, {"vault_security": {"enabled": False, "locked": True}}), USER, None, "x", True)
    assert prof == plain


@pytest.mark.parametrize("raw,text", [
    ("Wanita", "Perempuan"), ("Perempuan", "Perempuan"), ("female", "Perempuan"), ("P", "Perempuan"),
    ("Pria", "Laki-laki"), ("Laki-laki", "Laki-laki"), ("male", "Laki-laki"), ("L", "Laki-laki"),
    ("", ""),
])
def test_excel_gender_reading(raw, text):
    from core.excel_filler import _Applicant
    a = _Applicant({"personal_info": {"full_name": "Nadia Putri", "gender": raw}}, "id", 200)
    assert a.gender_text == text
    assert a.gender_known is bool(text)
