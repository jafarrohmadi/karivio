# Bugfix Requirements: UU PDP vault loses or leaks personal data

Status: fixed 3 Dec 2026. Written after the fix, from the reproduced defect. The regression tests named in `design.md` fail on the pre-fix source and pass now (checked 4 Dec).

## Introduction
The vault encrypts NIK, NPWP, bank account and other personal data with the user's PIN. Three paths could destroy that data or store it in plaintext.

## Current Behavior (Defect)
1.1 WHEN a profile is saved with a PIN that does not open the existing vault (a typo, or CV import with a wrong PIN) THEN the system re-encrypts the vault with the wrong PIN and the stored NIK, bank account and address are lost for good.
1.2 WHEN the locked view of a profile (where education and experience are shown as empty lists), or the view of a user who never created a vault, is saved back THEN the system overwrites the stored education and experience with empty lists.
1.3 WHEN a raw value such as an NPWP is typed while the vault is locked THEN the system writes it to the database in plaintext.
1.4 WHEN a PIN is saved with surrounding spaces THEN the system encrypts with the untrimmed PIN while unlock trims it, so the vault can no longer be opened.

## Expected Behavior (Correct)
2.1 WHEN a save uses a PIN that cannot decrypt the existing vault THEN the system SHALL reject it with `WrongVaultPinError` (403) and write nothing.
2.2 WHEN the saved profile has empty education or experience because the caller only saw the locked view THEN the system SHALL keep the stored lists.
2.3 WHEN a new raw sensitive value arrives while the vault is locked THEN the system SHALL refuse it with `VaultLockedError` and store nothing.
2.4 WHEN a PIN is used THEN the system SHALL trim it once, before it is saved or remembered, and remember it only after a successful save.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN the correct PIN is used THEN the system SHALL CONTINUE TO decrypt, update and re-encrypt sensitive fields.
3.2 WHEN a locked profile is saved with masked values only THEN the system SHALL CONTINUE TO keep the encrypted blob unchanged.
3.3 WHEN a user has no vault and sends no sensitive data THEN the system SHALL CONTINUE TO save the profile normally.
