# Code Review Hardening — Design

## Review method
The codebase (about 47k first-party lines) was split into five feature areas and each area was reviewed
by its own Kiro sub-agent in parallel, with a clean context and a read-only brief: find real bugs, prove
each one by reading the code or running a snippet, and report severity, file:line, evidence and a fix.

| Area | Main files |
|---|---|
| Auth, billing, trial, admin | `domain/billing.py`, `application/usecases/auth/*`, `infrastructure/repositories/users.py` |
| Profile, CV, vault, ATS PDF | `infrastructure/profile_vault.py`, `core/cv_parser.py`, `core/cv_tailor.py` |
| Excel, link autofill, email, interview, jobs | `core/excel_filler.py`, `core/link_autofill.py`, `core/email_apply.py`, `domain/jobs.py` |
| Tracker, HR sync, Gemini, Shield | `services/hr_message.py`, `domain/tracker.py`, `core/ai_drafter.py`, `domain/bot.py` |
| Extension and dashboard JS | `extension/*.js`, `templates/pages/dashboard.html` |

The main agent then re-verified each finding before changing code (reports are claims, not facts),
fixed confirmed bugs smallest-change-first, and left product decisions (for example the Gemini tier caps
versus steering) to the owner.

## Key decisions
- **Explicit plan table** (`PLAN_TIERS`) replaces substring guessing; a test asserts every catalog price
  equals its tier's price.
- **Vault save is fail-closed**: a PIN that cannot decrypt the old blob raises `WrongVaultPinError` before
  anything is written; the keyring only remembers a PIN after a successful save.
- **Stage order** lives in one pure function, `domain.tracker.next_status`, used by HR sync.
- **Salary parsing** lives in one pure function, `domain.bot.parse_salary_int`, reused by job discovery,
  the HR reply and interview prep.
- **Extension auth is tri-state** (`true` / `false` / `null`): only an explicit "not authenticated" logs
  out; network and 5xx errors pause.
- **Inline handler arguments** go through `jsArg()` (`escapeHtml(JSON.stringify(v))`), because HTML
  entity decoding happens before the JavaScript runs.

## Verification strategy
- Example regression tests for each reproduced bug (`tests/unit/test_review_fixes.py`).
- Property-based tests with Hypothesis for the pure parsers and guards (`tests/unit/test_properties.py`):
  salary round trips, quota bounds, stage monotonicity and idempotence, export sanitizer, quote prices,
  match-score range, and HR date/time round trips in six formats. The first run found a new bug: rupiah
  with cents (`Rp 8.000.000,00`) parsed as 100x the salary.
- `make check`, unit, integration (PostgreSQL) and the 34-case end-to-end suite with Playwright.
