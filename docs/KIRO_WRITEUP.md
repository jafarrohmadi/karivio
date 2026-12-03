# How I Used Kiro to Build Karivio

Karivio is a Frankenstein-category entry: one career autopilot stitched from parts that were never meant to
fit together. A FastAPI + PostgreSQL SaaS, a Manifest V3 extension for Chrome and Firefox, a pure-Python
BIFF8 `.xls` reader and patcher for legacy HR biodata sheets, a PDF/DOCX CV parser, a WhatsApp/email HR
message parser, and Google Gemini with a local deterministic fallback.

**Short version:** I built all of it by vibe coding in the Kiro IDE. I did not write feature specs first.
Kiro's steering and hooks kept the fast, conversational build inside guardrails. Once the product worked, I
used Kiro's sub-agents, bugfix specs and property-based tests to find and lock down what vibe coding had
missed. That second half is where most of the `.kiro/` folder comes from, and I say so below.

## Kiro app
Kiro IDE.

## How the build went (vibe coding)
- I described what I wanted in chat, ran the result, and told Kiro what was wrong. I repeated that until it worked.
- The repo has about 50 commits. The first one (26 Nov) already holds the base platform: 62 files, about 36,000
  lines. The rest are iterations on 2 to 4 Dec: moving each feature into clean-architecture use cases, Alembic
  migrations, Jinja templates, the landing rework, the welcome flow, the Gold and Platinum plans, and many fixes.
- The safety net was tests and checks, not specs: `make check` (strict Python compile plus `node --check`) and a
  34-case end-to-end suite with Playwright at desktop 1440 px and mobile 390 px.
- Steering carried the rules that must hold in every session, so a new chat did not forget them
  (`product.md`, `tech-security.md`: no secrets in code, PBKDF2 600,000 iterations, anti-IDOR/SSRF/price
  tampering, the UU PDP vault, the Gemini anti-abuse caps, the release gate).
- Two hooks were set up before the review (tracked in git on 3 Dec): a quality and secret guard (`make check`, the
  schema check, a scan for hardcoded keys) and an extension hook that rebuilds the Firefox package whenever the
  Chrome source changes.

## What vibe coding cost
It was fast, and the product worked end to end. It also left bugs that only a systematic review found. I split
about 47,000 lines of first-party code into five feature areas and gave each to its own Kiro sub-agent, in
parallel, with a clean context and a read-only brief: "find real bugs, prove each with `file:line` evidence or a
snippet, no style nits". The main agent re-verified every claim before changing code. Real findings:

- a plan name containing "pro" sold the Platinum tier for the Gold price (an upgrade cost Rp 1.000)
- a wrong vault PIN re-keyed the vault and destroyed the encrypted NIK and bank data
- saving the locked profile view wiped the stored education and experience
- crafted `.xls` files made the server loop forever, and a 400 KB `.docx` inflated to about 1.7 GB
- an HR message could move a Kanban card backwards, and dates, times and zones were misread
- stored XSS in the dashboard from scraped job titles
- the extension called an AI endpoint that returned 404, so AI answers never worked there

Vibe coding does not leave a record of intent, so I could only find these by reading the code against what it
should do. That is why I added specs and tests afterwards.

## What I added after the build, and how it works
These files were written after the code, to harden and to document it. They are not the plan the code followed.

### Specs (`.kiro/specs/`, nine)
- `karivio-career-os/` (requirements, design, tasks): documents the product as built, with EARS requirements.
- `landing-page-ux/` (tasks): a research-first plan for reworking the landing page.
- `code-review-hardening/` (requirements, design, tasks): the review above. It lists which requirements have no
  automated test.
- Six **bugfix specs** in Kiro's Current / Expected / Unchanged format: `bugfix-vault-data-loss`,
  `bugfix-plan-tier-pricing`, `bugfix-hr-sync-parsing`, `bugfix-salary-parser`, `bugfix-untrusted-files`,
  `bugfix-extension-autopilot`. Each names the tests that guard it and the gaps that remain. The Unchanged section
  lists the behaviour that must keep working while the bug is fixed.

I have not built a feature spec-first, so I cannot compare spec-driven and vibe coding on the same feature. What I can
say is what each did here: vibe coding produced the whole product quickly, and the bugfix specs gave me a
structure for fixing a defect without breaking its neighbours.

### Steering (`.kiro/steering/`, six)
Three always load: `product.md`, `tech-security.md` and `structure.md` (the clean-architecture layers and the
order for adding a feature; the dependency rule was checked against the code). Three load only for the files they
apply to (`fileMatch`): `testing.md` (`tests/**`), `extension.md` (`extension/**`) and `frontend.md`
(`templates/**`, `static/**`). I wrote the last four after the review, so the rules it found (tri-state sign-in,
`escapeHtml` and `jsArg`, a failing test first, no real employer names) apply to future sessions.

### Hooks (`.kiro/hooks/`, four, all `askAgent`)
The quality and secret guard and the Firefox rebuild were already in place. After the review I added **Unit
Tests on Save** (runs the fast unit suite and asks for a regression test when an edit fixed a bug) and **UI Guard on
Save** (template tests, i18n JSON, real-brand scan, unescaped inline handlers).

### Skill and custom agent
`.kiro/skills/parallel-feature-review/SKILL.md` records the review procedure (split by feature, brief read-only
sub-agents, verify every claim, reproduce first, then fix). `.kiro/agents/reviewer.md` is a read-only custom
agent that loads the steering files and the skill and is denied file writes. I wrote both after the review, to make
it repeatable; the review itself ran with Kiro's built-in sub-agents.

### Property-based testing
`tests/unit/test_properties.py` uses Hypothesis on the pure functions that read untrusted text or guard money and
quotas: salary parsing, the daily quota, Kanban stage order, the export sanitizer, plan quotes, the match score,
and HR dates and times in six formats (Indonesian and English month names, `DD/MM/YYYY`, `DD.MM.YYYY`, ISO).

It found a bug the review and about 600 example tests had missed. `Rp 8.000.000,00`, the common Indonesian
format with cents, parsed as 800,000,000, which is 100 times the salary. Hypothesis shrank it to `Rp 1,00 → 100`.

### Regression tests that fail on the old code
`tests/unit/test_hardening_regressions.py` covers the vault, the zip bomb, the merged-range `.xlsx` and the crafted
`.xls` files. The hang tests run the loader in a child process with a timeout, so a regression fails the test
instead of hanging the suite. I ran them against the pre-fix source and they fail there.

## Verification
- `make check`: strict Python compile plus `node --check` on the extension.
- `pytest tests/unit`: 634 tests, including the properties and the hardening regressions.
- `pytest tests/integration`: 90 tests against PostgreSQL.
- `scripts/run_e2e.py`: the 34-case end-to-end suite (API, security, payments, Playwright at 1440 px and 390 px,
  0 JS console errors).
- `web-ext lint` on the Firefox build: 0 errors.

## What I did not use
MCP servers, Kiro powers and Kiro Crew. I also did not write feature specs before coding. The `.kiro/specs/`
folder documents and hardens the product; it did not drive the build.
