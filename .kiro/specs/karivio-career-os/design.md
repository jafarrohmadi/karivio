# Karivio Career OS — System Design

## Architecture Overview
```mermaid
flowchart LR
  subgraph Browser["User Browser (Local-First Session)"]
    Ext["Chrome / Firefox MV3 Extension\n(Sidepanel + Content Script + Shadow Widget)"]
    Portals["JobStreet · LinkedIn · Glints · Google Forms"]
    Ext <-->|"DOM Autofill · Salary Guard · Red Flag · SHA-256 Portal Lock"| Portals
  end

  subgraph Backend["Karivio FastAPI Server (server.py + handlers/ + clean architecture)"]
    Auth["Auth & RBAC (core/authz.py)\nUNPAID / TRIAL / STANDAR / PRO / VIP"]
    Bot["Safety & Autopilot API (handlers/bot.py)"]
    CV["CV Parser & ATS PDF Engine\n(core/cv_parser.py + core/cv_tailor.py)"]
    HR["HR Chat Sync & Gemini 5-Layer Shield\n(handlers/tracker.py + services/hr_message.py + core/ai_drafter.py)"]
    Bill["Billing, Upgrade Credit & Referral\n(handlers/billing.py + domain/billing.py)"]
    UI["Bilingual Web UI (ID / EN)\nLanding · Pricing · 2-Col Register · Dashboard"]
  end

  DB[("PostgreSQL\nusers · applied_jobs · trial_claims\npayments · referral_rewards")]
  Gemini["Google Gemini API\n(X-goog-api-key + Model Fallback)"]

  Ext <-->|"Session Cookie + HTTPS JSON"| Bot
  Ext <-->|"1-Click Tailor PDF & Auto-Learn Q&A"| CV
  UI <--> Auth
  Auth & Bot & CV & HR & Bill <--> DB
  HR & CV -->|"Protected by 5-Layer Shield"| Gemini
```

## Key Data Models (PostgreSQL)
- `users`: Multi-tenant account records, PBKDF2-SHA256 password hash, `tier`, `subscription_expires_at`, `referral_code`, `referred_by`.
- `applied_jobs`: Full Kanban lifecycle (`APPLIED`, `REVIEWED`/`SCREENING`, `INTERVIEW`, `OFFER`, `REJECTED`), platform source, interview date, salary range, recruiter contact, and notes. HR sync only moves a card forward (`domain.tracker.next_status`).
- `candidate_profile`: Profile and CV data; sensitive fields live in an encrypted vault blob opened with the user's PIN.
- `qa_bank` & `pending_questions`: The candidate's learned screening answers and questions waiting for a human answer.
- `user_sessions`, `password_resets`, `activity_logs`, `generated_forms`, `app_settings`: hashed session and reset tokens, the audit trail, generated files, and global settings.
- `trial_claims`: Composite anti-multi-account lock table (`claim_key` = `wa:<628xxx>` or `portal:<platform>:<sha256_hex>`), ensuring 1 WhatsApp number and 1 portal account can claim the 7-Day Free Trial only once.
- `payments` & `referral_rewards`: Server-enforced pricing catalog (`49,000 / 99,000 / 149,000`), unique reconciliation codes, upgrade differences with the current plan credited, and automated `20%` referral commissions.

## Privacy & Anti-Ban Boundaries
- **Zero Portal Passwords**: Karivio never asks for or stores JobStreet, LinkedIn, or Glints credentials; automation executes strictly inside the user's own authenticated browser session.
- **Privacy-Preserving Portal Trial Lock**: Portal identity strings are SHA-256 hashed via `crypto.subtle.digest` inside the browser before transmission; the backend only stores opaque hashes.
