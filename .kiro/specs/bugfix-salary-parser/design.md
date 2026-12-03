# Design: salary parser

One pure function, `domain.bot.parse_salary_int`, is used by job discovery (`domain/jobs.py`), the HR reply (`services/hr_message.py`), interview prep and the Autopilot salary floor. `cap_daily_quota` bounds the quota by the plan.

## Properties
- For any n in 0..999.999.999, `Rp {n with dots}` and `{n with dots},00` parse back to n.
- For any low <= high, `Rp {low} - Rp {high}` parses to low.
- For any n in 1..500, `{n}juta` parses to n * 1.000.000.
- For any text, the result is never negative and never raises.
- For any requested quota and any plan, the result is at most the plan and at least min(5, plan).

## Tests
`tests/unit/test_properties.py`: `test_formatted_rupiah_parses_back_to_the_same_number`, `test_rupiah_with_cents_parses_to_whole_rupiah` (the one that found 1.3), `test_a_range_gives_its_lower_end`, `test_juta_multiplies_by_a_million`, `test_salary_parser_never_fails_or_goes_negative`, `test_daily_quota_setting_stays_within_the_plan`. `tests/unit/bot/test_bot.py` keeps the example cases.
