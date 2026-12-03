# Karivio Career OS — Implementation Tasks

Status: all tasks done. The product was built by conversation in the Kiro IDE (vibe coding); this list records
what was built, and the steering and tests keep it consistent.

- [x] **1. Core FastAPI + PostgreSQL SaaS Architecture**
  - [x] Split the backend into HTTP handlers (`handlers/`: `auth`, `billing`, `admin`, `profile`, `cv`, `forms`, `apply_assist`, `interview`, `jobs`, `tracker`, `bot`, `pages`, `health`) over a clean architecture (`domain/`, `application/usecases/`, `infrastructure/`), with Alembic migrations.
  - [x] Implement OWASP security headers, PBKDF2-SHA256 auth, UU PDP Zero-Knowledge Vault, Anti-IDOR, Anti-SSRF, and Anti-Price-Tampering.
- [x] **2. Multi-Portal Chrome & Firefox MV3 Extension**
  - [x] Build JobStreet, LinkedIn Easy Apply, Glints, and Google Forms autofill + Shadow DOM Floating Widget with Light/Dark theme sync.
  - [x] Add 2-Tier Match Score Queue (`80+` → `70+`), Newest-First sorting, Strict Area Filter, Red Flag JD Detector, Smart Salary Range Protection, and Auto-Learn Q&A.
  - [x] Add automated Firefox MV3 packager (`scripts/build_firefox_ext.py`).
- [x] **3. Hybrid Gemini AI + 1-Click CV Import & HR Chat Sync**
  - [x] Build 5-Layer Gemini Anti-Abuse Shield (`core/ai_drafter.py`) with model fallback and career-domain guard.
  - [x] Implement `POST /api/profile/import-cv` (`core/cv_parser.py`) to parse PDF/DOCX resumes and auto-render Karivio ATS PDF.
  - [x] Build dedicated `Balas & Sync HRD` workspace (`POST /api/tracker/sync-hr-message`) and Full-Page Job Detail view.
- [x] **4. Karivio Shield Quotas, 7-Day Anti-Abuse Trial & Bilingual UI**
  - [x] Implement 30 / 60 / 90 daily quotas with safe per-portal daily caps (`JS 20/30/40 · LI 10/20/30 · GL 10/15/20`).
  - [x] Implement 7-Day Free Trial (3 apps/day; 10 days via referral) with 3-layer anti-multi-account lock (`trial_claims` WA + browser SHA-256 portal hash + IP rate limit).
  - [x] Ship 2-column conversion `/register` & `/en/register`, Referral section on landing pages, and instant `ID | EN` Dashboard switcher.
- [x] **5. Verification & Hackathon Packaging**
  - [x] Pass `make check` (`python -W error` + `node --check`) and full 34-case automated test suite (`make test` — 34/34 PASSED, 0 JS errors, 0px mobile overflow).
  - [x] Configure `/.kiro` specs, steering docs, agent hooks, clean `.gitignore`, and `config.example.json` for public repo release.
- [x] **6. Hardening review** (see `.kiro/specs/code-review-hardening/`)
  - [x] Parallel per-feature review by five sub-agents; confirmed bugs fixed with regression tests.
  - [x] Hypothesis property-based tests for parsers and money/quota rules (found the rupiah-with-cents bug).
  - [x] Fictional employers in the landing page, dashboard examples, screenshots and demo video.
