---
inclusion: fileMatch
fileMatchPattern: ["tests/**", "**/test_*.py"]
---
# Karivio — Testing Conventions

## Layers
- `tests/unit/` (fast, no database): domain rules, use cases with fakes, parsers, templates. Run `./venv/bin/python -m pytest -q tests/unit`.
- `tests/integration/` (PostgreSQL, scratch schema): repositories, migrations, erasure. Run `./venv/bin/python -m pytest -q tests/integration`.
- End to end: `KARIVIO_TEST_URL=http://127.0.0.1:<port> ./venv/bin/python scripts/run_e2e.py` (34 cases, Playwright desktop 1440 px and mobile 390 px, 0 JS errors). It creates a temporary admin and deletes it. Port 8000 is often taken by another dev server, so start Karivio on a free port.
- `make check`: strict Python compile (`-W error`) and `node --check` on the extension.

## Fixing a bug
1. Reproduce it first with a failing test. Name the test after the behaviour (`test_status_never_moves_backwards`), not the bug id.
2. Fix with the smallest change. Do not widen the scope.
3. If the function is pure and parses untrusted input or guards money, quota or order, add a property. Hypothesis found the rupiah-with-cents bug (`Rp 8.000.000,00` read as 100x) that example tests missed.
4. A test for a loop, hang or memory bomb must run the code in a child process with a timeout (see `tests/unit/test_hardening_regressions.py`), so a regression fails the test instead of hanging the suite.
5. Write a bugfix spec in `.kiro/specs/bugfix-*/` for anything that touched money, personal data or security.

## Do not
- Do not add a test whose result depends on randomness without a bound on its failure probability (the old invoice test drew 20,000 values from 16^8 and failed 4.6% of runs).
- Do not weaken or delete a test to make a change pass. Say why the expectation changed.
