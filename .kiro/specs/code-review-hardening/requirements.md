# Code Review Hardening — Requirements

Scope: a per-feature review of the whole codebase (3 Dec 2026) and the fixes it produced. Every
requirement below comes from a bug that was reproduced before it was fixed. Most are now covered by a
regression test (`tests/unit/test_review_fixes.py`, `tests/unit/test_hardening_regressions.py`) or a
property (`tests/unit/test_properties.py`). The ones without an automated test are the extension
JavaScript (REQ-5.3, 5.4), the dashboard escaping (REQ-5.5), the trial lock race and the login timing
(REQ-1.2 in part, REQ-1.4), and the streamed upload cap (REQ-3.2). They were checked by hand, and each
bugfix spec names its gaps.

The money, personal-data and security fixes also have their own bugfix specs, in Kiro's
Current / Expected / Unchanged format: `bugfix-vault-data-loss`, `bugfix-plan-tier-pricing`,
`bugfix-hr-sync-parsing`, `bugfix-salary-parser`, `bugfix-untrusted-files` and `bugfix-extension-autopilot`.

## 1. Billing, Trial and Admin
- **REQ-1.1**: WHEN a payment is quoted or confirmed, THE SYSTEM SHALL derive the tier from an explicit
  plan table, so that no plan name can grant a tier its price does not pay for.
- **REQ-1.2**: WHEN a user activates the free trial, THE SYSTEM SHALL require a valid WhatsApp number and
  serialise concurrent activations for the same number.
- **REQ-1.3**: WHEN a password reset is requested, THE SYSTEM SHALL build the emailed link from
  `PUBLIC_BASE_URL`, never from the client's `Host` header.
- **REQ-1.4**: WHEN a login uses an unknown email, THE SYSTEM SHALL spend the same hashing time as for a
  wrong password.
- **REQ-1.5**: IF an admin sets an empty or unknown tier, THEN THE SYSTEM SHALL reject it with `400`
  instead of downgrading the user to `UNPAID`.

## 2. UU PDP Vault and CV
- **REQ-2.1**: IF a save uses a PIN that does not open the existing vault, THEN THE SYSTEM SHALL reject it
  (`403`) and keep the stored secrets.
- **REQ-2.2**: WHILE the vault is locked, THE SYSTEM SHALL keep stored education and experience and SHALL
  reject new plaintext personal data.
- **REQ-2.3**: WHEN a DOCX is uploaded, THE SYSTEM SHALL cap the uncompressed document size (zip bomb).
- **REQ-2.4**: WHEN keywords are matched for ATS or job scores, THE SYSTEM SHALL match whole words only.
- **REQ-2.5**: THE SYSTEM SHALL NOT write a years-of-experience claim the profile does not support.

## 3. Excel HR Form Filler
- **REQ-3.1**: WHEN a `.xls` or `.xlsx` is parsed, THE SYSTEM SHALL terminate on cyclic or truncated
  structures and reject merged ranges that would exhaust memory.
- **REQ-3.2**: WHEN an upload exceeds the size limit, THE SYSTEM SHALL stop writing it at the limit.

## 4. Tracker and HR Sync
- **REQ-4.1**: WHEN an HR message is synced, THE SYSTEM SHALL only move a Kanban card forward, except that
  a rejection always applies.
- **REQ-4.2**: THE SYSTEM SHALL match an HR message to an application by whole company names, ignoring
  placeholder names such as "Perusahaan".
- **REQ-4.3**: WHEN a message contains several dates, THE SYSTEM SHALL prefer the written interview date,
  accept `DD.MM.YYYY`, `besok` and `lusa`, drop impossible dates, and keep the WIB/WITA/WIT zone.
- **REQ-4.4**: THE SYSTEM SHALL accept meeting links only on the real Meet, Zoom and Teams domains.
- **REQ-4.5**: WHEN applications are exported, THE SYSTEM SHALL neutralise spreadsheet formulas and write
  each export to a private file that is deleted after download.

## 5. Shield, Salary and Extension
- **REQ-5.1**: WHEN a salary is read, THE SYSTEM SHALL read a range as its lower end, multiply "juta"/"jt",
  and drop cents.
- **REQ-5.2**: THE SYSTEM SHALL never set a daily quota above the user's plan.
- **REQ-5.3**: IF the server cannot be reached, THEN THE EXTENSION SHALL pause Autopilot instead of logging
  out, and SHALL stop when quota checks fail.
- **REQ-5.4**: WHEN a Copilot review finishes, THE EXTENSION SHALL let the user record "sent" or "skip", so
  sent applications count toward caps and the tracker.
- **REQ-5.5**: THE DASHBOARD SHALL escape scraped text and pass ids to inline handlers as JSON literals.

## 6. Submission Content
- **REQ-6.1**: THE landing page, dashboard, screenshots and demo video SHALL show fictional employers only.
