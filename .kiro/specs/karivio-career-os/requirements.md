# Karivio Career OS — Requirements Specification

## 1. Multi-Portal Browser Autopilot & Karivio Shield
- **REQ-1.1**: WHEN a user launches Autopilot from the Chrome or Firefox Sidepanel on JobStreet, LinkedIn, or Glints, THE SYSTEM SHALL collect job cards sorted by newest date first (`ListedDate` / `DD` / `LATEST`), filter by optional strict geographic area aliases, and prioritize jobs in 2 tiers (Match Score `80+` first, then `70–79`, skipping `<70`).
- **REQ-1.2**: WHILE Autopilot is active, THE SYSTEM SHALL enforce Karivio Shield per-portal daily caps (`Gold: 30/day [JS 20, LI 10, GL 10]`, `Platinum: 60/day [JS 30, LI 20, GL 15]`, `VIP: 90/day [JS 40, LI 30, GL 20]`) so users stay safely below JobStreet's ~50/day limit and automatically pause only the capped portal while allowing other portals to continue.
- **REQ-1.3**: WHEN a job description contains Indonesian recruitment red flags (diploma withholding / *penahanan ijazah*, commission-only, recruitment fees, or age/gender mismatch outside negation clauses), THE SYSTEM SHALL warn the candidate in the Floating Widget and auto-skip the job in Autopilot mode.
- **REQ-1.4**: WHEN a job form asks for expected salary, THE SYSTEM SHALL compare the candidate's salary range against the listing's disclosed range: auto-skipping if `jobMax < minSalary`, clamping safely to `jobMax` if within range, or using a safe `Rp 500.000`-rounded midpoint if undisclosed.

## 2. 1-Click CV Import & ATS PDF Tailoring
- **REQ-2.1**: WHEN a candidate uploads an existing PDF or DOCX resume (<= 5 MB, magic-byte validated), THE SYSTEM SHALL extract profile identity, work history, education, and skills (Regex + Hybrid Gemini AI), merge them into the candidate's profile, and automatically render an ATS-compliant Karivio PDF saved as the active auto-upload CV.
- **REQ-2.2**: WHEN a candidate clicks "Tailor CV PDF" inside the Floating Widget on any job page, THE SYSTEM SHALL generate a role-tailored ATS PDF via `POST /api/cv/quick-tailor-pdf` and prioritize it for file-input upload on that application.

## 3. HR Chat / Email Auto-Reply & Kanban Synchronization
- **REQ-3.1**: WHEN a candidate pastes an HRD WhatsApp message or email into the `Balas & Sync HRD` workspace, THE SYSTEM SHALL parse status (`SCREENING`, `INTERVIEW`, `OFFER`, `REJECTED`), interview date/time, meeting links, company/role, and HR screening questions; update or create the matching Kanban card; and draft a polite, context-accurate reply using profile data + Q&A Bank + Hybrid Gemini AI.
- **REQ-3.2**: IF a submitted prompt is off-topic (non-career/non-HR) or contains prompt-injection patterns, THE SYSTEM SHALL reject it locally with HTTP `400` without consuming Gemini API quota.

## 4. Anti-Abuse 7-Day Free Trial, Billing & Referral
- **REQ-4.1**: WHEN an `UNPAID` user who has never claimed a trial activates the 7-Day Free Trial (10 days when the user signed up through a referral), THE SYSTEM SHALL require a valid WhatsApp number, grant `TRIAL` tier (`3 apps/day`, `JS 2 · LI 2 · GL 2`, zero Gemini API burn) and bind the claim atomically to a salted SHA-256 key of the user's normalized WhatsApp number.
- **REQ-4.2**: WHILE a `TRIAL` user runs Autopilot, THE EXTENSION SHALL hash the logged-in portal identity with SHA-256 in the browser and verify it via `POST /api/bot/verify-portal-trial`, blocking duplicate trial usage on the same JobStreet/LinkedIn/Glints account with HTTP `403`.
- **REQ-4.3**: WHEN a user upgrades from a lower paid tier to a higher tier (`Gold Rp 49.000` → `Platinum Rp 99.000`; `VIP Rp 149.000` is announced but not on sale yet), THE SYSTEM SHALL charge the price difference with the current plan fully credited (`Rp 50.000`, minimum `Rp 1.000`), refuse downgrades and re-buying the active plan, derive the tier from an explicit plan table, enforce server-side prices against tampering, and credit the referrer with a `20%` cash commission plus `+10` bonus quota upon confirmation.
