---
inclusion: fileMatch
fileMatchPattern: "extension/**"
---
# Karivio — Browser Extension Rules (MV3, Chrome and Firefox)

- One source in `extension/`. The Firefox build is generated (`make ext-firefox`, `core/extension_package.py`), never edited by hand. Any API that Firefox lacks (`sidePanel`) must be called with `?.`.
- Production zips: `make ext-prod DOMAIN=https://karivio.crediq.id`. The Firefox manifest declares `data_collection_permissions` and needs Firefox 140+ (Android 142+). Keep that list true to what the extension sends.
- No `innerHTML` with dynamic text: build DOM nodes or use `textContent` (addons.mozilla.org review flags `innerHTML`).
- Every `chrome.runtime.onMessage` handler that returns `true` must always call `sendResponse`, including on error (`.catch`).
- `apiFetch` (background.js): only a network error moves on to the next backend. An HTTP error is the server's answer, so throw it with `status` and `detail`. Never retry a POST on another backend.
- Authentication is tri-state: `true` signed in, `false` the server says the session is gone, `null` could not tell. Only `false` may log out; `null` pauses Autopilot.
- Shield checks (daily quota, per-portal caps, trial lock) fail closed: if the numbers cannot be fetched, stop.
- Autopilot state carries a `runId`; loops and delayed callbacks must exit when it changes, and `processNext` re-checks `active` right before opening a tab.
- Autofill fills rule-based fields first and answers free-text questions with the Q&A bank or AI last, so a slow AI reply never blocks radio or select fields.
- Copilot review mode must let the user record "sent" or "skip" (`HITL_CONTINUE` with `status`), so sent applications count toward caps and the tracker.
- Daily caps, per-portal caps and the portal trial lock are enforced only in the extension today. Moving them to the server is an open item in `.kiro/specs/code-review-hardening/tasks.md`.
