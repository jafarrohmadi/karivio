# How We Used Kiro to Build Karivio

Karivio is a Frankenstein-category entry: one career autopilot stitched from parts that were never meant
to fit together. A FastAPI + PostgreSQL SaaS, a Manifest V3 extension for Chrome and Firefox, a pure-Python
BIFF8 `.xls` reader and patcher for legacy HR biodata sheets, a PDF/DOCX CV parser, a WhatsApp/email HR
message parser, and Google Gemini with a local deterministic fallback. Kiro let a very small team keep all of
these consistent. This file shows how, with pointers into the repo.

## Kiro app
We built Karivio in the **Kiro IDE**. Everything below (specs, steering, hooks, sub-agents) was used from
the IDE.

## Spec-driven development (`.kiro/specs/`)
We have three specs, each in Kiro's requirements → design → tasks flow:

| Spec | What it drove |
|---|---|
| `karivio-career-os/` | The product itself. Requirements in EARS form (`WHEN … THE SYSTEM SHALL …`) for the Autopilot and Karivio Shield caps, CV import + ATS PDF, HR chat sync, the anti-abuse trial and billing. The design has the architecture diagram, and the task list was implemented and ticked off. |
| `landing-page-ux/` | A landing-page rework. Research comes first (mobile share, page weight from base64 screenshots, competitor positioning), then the decisions to confirm, then tasks. |
| `code-review-hardening/` | A whole-codebase review. Every requirement is a bug that was reproduced first, and each has a regression test or a property. |

Compared with vibe coding, the spec gave the agent something to check its work against. For example,
REQ-4.3 ("upgrade charges the exact difference") became the end-to-end test `TC-PAY-08`, and REQ-1.2 (the
per-portal daily caps) became the Shield numbers in `domain/entitlements.py`. When code and spec disagreed,
the agent raised it instead of picking one silently. One example was the Gemini per-tier caps: steering
said `UNPAID 5 / STANDAR 30`, while the code had `0 / 10`. The review spec recorded it as an open decision,
the owner chose the values in code, and steering was updated to match.

## Steering (`.kiro/steering/`)
- `product.md`: mission, the five product pillars, the visual identity (`#5B4DFB`, Plus Jakarta Sans and
  JetBrains Mono), bilingual ID/EN on every public page, and the layout targets (1440 px desktop symmetry,
  390 px mobile with no horizontal overflow).
- `tech-security.md`: the stack, plus rules that must hold in every session. No secrets in code. PBKDF2 with
  600,000 iterations. Anti-IDOR, anti-SSRF and anti-price-tampering. The UU PDP zero-knowledge vault. The
  5-layer Gemini anti-abuse shield. The 3-layer trial lock. `make check` plus the 34-case suite before
  release.

What made the biggest difference was writing concrete, checkable numbers into steering, not adjectives.
"600,000 iterations", "STANDAR 10 / PRO 80 / VIP 150 Gemini calls", "0 px overflow at 390 px" and "34 cases" can each be tested.
Because steering is loaded into every session, a new chat starts with the same security rules, and the
agent flags when code drifts from them.

## Agent hooks (`.kiro/hooks/`)
- **Quality & Secret Guard (on save)**. Runs on every save of backend or extension source. It runs
  `make check` (`python -W error -m py_compile` plus `node --check` on the extension), runs
  `make check-schema` when a migration changes, and scans the file for hardcoded secrets (Google `AIza…`,
  `sk-…`, private keys, database URLs with inline passwords). Problems are fixed in the same session, so
  they never reach a commit.
- **Auto-Sync Firefox build (on extension edit)**. Runs on any change under `extension/`. It syntax-checks
  the file and rebuilds the Firefox MV3 package (`make ext-firefox`), so Chrome and Firefox never drift. It
  also checks that `browser_specific_settings.gecko` survives and that no new permission was added without
  a reason.

## Sub-agents for parallel review
For the final hardening pass we split about 47k lines of first-party code into five feature areas. We gave
each area to its own Kiro sub-agent, all running in parallel with a clean context and a read-only brief:
"find real bugs, prove each with file:line evidence or a snippet, no style nits". The areas were billing and
trial, vault and CV, the Excel filler and forms, HR sync and Gemini, and extension and dashboard JS. The main
agent then re-verified every claim before changing code. Findings included:

- a plan name that sold the Platinum tier for the Gold price
- a wrong vault PIN permanently destroying the encrypted data
- `.xls` files that hung the server
- stored XSS in the dashboard from scraped job titles
- an extension endpoint path that returned 404, so AI answers in the extension never worked

The review is recorded as the `code-review-hardening` spec.

## Property-based testing
`tests/unit/test_properties.py` uses Hypothesis on the pure functions that read untrusted text or guard
money and quotas:

- **Salary parser:** formatted rupiah round-trips, a range reads as its lower end, and "juta" multiplies.
- **Shield:** the daily quota never goes above the plan.
- **Kanban:** an HR sync never moves a card backwards, and applying it twice is idempotent.
- **Exports:** no exported cell can start a spreadsheet formula, and the sanitizer never loses text.
- **Prices:** a quote never grants a tier its price does not pay for.
- **Match score:** it stays in range.
- **HR messages:** interview dates round-trip in six real formats (Indonesian and English month names,
  `DD/MM/YYYY`, `DD.MM.YYYY`, ISO), times keep their WIB/WITA/WIT zone, and the output is always a valid
  date and time.

PBT found a bug that our 610 example tests had missed. `Rp 8.000.000,00`, the common Indonesian format with
cents, parsed as 800,000,000, which is 100× the salary. Hypothesis shrank the failure to `Rp 1,00 → 100`.

## Verification we ask Kiro to keep green
- `make check`: strict Python compile with warnings as errors, plus `node --check` on the extension.
- `pytest tests/unit`: 626 tests, including the properties.
- `pytest tests/integration`: 89 tests against PostgreSQL.
- `scripts/run_e2e.py`: the 34-case end-to-end suite. It covers API, security and payments, plus
  Playwright checks at desktop 1440 px and mobile 390 px, with 0 JS console errors.

## What we did not use
We did not use MCP servers, Kiro powers or Kiro Crew for this project. Specs, steering, hooks and
sub-agents covered our workflow.
