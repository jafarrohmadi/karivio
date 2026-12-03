# Design: untrusted files

## Fix
- `core/cv_parser.py`: size check from the zip header and from the bytes actually read (`_MAX_DOCX_XML_BYTES`).
- `core/excel_filler.py`: `seen_difat` set and bounds in both DIFAT loops; the SST reader advances to the next chunk when fewer bytes than one character remain; `_MAX_MERGE_CELLS` for `.xls` merges; `_guard_xlsx_archive` for `.xlsx` (uncompressed size and merged ranges); `keep_vba` for `.xlsm`.
- `infrastructure/adapters/forms.py`: `save_upload(..., max_bytes)` copies in 64 KB chunks and stops at the limit.
- `core/recap_exporter.py`: `spreadsheet_safe`; exports use random temp files that are deleted after download.

## Properties
- For any text, `spreadsheet_safe` never returns a string that starts with a formula character (except the placeholder "-"), and only ever adds one leading quote.

## Tests
`tests/unit/test_hardening_regressions.py`: `test_docx_zip_bomb_is_refused_before_it_is_inflated`, `test_xlsx_with_a_gigantic_merged_range_is_rejected`, `test_xls_with_a_lone_trailing_utf16_byte_does_not_loop_forever`, `test_xls_with_a_cyclic_difat_chain_is_rejected_not_looped` (the two `.xls` tests run the loader in a child process with a 10 s timeout, built with `tests/unit/xls_builder.py`). `tests/unit/test_properties.py`: `test_no_exported_cell_can_start_a_formula`, `test_sanitizer_only_prefixes_and_never_loses_text`. The streamed upload cap (1.5) is covered by the existing forms use-case tests only.
