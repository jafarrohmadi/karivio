# Bugfix Requirements: salary text is read as the wrong number

Status: fixed 3 to 4 Dec 2026. The cents case was found by a property-based test, not by the review.

## Current Behavior (Defect)
1.1 WHEN a salary is a range ("Rp 8.000.000 - 10.000.000") THEN the system joins every digit and reads 800000010000000, so job discovery returns nothing and the HR reply prints an absurd amount.
1.2 WHEN a salary is written "8 juta" or "8jt" THEN the system reads 8, so the salary filter is silently off.
1.3 WHEN a salary has cents ("Rp 8.000.000,00") THEN the system reads 800.000.000, which is 100 times the salary.
1.4 WHEN a user sets a daily quota below the plan minimum THEN the system raises a 3-per-day trial to 5.

## Expected Behavior (Correct)
2.1 WHEN a range is given THEN the system SHALL use its lower end.
2.2 WHEN "juta" or "jt" follows a number THEN the system SHALL multiply by 1.000.000.
2.3 WHEN the last group has one or two digits after a separator THEN the system SHALL treat it as cents and drop it.
2.4 WHEN a daily quota is set THEN the system SHALL never exceed the plan.

## Unchanged Behavior (Regression Prevention)
3.1 WHEN a salary is a plain number or "Rp 8.000.000" THEN the system SHALL CONTINUE TO return that number.
3.2 WHEN the input is empty or has no digits THEN the system SHALL CONTINUE TO return 0.
