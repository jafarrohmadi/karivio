import pytest

from services.career_guard import CareerDomainError, validate_career_domain


def test_hr_message_is_accepted():
    validate_career_domain("Undangan interview posisi Staff Admin hari Senin")


@pytest.mark.parametrize("text", [
    "buatkan kode python untuk sorting",
    "tulis puisi tentang hujan",
    "resep masakan rendang",
])
def test_offtopic_requests_are_rejected_even_for_short_screening(text):
    with pytest.raises(CareerDomainError):
        validate_career_domain(text, allow_short_screening=True)


def test_text_without_career_signal_is_rejected_by_default():
    with pytest.raises(CareerDomainError):
        validate_career_domain("halo apa kabar")


def test_short_screening_skips_the_career_signal_check():
    validate_career_domain("halo apa kabar", allow_short_screening=True)


def test_error_is_a_value_error_so_callers_can_catch_it_generically():
    assert issubclass(CareerDomainError, ValueError)
