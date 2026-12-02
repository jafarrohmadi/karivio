import re

from domain.auth import TRIAL_CLAIM_TOMBSTONE, anonymous_reference, phone_claim_key


def test_anonymous_reference_is_stable_short_and_not_the_id():
    ref = anonymous_reference("usr_1796193997363")
    assert ref == anonymous_reference("usr_1796193997363") and len(ref) == 12 and re.fullmatch(r"[0-9a-f]{12}", ref)
    assert "1796193997363" not in ref and ref != anonymous_reference("usr_1796193997364")


def test_phone_claim_key_hides_the_number_and_depends_on_the_salt():
    key = phone_claim_key("6281234567890", "salt-a")
    assert key.startswith("wa:") and len(key) == 3 + 64 and "81234567890" not in key
    assert key == phone_claim_key("6281234567890", "salt-a")
    assert key != phone_claim_key("6281234567890", "salt-b") and key != phone_claim_key("6281234567891", "salt-a")


def test_tombstone_is_not_a_plausible_user_id():
    assert not TRIAL_CLAIM_TOMBSTONE.startswith("usr_")
