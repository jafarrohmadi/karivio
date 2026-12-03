# Bugfix Requirements: plan names, trial lock and admin tier change

Status: fixed 3 Dec 2026. Written after the fix, from the reproduced defects.

## Introduction
Money and access rules were decided by guessing from strings or by skipping a check.

## Current Behavior (Defect)
1.1 WHEN a plan name contains "pro" (the catalog had "Pro Autopilot" at Rp 49.000) THEN the system grants the Platinum tier, and an upgrade from Gold costs the Rp 1.000 minimum.
1.2 WHEN a user activates the free trial without a valid WhatsApp number THEN the system grants the trial and the `wa:<sha256>` claim is never created.
1.3 WHEN two accounts activate the trial with the same number at the same moment THEN both can pass the claim check.
1.4 WHEN an admin sends an empty or misspelled tier THEN the system normalises it to `UNPAID` and wipes the user's plan.
1.5 WHEN a password reset is requested THEN the emailed link is built from the client's `Host` header.
1.6 WHEN the email is unknown THEN login returns about 44 ms faster than for a wrong password, which reveals registered emails.

## Expected Behavior (Correct)
2.1 WHEN a plan is quoted or confirmed THEN the system SHALL read its tier from the explicit `PLAN_TIERS` table, and reject unknown names.
2.2 WHEN the trial is activated THEN the system SHALL require a valid normalised WhatsApp number (`wa_required` otherwise).
2.3 WHEN trial claims race on one number THEN the system SHALL serialise them with a transaction-scoped advisory lock.
2.4 WHEN an admin sets a tier THEN the system SHALL reject an empty or unknown value with a validation error.
2.5 WHEN a reset link is built THEN the system SHALL use `PUBLIC_BASE_URL`.
2.6 WHEN the email is unknown THEN the system SHALL still verify a dummy hash so both paths cost the same.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN a Gold user upgrades to Platinum THEN the system SHALL CONTINUE TO charge Rp 50.000, and refuse downgrades and re-buying the active plan.
3.2 WHEN a paid user tries to claim a trial THEN the system SHALL CONTINUE TO answer `already_claimed`.
3.3 WHEN an admin sets `UNPAID` or a valid tier THEN the system SHALL CONTINUE TO apply it with the right expiry.
