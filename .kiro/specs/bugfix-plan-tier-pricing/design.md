# Design: plan names, trial lock, admin tier

## Root cause
`plan_name_to_tier` and `tier_for_plan` used substring tests ("pro" matched "Pro Autopilot"). `activate_user_trial` treated an empty normalised number as "no lock needed". `SetUserTier` passed the input through `normalize_tier`, which maps anything unknown to `UNPAID`.

## Fix
- `domain/billing.py`: `PLAN_TIERS` table, exact lookup; the unused "Pro Autopilot" plan removed. `tier_for_plan` falls back to the lowest paid tier for old invoices, never a higher one.
- `infrastructure/repositories/users.py`: `wa_required` result; `pg_advisory_xact_lock` on the claim key.
- `application/usecases/admin/console.py`: reject empty or unknown tier before normalising.
- `handlers/auth.py`: reset link from `settings.public_base_url`. `application/usecases/auth/login.py`: dummy-hash verification.

## Properties
- For any plan name in the catalog, the tier's price equals the catalog price.
- For any plan and any current tier, a successful quote charges more than 0 and at most the plan's list price, and never grants a tier the price does not cover.

## Tests
`tests/unit/test_review_fixes.py`: `test_every_plan_name_grants_the_tier_its_price_pays_for`, `test_cheap_plan_name_cannot_buy_platinum`, `test_admin_tier_change_rejects_empty_or_unknown_tier_instead_of_wiping_the_plan`. `tests/unit/test_properties.py`: `test_a_quote_never_grants_more_than_it_charges_for`. `tests/integration/test_repositories_more.py`: `test_trial_requires_a_valid_whatsapp_number` (fails on the pre-fix source). 1.3, 1.5 and 1.6 were verified by reading and by running the code; there is no automated test for the lock race, the reset host or the login timing.
