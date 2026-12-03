# Design: vault data loss

## Root cause
- `VaultedProfileStore.save` encrypted whatever PIN it received without first proving it opened the old blob.
- `get` returns `education: []` and `experiences: []` when `is_locked`, and `is_locked` was `not vault_unlocked`, which is also true for users who never set up a vault. `save` wrote those placeholders back.
- The locked branch only masked values that were empty or already masked, so a raw value passed through.
- `SaveProfile` stored the PIN in the keyring before saving, and did not strip it.

## Fix
- `infrastructure/profile_vault.py`: decrypt the old blob first and raise `WrongVaultPinError` when it fails; keep stored lists when the view was locked; raise `VaultLockedError` for a new raw sensitive value while locked.
- `application/usecases/profile/profile.py`: strip the PIN once and call the keyring only after a successful save.
- `application/usecases/profile/import_cv.py`: check the PIN before parsing, so the CV text is not sent to Gemini for nothing.

## Properties
- For any stored vault and any PIN that does not open it, a save leaves the stored secrets decryptable with the original PIN.
- For any profile view that was produced while locked, saving it leaves the stored education and experience unchanged.

## Tests
`tests/unit/test_hardening_regressions.py`: `test_a_wrong_pin_cannot_rekey_and_destroy_the_vault`, `test_saving_the_locked_view_keeps_education_and_experience`, `test_a_user_without_a_vault_does_not_lose_their_lists_on_save`, `test_new_personal_data_typed_while_locked_is_refused_not_stored_in_plaintext`. Existing: `tests/unit/profile/test_profile.py`.
