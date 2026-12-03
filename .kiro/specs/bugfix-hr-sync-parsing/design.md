# Design: HR sync parsing

## Root cause
`parse_hr_message` defaulted `status = "INTERVIEW"`, `SyncHrMessage` called `update_status` without a stage guard, `find_matching_application` used substring tests, and the date and time regexes were tried in the wrong order and without validation.

## Fix
- `services/hr_message.py`: default `APPLIED` ("no change"), `_parse_message_date`, `_parse_message_time` (returns the zone), a strict meeting-link regex.
- `domain/tracker.py`: `next_status`, `_PLACEHOLDER_COMPANIES`, whole-name matching, the zone in `build_sync_note`.
- `application/usecases/tracker/ai.py`: uses `next_status`.

## Properties
- For any card stage and any incoming stage, the result is one of the two, never lower than the current stage (a rejection excepted), and applying the same message twice changes nothing more.
- For any text, a parsed date is a real calendar date and a parsed time is a real clock time with a zone in {WIB, WITA, WIT}.
- For any date in 2026 to 2030, written in Indonesian, English, `DD/MM/YYYY`, `DD.MM.YYYY` or ISO, the parser returns that date.

## Tests
`tests/unit/test_review_fixes.py` (`test_plain_acknowledgement_is_not_an_interview`, `test_application_received_is_not_an_offer`, `test_written_date_wins_over_iso_send_date_and_zone_is_kept`, `test_gpa_is_not_read_as_a_time_and_dotted_dates_parse`, `test_invalid_calendar_date_is_dropped`, `test_lookalike_meeting_domain_is_ignored_and_schemeless_meet_link_is_found`, `test_status_never_moves_backwards`, `test_placeholder_company_and_partial_words_do_not_match_hr_messages`). `tests/unit/test_properties.py` (`test_hr_sync_never_moves_a_card_backwards`, `test_applying_the_same_message_twice_changes_nothing_more`, `test_any_parsed_date_is_a_real_calendar_date`, `test_any_parsed_time_is_a_real_clock_time`, `test_written_interview_dates_parse_back_exactly`, `test_interview_times_parse_back_with_their_zone`).
