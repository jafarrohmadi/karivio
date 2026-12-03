# Tasks: vault data loss
- [x] 1. Reproduce 1.1 to 1.3 against the real store and repository with an in-memory table
- [x] 2. Add the four regression tests (they fail on the pre-fix source)
- [x] 3. Wrong-PIN guard, list preservation, locked-write refusal
- [x] 4. Trim the PIN once; remember it only after a successful save
- [x] 5. Check the PIN before the CV is parsed
- [ ] 6. Rate-limit PIN attempts (open: `/api/profile/vault/unlock` has no limit)
