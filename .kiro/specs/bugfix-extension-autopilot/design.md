# Design: extension answers, caps and sign-in

Files: `extension/background.js`, `content.js`, `sidepanel.js`, `sidepanel.html`, `popup.js`.

- `apiFetch` moves to the next backend only on a network error; an HTTP error throws `API <status>: <detail>`.
- `isKarivioAuthenticated` returns `true`, `false` or `null`; `forceLogout` revokes the token server-side first.
- `processNext` stops on `null`, fails closed when the Shield checks throw, and re-reads `runId` and `active` before `tabs.create`.
- `HITL_CONTINUE` takes a `status`; the side panel has two buttons and saves a typed answer to the Q&A bank.
- `runAutofill` collects free-text AI questions in `deferredAi` and answers them after the select, radio and custom-dropdown passes.
- Glints reads `karivio_review_before_send`, excludes "lanjut" and "next" from the submit match, and waits for a success message.
- The side panel builds the per-portal quota with DOM nodes (no `innerHTML`).

## Gaps
No automated JavaScript tests exist for the extension. The open items are in `tasks.md`.
