# Karivio — Technical Architecture & Security Steering

## Core Stack
- **Backend**: Python 3 + FastAPI (`server.py` + modular routers under `routers/`), ReportLab (ATS PDF generation), `pypdf` + stdlib `zipfile`/`xml` (PDF/DOCX CV parser), `openpyxl`/`xlrd` (HR Excel biodata filler).
- **Database**: PostgreSQL 18 (`core/database.py`) with connection pooling, idempotent schema migrations, and indexed multi-tenant user isolation.
- **Browser Extensions**: Manifest V3 (`extension/`) targeting both Chrome and Firefox (`scripts/build_firefox_ext.py`) with Shadow DOM Floating Widget, Sidepanel Autopilot controller, and Light/Dark theme sync.
- **AI Engine**: Hybrid deterministic local engine + Google Gemini API (`core/ai_drafter.py`) using `X-goog-api-key` header and automatic model fallback (`gemini-flash-lite-latest` → `gemini-3.1-flash-lite` → `gemini-3.5-flash-lite`; Flash-Lite is the default because it has the largest free-tier daily quota and the lowest paid price; the 2.5 models return 404 for new keys) and JSON response mode for structured extraction.

## Mandatory Security & Anti-Abuse Guardrails
1. **Zero Secret Leaks**: Never hardcode API keys, database passwords, or tokens in source code. Always load secrets from environment variables (`GEMINI_API_KEY`, `DATABASE_URL`) or gitignored `config.json`. Keep `config.example.json` clean.
2. **OWASP Compliance**:
   - Disable public `/docs` and `/openapi.json` in production (`404`).
   - Enforce PBKDF2-HMAC-SHA256 credential hashing (600,000 iterations), HTTP security headers, Anti-IDOR ownership checks (`403`), Anti-SSRF URL validation (`400`), and Anti-Price-Tampering server-side price catalog (`routers/billing.py`).
3. **UU PDP Zero-Knowledge Vault**: Sensitive PII (NIK, NPWP, Bank Account) is encrypted at rest using user-controlled vault passkeys.
4. **5-Layer Gemini AI Anti-Abuse Shield**:
   - Global daily call cap (`250/day`), per-user tier daily caps (`UNPAID: 5`, `STANDAR: 30`, `PRO: 80`, `VIP: 150`), 15-minute SHA-256 prompt cache, strict input/output token limits, prompt-injection sanitizer, and career-domain relevance guard.
5. **Anti-Multi-Account Free Trial (3 Layers)**:
   - One-time 7-day (10-day via referral, 3 apps/day) trial locked by a salted SHA-256 key of the normalized WhatsApp number (`wa:<sha256>`), browser-hashed SHA-256 portal identity (`portal:<platform>:<sha256>`), and IP rate limiting (`2/day`).
6. **Pre-Release Verification**:
   - Every change must pass `make check` (`python -W error -m py_compile` + `node --check`) and the 34-case automated suite (`make test`, including Playwright desktop/mobile checks and 0 JS console errors).
