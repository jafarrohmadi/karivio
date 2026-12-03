# Bugfix Requirements: crafted files hang or exhaust the server

Status: fixed 3 Dec 2026. Written after the fix. The regression tests fail on the pre-fix source and pass now (checked 4 Dec).

## Current Behavior (Defect)
1.1 WHEN a 400 KB `.docx` holds a 16 MB-plus `document.xml` THEN the system inflates it fully (about 1.7 GB of memory).
1.2 WHEN a `.xls` has a UTF-16 string with one byte left in its chunk THEN the SST reader loops forever.
1.3 WHEN a `.xls` DIFAT chain points back at itself THEN the loader loops forever.
1.4 WHEN a 5 KB `.xlsx` declares a merged range of a million cells THEN openpyxl builds an object per cell (about 400 MB).
1.5 WHEN an upload is larger than the limit THEN the system writes all of it to disk before checking the size.
1.6 WHEN a spreadsheet export contains a title that starts with `=`, `+`, `-` or `@` THEN Excel runs it as a formula.

## Expected Behavior (Correct)
2.1 WHEN a DOCX part is larger than 15 MB inflated THEN the system SHALL refuse it before reading it fully.
2.2 WHEN an SST or DIFAT structure is cyclic or truncated THEN the system SHALL stop with an error.
2.3 WHEN a merged range exceeds the limit THEN the system SHALL reject the file before loading it.
2.4 WHEN an upload exceeds the limit THEN the system SHALL stop writing one byte past it.
2.5 WHEN a cell value starts with a formula character THEN the system SHALL prefix it with a quote.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN a normal DOCX, `.xls` or `.xlsx` biodata form is uploaded THEN the system SHALL CONTINUE TO read and fill it.
3.2 WHEN a cell holds the placeholder "-" THEN the system SHALL CONTINUE TO write it unchanged.
