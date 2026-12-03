---
name: parallel-feature-review
description: Review a large codebase for real bugs by splitting it into feature areas and giving each area to its own read-only sub-agent in parallel, then verifying every claim before changing code. Use when asked to "check the code", "find bugs per feature", or before a release.
---

# Parallel feature review

Use this when the codebase is too large for one pass. It is the procedure used for `.kiro/specs/code-review-hardening/`.

## 1. Split into areas
Group files by user-visible feature, not by folder. For Karivio:

| Area | Start from |
|---|---|
| Auth, billing, trial, admin | `domain/billing.py`, `application/usecases/auth/*`, `infrastructure/repositories/users.py` |
| Profile, CV import, vault, ATS PDF | `infrastructure/profile_vault.py`, `core/cv_parser.py`, `core/cv_tailor.py` |
| Excel, link autofill, email, interview, jobs | `core/excel_filler.py`, `core/link_autofill.py`, `domain/jobs.py` |
| Tracker, HR sync, Gemini, Shield | `services/hr_message.py`, `domain/tracker.py`, `core/ai_drafter.py`, `domain/bot.py` |
| Extension and dashboard JS | `extension/*.js`, `templates/pages/dashboard.html` |

## 2. Brief each sub-agent (read-only, clean context)
- State the area, the files to start from, and that it must not edit anything.
- Ask only for real bugs: logic errors, crashes on edge input, security holes, data loss, wrong numbers. No style nits.
- Require evidence: severity, `file:line`, what is wrong, a snippet or test output that shows it, and a suggested fix.
- Ask for up to six improvement ideas per feature, one line each, separate from the bugs.

Launch all areas in the same turn so they run in parallel.

## 3. Verify before fixing
A report is a claim. For each finding, read the code and reproduce it (a snippet, a test, or the real server). Drop what does not reproduce. Re-check anything that depends on the environment (for example a model name or a quota).

## 4. Fix
- Reproduce with a failing test first, then fix with the smallest change.
- Money, personal data and security fixes get a bugfix spec in `.kiro/specs/bugfix-*/`.
- Pure parsers and guards also get a Hypothesis property.
- Product decisions (prices, caps, copy) are not code bugs: list them for the owner instead of choosing.

## 5. Close
Run `make check`, `pytest tests/unit`, `pytest tests/integration` and the end-to-end suite. Report fixed bugs, open decisions and known gaps separately.
