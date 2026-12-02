"""
domain/vault.py
Zero-knowledge vault rules (UU PDP No. 27/2022): which profile fields are personal data and what a
valid PIN looks like. Pure; encryption itself is an infrastructure concern.
"""
from domain.exceptions import ValidationFailedError

SENSITIVE_PI_KEYS = (
    "ktp_number", "nik", "phone", "email", "whatsapp",
    "address", "ktp_address", "birth_date", "birth_place",
    "blood_type", "driving_license", "sim", "npwp",
    "bank_account", "emergency_contact",
)
MIN_PIN_LENGTH = 4


def validate_pin(raw: str) -> str:
    pin = (raw or "").strip()
    if len(pin) < MIN_PIN_LENGTH:
        raise ValidationFailedError("Kode Keamanan / PIN minimal 4 karakter.")
    return pin
