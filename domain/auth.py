"""
domain/auth.py
Account rules: input normalisation, password policy and token/session lifetimes.
"""
import hashlib

from domain.exceptions import InvalidEmailError, MissingFieldsError, WeakPasswordError

MIN_PASSWORD_LENGTH = 6
MIN_RESET_TOKEN_LENGTH = 20
SESSION_LIFETIME_DAYS = 30
RESET_TOKEN_LIFETIME_MINUTES = 30

# Q&A bank entries every new account starts with: (category, question, answer)
STARTER_ANSWERS = (
    ("Gaji", "Berapa ekspektasi gaji Anda?", "Sesuai dengan standar industri dan kualifikasi peran ini."),
    ("Umum", "Kapan Anda bisa mulai bergabung?", "Dapat bergabung segera (immediate) atau 1 bulan pemberitahuan."),
)


def normalize_email(raw: str) -> str:
    return (raw or "").strip().lower()


def validate_registration(email: str, full_name: str, password: str) -> None:
    if not email or not full_name or not password:
        raise MissingFieldsError("Semua bidang formulir wajib diisi.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise WeakPasswordError("Kata sandi minimal 6 karakter.")


def validate_reset_email(email: str) -> None:
    if not email or "@" not in email:
        raise InvalidEmailError("Masukkan alamat email yang valid.")


TRIAL_CLAIM_TOMBSTONE = "deleted"


def anonymous_reference(user_id: str) -> str:
    """Stable, non-reversible tag for an account, safe to keep in an audit log after the account is erased."""
    return hashlib.sha256((user_id or "").encode("utf-8")).hexdigest()[:12]


def phone_claim_key(normalized_phone: str, salt: str) -> str:
    """Trial-lock key for a phone number. Only a salted hash is stored, never the number itself."""
    return "wa:" + hashlib.sha256(f"{salt}{normalized_phone}".encode("utf-8")).hexdigest()
