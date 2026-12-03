# Bugfix Requirements: extension answers, caps and sign-in

Status: fixed 3 to 4 Dec 2026. Written after the fix. There are no JavaScript unit tests; these were verified in the recorded demo, by `node --check` and by `web-ext lint` (0 errors).

## Current Behavior (Defect)
1.1 WHEN the extension asks AI for a screening answer THEN it calls `/api/questions/ai-draft`, which does not exist (404), so no AI answer ever arrives; the side panel also sends no credentials.
1.2 WHEN Copilot review is on (the default) and the user presses the continue button THEN the job is recorded as skipped, so it never counts toward the session, the caps or the tracker.
1.3 WHEN the server answers 502 or 429 during a deploy THEN the extension logs out and deletes the token.
1.4 WHEN `/api/bot/safety` fails THEN Autopilot goes on without checking the quota or caps.
1.5 WHEN a request gets an HTTP error THEN it is retried on the next backend, so a POST can run twice.
1.6 WHEN Autopilot is started twice, or Stop is pressed during a network check THEN two chains run, or a tab is still opened.
1.7 WHEN a free-text question waits on a slow AI answer THEN the radio and select fields after it stay empty.
1.8 WHEN the user signs out THEN the bearer token stays valid on the server.
1.9 WHEN Glints shows a "Lanjut" step button THEN the job is reported as applied without a success message.

## Expected Behavior (Correct)
2.1 WHEN the extension needs an AI answer THEN it SHALL call `/api/ai/draft-question` with credentials.
2.2 WHEN the user confirms in Copilot review THEN the extension SHALL offer "Sudah Terkirim" (counts as applied) and "Lewati" (skip).
2.3 WHEN the server cannot be reached or answers 5xx THEN the extension SHALL pause Autopilot and keep the token; only an explicit "not authenticated" logs out.
2.4 WHEN the quota or caps cannot be fetched THEN the extension SHALL stop.
2.5 WHEN an HTTP error comes back THEN the extension SHALL throw it with its status and detail and SHALL NOT retry another backend.
2.6 WHEN Autopilot starts THEN it SHALL carry a `runId`, old loops SHALL exit, and `processNext` SHALL re-check `active` before opening a tab.
2.7 WHEN a form is autofilled THEN rule-based fields SHALL be filled first and AI-answered text last.
2.8 WHEN the user signs out THEN the extension SHALL revoke the bearer token on the server.
2.9 WHEN Glints is submitted THEN the extension SHALL honour review mode and report applied only after a success message.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN the session is valid and the caps allow it THEN Autopilot SHALL CONTINUE TO open, fill and record jobs with the 30-60 s pacing.
3.2 WHEN a red flag or a salary below the floor is found THEN the extension SHALL CONTINUE TO skip the job.
