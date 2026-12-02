import logging

import pytest

from core.logging_config import RedactingFilter, configure_logging, redact
from infrastructure.adapters.auth import SmtpResetLinkSender

GEMINI_KEY = "AIza" + "B" * 35
TOKEN = "a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2"


@pytest.mark.parametrize("text,secret", [
    (f"GET https://api.example.com/v1?key={GEMINI_KEY}&x=1", GEMINI_KEY),
    (f"failed with key {GEMINI_KEY}", GEMINI_KEY),
    (f"Authorization: Bearer {TOKEN}", TOKEN),
    (f"/reset-password?token={TOKEN}", TOKEN),
    ("login?email=a@b.id&password=hunter2secret", "hunter2secret"),
    ("sk-" + "x" * 30, "x" * 30),
    (f"Cookie: karivio_session={TOKEN}", TOKEN),
    ("vault_key=1234&other=1", "1234"),
])
def test_secrets_are_masked(text, secret):
    assert secret not in redact(text)


def test_ordinary_text_is_left_alone():
    assert redact("User 42 logged in from 10.0.0.1") == "User 42 logged in from 10.0.0.1"


def _record(msg, args=(), exc_info=None):
    return logging.LogRecord("t", logging.WARNING, __file__, 1, msg, args, exc_info)


def test_filter_masks_formatted_messages_and_tracebacks():
    record = _record("Gemini error (%s): %s", ("m1", f"https://x?key={GEMINI_KEY}"))
    RedactingFilter().filter(record)
    assert GEMINI_KEY not in record.getMessage() and "***" in record.getMessage()
    try:
        raise RuntimeError(f"boom token={TOKEN}")
    except RuntimeError:
        import sys
        traceback_record = _record("failed", exc_info=sys.exc_info())
    RedactingFilter().filter(traceback_record)
    assert TOKEN not in traceback_record.exc_text and traceback_record.exc_info is None


def test_configure_logging_is_idempotent_and_sets_the_level():
    root = logging.getLogger()
    before = len([h for h in root.handlers if getattr(h, "_karivio", False)])
    configure_logging("DEBUG")
    configure_logging("warning")
    ours = [h for h in root.handlers if getattr(h, "_karivio", False)]
    assert len(ours) == max(1, before) and root.level == logging.WARNING
    assert any(isinstance(f, RedactingFilter) for f in ours[0].filters)
    configure_logging("INFO")
    configure_logging("not-a-level")                       # falls back to INFO instead of crashing
    assert root.level == logging.INFO


def test_the_password_reset_link_is_never_written_to_the_logs(monkeypatch, caplog):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    url = f"https://karivio.id/reset-password?token={TOKEN}"
    with caplog.at_level(logging.DEBUG):
        assert SmtpResetLinkSender().send("budi@example.com", url) is False
    logged = " ".join(r.getMessage() for r in caplog.records)
    assert TOKEN not in logged and "budi@example.com" not in logged and "reset-password" not in logged
