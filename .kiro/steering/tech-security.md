# Karivio — Technical Architecture & Security Steering

## Core Stack
- **Backend**: Python 3 + FastAPI (`server.py` + HTTP handlers under `handlers/`) in a clean architecture: pure rules in `domain/`, use cases in `application/usecases/`, database and adapters in `infrastructure/`, wiring in `core/container.py`. ATS PDF is rendered with Playwright Chromium (HTML → PDF); the CV parser uses `pypdf` + stdlib `zipfile`/`xml`; the HR Excel filler uses `openpyxl` for `.xlsx` and its own pure-Python BIFF8 reader/patcher for legacy `.xls`.
- **Database**: PostgreSQL (18 locally, `postgres:16-alpine` in Docker) through `core/database.py` with connection pooling, Alembic migrations as the only source of the schema (`make migrate`), and indexed multi-tenant user isolation.
- **Browser Extensions**: Manifest V3 (`extension/`) targeting both Chrome and Firefox (`scripts/build_firefox_ext.py`) with Shadow DOM Floating Widget, Sidepanel Autopilot controller, and Light/Dark theme sync.
- **AI Engine**: Hybrid deterministic local engine + Google Gemini API (`core/ai_drafter.py`) using `X-goog-api-key` header and automatic model fallback (`gemini-flash-lite-latest` → `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite`; Flash-Lite is the default because it has the largest free-tier daily quota and the lowest paid price; the 2.5 models return 404 for new keys) and JSON response mode for structured extraction.

## Mandatory Security & Anti-Abuse Guardrails
1. **Zero Secret Leaks**: Never hardcode API keys, database passwords, or tokens in source code. Always load secrets from environment variables (`GEMINI_API_KEY`, `DATABASE_URL`) or gitignored `config.json`. Keep `config.example.json` clean.
2. **OWASP Compliance**:
   - Disable public `/docs` and `/openapi.json` in production (`404`).
   - Enforce PBKDF2-HMAC-SHA256 credential hashing (600,000 iterations), HTTP security headers, Anti-IDOR ownership checks (`403`), Anti-SSRF URL validation (`400`), and Anti-Price-Tampering server-side price catalog (`domain/billing.py`: `OFFICIAL_PRICES` plus an explicit `PLAN_TIERS` table, never substring guessing).
3. **UU PDP Zero-Knowledge Vault**: Sensitive PII (NIK, NPWP, Bank Account) is encrypted at rest using user-controlled vault passkeys.
4. **5-Layer Gemini AI Anti-Abuse Shield**:
   - Global call cap (`250` per rolling 24 h, `GEMINI_GLOBAL_DAILY_CAP`), per-user tier caps per rolling 24 h from `domain/entitlements.py` (`UNPAID: 0`, `TRIAL: 0`, `STANDAR: 10`, `PRO: 80`, `VIP: 150`, `ADMIN: 500`), a 15-minute SHA-256 prompt cache keyed per user, strict input/output token limits, a prompt-injection sanitizer (English and Indonesian patterns), and a career-domain relevance guard. Plans without AI fall back to the deterministic local engine.
5. **Anti-Multi-Account Free Trial (3 Layers)**:
   - One-time 7-day (10-day via referral, 3 apps/day) trial that requires a valid WhatsApp number and is locked by a salted SHA-256 key of the normalized number (`wa:<sha256>`, concurrent claims serialised with an advisory lock), browser-hashed SHA-256 portal identity (`portal:<platform>:<sha256>`), and IP rate limiting (`2/day`).
6. **Pre-Release Verification**:
   - Every change must pass `make check` (`python -W error -m py_compile` + `node --check`), the unit tests including the Hypothesis properties (`pytest tests/unit`), the PostgreSQL integration tests (`pytest tests/integration`), and the 34-case end-to-end suite (`make test-e2e`, which creates a temporary admin; includes Playwright desktop/mobile checks and 0 JS console errors).
   - Bugs are fixed with a regression test that reproduces them first; pure parsers and money/quota rules also get a property in `tests/unit/test_properties.py`.
