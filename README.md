# Karivio — Autonomous AI Job Search & Career Assistant

**Karivio** is an end-to-end AI job search platform, application CRM, and browser-assisted career copilot. It combines a **FastAPI + PostgreSQL** web platform, **Google Gemini AI** drafting & CV tailoring, and a **Chrome / Firefox Browser Extension** that submits applications using the user's own local browser session—without ever storing third-party job portal passwords.

> **Kiroween 2026 · Category: Frankenstein.** One career autopilot stitched from parts that were never meant
> to fit: a FastAPI SaaS, a Chrome + Firefox MV3 extension, a pure-Python legacy `.xls` (BIFF8) biodata
> solver, a PDF/DOCX CV parser, a WhatsApp/email HR-message parser, and Gemini with a deterministic local fallback.
>
> - **Demo video (2:50):** [youtube.com/watch?v=vFQwNOUNhq4](https://www.youtube.com/watch?v=vFQwNOUNhq4)
> - **Live app:** https://karivio.crediq.id (judge login details are in the Devpost form)
> - **How Kiro was used:** [docs/KIRO_WRITEUP.md](./docs/KIRO_WRITEUP.md)

---

## Key Features

- **Dual-Mode Architecture (Zero-Credential Portal Sessions)**
  - **Web Dashboard (`/app`)**: Manage candidate profiles, multi-CV variants, AI Q&A knowledge bank, application CRM tracker, and interview prep.
  - **Browser Extension (`extension/`)**: 1-Click Quick Apply & intelligent form autofill across **LinkedIn**, **JobStreet**, **Glints**, and external ATS portals directly from the user's authenticated Chrome or Firefox session.
- **AI CV Tailoring & ATS Optimization**
  - Parse uploaded resumes (`core/cv_parser.py`), manage multiple role-specific CV variants (`core/multi_cv.py`), and tailor resume bullets and keywords against target job descriptions (`core/cv_tailor.py`).
- **AI Q&A Drafter & Universal ATS Link Autofill**
  - Answer screening questions automatically using the user's personal Q&A Bank and Google Gemini (`core/ai_drafter.py`), plus extract and pre-fill external ATS / Google Forms / corporate application links (`core/link_autofill.py`).
- **Corporate HR Excel Form Auto-Filler**
  - Upload corporate HRD biodata Excel spreadsheets (`.xlsx`) and automatically populate candidate details while preserving workbook formatting (`core/excel_filler.py`).
- **Application CRM Tracker & Interview Prep**
  - Track every application across stages (`APPLIED`, `SCREENING`, `INTERVIEW`, `OFFERING`, `REJECTED`), sync HR invitations, export Excel recaps (`core/recap_exporter.py`), and practice role-specific interview questions (`core/interview_prep.py`).
- **Security-First Design**
  - PBKDF2-HMAC-SHA256 credential hashing, per-user multi-tenant data isolation, login rate limiting, security headers middleware, and optional local-engine fallback when `GEMINI_API_KEY` is not set.

---

## Architecture Overview

```text
Web Dashboard (/app)            -> Discover, Tailor CV, Manage Q&A Bank, Fill ATS/Excel, Track CRM
Browser Extension (Chrome/FF)   -> 1-Click Quick Apply on LinkedIn, JobStreet, Glints (local session)
FastAPI + PostgreSQL Backend    -> Single Source of State, Multi-Tenant Auth, Gemini AI Engine
```

### Project Structure

```text
.
├── server.py                 # FastAPI application entrypoint
├── handlers/                 # Modular API & page handlers (auth, profile, tracker, forms, cv, interview, jobs, apply_assist, bot, admin, billing)
├── core/                     # Business logic (AI drafter, CV parser/tailor, Excel filler, DB, auth, UI views)
├── extension/                # Chrome Manifest V3 extension (popup, sidepanel, content script, background worker)
├── scripts/                  # Extension packaging scripts (e.g. Firefox build)
├── tests/                    # Automated API, security, and workflow test suite
├── docs/                     # Architecture, Design System, and Decision Log (ADRs)
├── migrations/               # Alembic migrations: the only source of the database schema (make migrate)
├── docker-compose.yml        # Local Docker stack (PostgreSQL 16 + Karivio FastAPI app)
├── docker-compose.prod.yml   # Production Docker stack with resource limits & log rotation
└── Makefile                  # Common dev, check, test, extension build, and Docker commands
```

---

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# 1. Copy environment template and configure values (optional: add GEMINI_API_KEY)
cp env.example .env

# 2. Start PostgreSQL 16 + Karivio web app
docker compose up -d --build
```

Open **`http://localhost:8000`** in your browser.

For production deployment:
```bash
docker compose -f docker-compose.prod.yml up -d --build
```

### Option 2: Local Python Setup

```bash
# 1. Create virtual environment & install dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Configure environment variables
cp env.example .env

# 3. Run development server with hot reload
DEV_MODE=1 uvicorn server:app --host 0.0.0.0 --port 8000 --reload
```

---

## Loading the Browser Extension

### Chrome / Edge / Brave (Manifest V3)
1. Open `chrome://extensions/` and enable **Developer mode**.
2. Click **Load unpacked** and select the [`extension/`](./extension) directory.
3. Sign in from the extension popup or sidepanel to sync with your Karivio backend (`http://localhost:8000` or your deployed URL).

### Packaging for Distribution
```bash
# Build Chrome extension archive
make ext-zip

# Build Firefox extension archive
make ext-firefox
```

---

## Verification & Testing

```bash
# Run Python & Extension JS syntax checks
make check

# Run automated test suite
make test
```

---

## Built with Kiro

Karivio was built by **vibe coding in the Kiro IDE**: no feature specs were written first. Steering and
hooks kept that fast build inside guardrails, and afterwards Kiro sub-agents, bugfix specs and property-based
tests were used to find and lock down what it missed. The specs describe and harden the product; they did not
drive the build. The full, honest write-up is in [docs/KIRO_WRITEUP.md](./docs/KIRO_WRITEUP.md).

- **Specs** (`.kiro/specs/`, nine, written after the code): `karivio-career-os` (EARS requirements → design →
  tasks documenting the product as built), `landing-page-ux` (research-first landing rework), `code-review-hardening` (a parallel
  per-feature review) and six `bugfix-*` specs (Current / Expected / Unchanged behaviour for the vault, billing
  and trial, HR sync, salary parsing, untrusted files and the extension).
- **Steering** (`.kiro/steering/`, six): `product.md`, `tech-security.md` and `structure.md` always load;
  `testing.md`, `extension.md` and `frontend.md` load only for the files they apply to.
- **Agent hooks** (`.kiro/hooks/`, four): a save-time quality and secret guard, unit tests on save, a UI guard
  (templates, i18n, brand names) and an extension hook that rebuilds the Firefox package on every change.
- **Skill and custom agent** (`.kiro/skills/`, `.kiro/agents/`): the parallel-review procedure and a read-only
  reviewer agent.
- **Sub-agents:** five Kiro sub-agents reviewed five feature areas in parallel. Each finding was
  re-verified before it was fixed.
- **Property-based tests** (`tests/unit/test_properties.py`, Hypothesis): they found a rupiah-with-cents
  parsing bug (`Rp 8.000.000,00` read as 100× the salary) that the example tests missed.

```bash
make check                                     # strict Python + extension JS syntax
./venv/bin/python -m pytest -q tests/unit      # 634 tests incl. properties
./venv/bin/python -m pytest -q tests/integration
KARIVIO_TEST_URL=http://localhost:8000 make test-e2e   # 34-case end-to-end suite with a temporary admin
```

---

## Documentation

For deeper technical details, see the [`docs/`](./docs) directory:
- [docs/README.md](./docs/README.md) — Documentation index
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md) — System architecture, data model, API contracts & OWASP controls
- [docs/DESIGN_SYSTEM.md](./docs/DESIGN_SYSTEM.md) — UI/UX design system & layout standards
- [docs/DECISION_LOG.md](./docs/DECISION_LOG.md) — Architectural Decision Records (ADRs)
- [docs/KIRO_WRITEUP.md](./docs/KIRO_WRITEUP.md) — How Kiro (specs, steering, hooks, sub-agents, PBT) was used

## License

[MIT](./LICENSE)
