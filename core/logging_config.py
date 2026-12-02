"""
core/logging_config.py
One place that configures logging for the whole process.

* Level comes from LOG_LEVEL (default INFO).
* A redaction filter masks secrets that can leak into messages: API keys, password-reset and session
  tokens, bearer tokens and passwords in query strings. It is attached to the handler, so it also covers
  third-party loggers and exception tracebacks.
"""
import logging
import re
import sys
from typing import List, Tuple

_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"AIza[0-9A-Za-z_\-]{20,}"), "AIza***"),
    (re.compile(r"\bsk-[0-9A-Za-z_\-]{20,}"), "sk-***"),
    (re.compile(r"(?i)(bearer\s+)[0-9A-Za-z_\-\.=]{12,}"), r"\1***"),
    (re.compile(r"(?i)\b(token|key|api_key|apikey|password|passwd|secret|vault_key|pin)=([^&\s\"']+)"), r"\1=***"),
    (re.compile(r"(?i)(karivio_session=)[0-9a-f]{16,}"), r"\1***"),
]


def redact(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:
            return True
        record.msg, record.args = redact(message), None
        if record.exc_info:
            record.exc_text = redact(logging.Formatter().formatException(record.exc_info))
            record.exc_info = None
        return True


def configure_logging(level: str = "INFO") -> None:
    """Idempotent: calling it again only updates the level."""
    root = logging.getLogger()
    root.setLevel(getattr(logging, str(level).upper(), logging.INFO))
    # The application only reads the schema version; Alembic's per-call INFO lines are noise here.
    # `make migrate` configures its own logging from alembic.ini and still shows them.
    logging.getLogger("alembic").setLevel(logging.WARNING)
    if any(getattr(h, "_karivio", False) for h in root.handlers):
        return
    handler = logging.StreamHandler(sys.stderr)
    handler._karivio = True  # type: ignore[attr-defined]
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    handler.addFilter(RedactingFilter())
    root.addHandler(handler)
