import pytest

from domain.career_guard import validate_career_domain
from domain.exceptions import DomainError, OffTopicRequestError


def test_hr_message_is_accepted():
    validate_career_domain("Undangan interview posisi Staff Admin hari Senin")


@pytest.mark.parametrize("text", [
    "buatkan kode python untuk sorting",
    "tulis puisi tentang hujan",
    "resep masakan rendang",
])
def test_offtopic_requests_are_rejected_even_for_short_screening(text):
    with pytest.raises(OffTopicRequestError):
        validate_career_domain(text, allow_short_screening=True)


def test_text_without_career_signal_is_rejected_by_default():
    with pytest.raises(OffTopicRequestError):
        validate_career_domain("halo apa kabar")


def test_short_screening_skips_the_career_signal_check():
    validate_career_domain("halo apa kabar", allow_short_screening=True)


def test_error_is_a_domain_error_so_controllers_map_it_to_a_status_code():
    assert issubclass(OffTopicRequestError, DomainError)
