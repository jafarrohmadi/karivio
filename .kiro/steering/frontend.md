---
inclusion: fileMatch
fileMatchPattern: ["templates/**", "static/**", "core/*_page*.py"]
---
# Karivio — Web UI Rules (landing, dashboard, auth pages)

- Brand and type are in `product.md` (Electric Indigo `#5B4DFB`, Plus Jakarta Sans, JetBrains Mono). Do not introduce another accent colour.
- Bilingual by default. Public pages exist in `ID` and `EN` (`landing_id.html` / `landing_en.html`, `/en/...`). Dashboard English strings live in `templates/pages/dashboard_i18n_en.json`; add the key there for every new Indonesian string. Keep that JSON valid (`json.loads`).
- Escape everything that comes from outside (job titles, company names, HR text, log lines) with `escapeHtml`. A value placed inside an inline handler (`onclick="fn(...)"`) must go through `jsArg(value)` (`escapeHtml(JSON.stringify(v))`), because HTML entities are decoded before the JavaScript runs.
- A fetch that is not `res.ok` is an error. Roll back any optimistic UI change (the Kanban move does).
- Layout targets: desktop 1440 px with 0 px topbar/content offset, mobile 390 px with 0 px horizontal overflow. Landing pages stay under 150 KB each; images go in `static/landing/*.webp`, not inline.
- The landing hero keeps its decorative scenery, orbs and scan line. They are `aria-hidden`, and motion is switched off for `prefers-reduced-motion`.
- Demo data, placeholders and screenshots use fictional employers only. `tests/unit/test_templates.py` fails if a real brand returns.
