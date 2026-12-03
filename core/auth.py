#!/usr/bin/env python3
"""
core/auth.py
Karivio — Authentication, Session & UU PDP Vault Encryption Layer.
Uses PBKDF2-HMAC-SHA256 hashing and authenticated stream encryption.
"""

import base64
import hashlib
import hmac
import secrets
from datetime import datetime
from typing import Optional

def hash_password(password: str) -> str:
    """Hash password with PBKDF2-HMAC-SHA256 and a random 16-byte salt (>= 600,000 iterations)."""
    salt = secrets.token_bytes(16)
    iterations = 600_000
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${derived.hex()}"

def verify_password(password: str, hashed: str) -> bool:
    """Verify password=<REDACTED_PASSWORD> stored PBKDF2-HMAC-SHA256 hash."""
    try:
        parts = hashed.split("$")
        if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
            return False
        iterations = int(parts[1])
        salt = bytes.fromhex(parts[2])
        expected_derived = bytes.fromhex(parts[3])
        actual_derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return secrets.compare_digest(expected_derived, actual_derived)
    except Exception:
        return False

def generate_session_token() -> str:
    """Generate a secure 64-character hex session token."""
    return secrets.token_hex(32)

def generate_invoice_no() -> str:
    """Invoice reference such as INV-20261109-A1B2C3D4. The old 4-digit suffix had only 9000 values a day, so a
    busy day would eventually repeat one and fail the insert; 8 random hex digits make that practically impossible."""
    ts = datetime.now().strftime("%Y%m%d")
    return f"INV-{ts}-{secrets.token_hex(4).upper()}"

def calculate_unique_code() -> int:
    """Generate 3-digit unique transfer code (100 - 999) for manual bank/QRIS reconciliation."""
    return secrets.randbelow(899) + 101


# ======================================================================
# UU PDP No. 27/2022: User-Controlled Vault Encryption & Decode Layer
# ======================================================================

VAULT_PREFIX = "ENCv1$"

def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < length:
        block = hmac.new(enc_key, nonce + counter.to_bytes(4, "big"), hashlib.sha256).digest()
        out.extend(block)
        counter += 1
    return bytes(out[:length])

def encrypt_vault_payload(plaintext: str, passkey: str) -> str:
    """
    Mengenkripsi string data sensitif dengan kunci yang diturunkan dari Kode Keamanan (PIN/Passphrase) user:
    - Key Derivation: PBKDF2-HMAC-SHA256 (120.000 iterasi, 16-byte random salt) -> 64-byte key (32B enc + 32B MAC)
    - Authenticated Stream Cipher + HMAC-SHA256 integrity tag (Encrypt-then-MAC).
    """
    if not plaintext or not passkey:
        return plaintext
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", passkey.encode("utf-8"), salt, 120_000, dklen=64)
    enc_key, mac_key = dk[:32], dk[32:]
    pt_bytes = plaintext.encode("utf-8")
    ks = _keystream(enc_key, nonce, len(pt_bytes))
    ct_bytes = bytes(a ^ b for a, b in zip(pt_bytes, ks))
    tag = hmac.new(mac_key, salt + nonce + ct_bytes, hashlib.sha256).digest()
    return (
        f"{VAULT_PREFIX}{base64.urlsafe_b64encode(salt).decode()}$"
        f"{base64.urlsafe_b64encode(nonce).decode()}$"
        f"{base64.urlsafe_b64encode(ct_bytes).decode()}$"
        f"{base64.urlsafe_b64encode(tag).decode()}"
    )

def decrypt_vault_payload(token: str, passkey: str) -> Optional[str]:
    """
    Mendekripsi (decode) ciphertext ENCv1$ menggunakan Kode Keamanan (PIN/Passphrase) user.
    Mengembalikan None apabila Kode Keamanan salah atau integritas HMAC gagal.
    """
    if not token or not isinstance(token, str):
        return token
    if not token.startswith(VAULT_PREFIX):
        return token
    if not passkey:
        return None
    try:
        raw = token[len(VAULT_PREFIX):]
        s_b64, n_b64, ct_b64, t_b64 = raw.split("$")
        salt = base64.urlsafe_b64decode(s_b64.encode())
        nonce = base64.urlsafe_b64decode(n_b64.encode())
        ct_bytes = base64.urlsafe_b64decode(ct_b64.encode())
        expected_tag = base64.urlsafe_b64decode(t_b64.encode())
        dk = hashlib.pbkdf2_hmac("sha256", passkey.encode("utf-8"), salt, 120_000, dklen=64)
        enc_key, mac_key = dk[:32], dk[32:]
        actual_tag = hmac.new(mac_key, salt + nonce + ct_bytes, hashlib.sha256).digest()
        if not secrets.compare_digest(expected_tag, actual_tag):
            return None
        ks = _keystream(enc_key, nonce, len(ct_bytes))
        pt_bytes = bytes(a ^ b for a, b in zip(ct_bytes, ks))
        return pt_bytes.decode("utf-8")
    except Exception:
        return None

def mask_sensitive_value(val: str, kind: str = "generic") -> str:
    """Menampilkan nilai tersensor ketika Brankas Data sedang dalam kondisi terkunci (Locked)."""
    s = str(val or "").strip()
    if not s:
        return "🔒 [Terkunci]"
    if kind == "ktp" and len(s) >= 6:
        return s[:4] + "••••••••••" + s[-2:]
    if kind == "phone" and len(s) >= 6:
        return s[:4] + "-••••-••" + s[-2:]
    return "🔒 [Terkunci — Masukkan Kode Keamanan untuk Decode]"

