# Tool Validation Report (37 Sample Cases)

- **Sample cases checked (`real-data`):** 37 (all 37 tuning + held-out IDs verified found in `dataset/sample_output.csv`, 0 not found)
- **Allocated `(ad_id, scope_id)` pairs checked (`real-data`):** 59
- **Mismatches found:** 0

## Judge Split Audit (`real-data`)
- **IDs in tuning (20) + held-out (17) lists found in `dataset/sample_output.csv`:** 37 / 37
- **IDs not found:** 0 (`case_636` and `case_637` are both present in `dataset/sample_output.csv`)
- **Valid IDs from `sample_output.csv` missing from lists:** 0
- **Result:** The earlier "all 37 IDs found" claim is **supported** by `dataset/sample_output.csv`.

## 1. End-to-End `ab_tests` Event Mapping (`real-data`)
- **Distinct `success_event` values in `marketing_requests.csv`:** 30
- **Exact matches in `outcome_reports.sqlite`:** 30 / 30 (`0` empty mappings)
- **`ab-test_01` (`case_01`, `as_of=2026-06-05`, `first_fulfilled_attributed_app_order`, `seven_day_uninstall_rate`):**
  - `arm_01` (`delivery_01`, `ad_13`): `cost_per_outcome = 6.0` (`72.0 / 12.0`, `final`), `seven_day_uninstall_rate = 12.0%` (`3.0 / 25.0`, `final`)
  - `arm_02` (`delivery_02`, `ad_12`): `cost_per_outcome = 9.0` (`72.0 / 8.0`, `final`), `seven_day_uninstall_rate = 4.0%` (`1.0 / 25.0`, `final`)
- **Non-default `secondary_metric` test (`case_41`, `ab-test_41`, `as_of=2026-12-12`, `confirmed_eligible_gift_claim`, `rejected_eligible_area_claim_rate`):**
  - `arm_01`: `spend_usd = 665.35`, `outcomes = 77.0`, `cost_per_outcome = 8.6409` (`final`), `rejected_eligible_area_claim_rate = 7.2727%` (`final`)
  - `arm_02`: `spend_usd = 665.35`, `outcomes = 175.0`, `cost_per_outcome = 3.802` (`final`), `rejected_eligible_area_claim_rate = 6.8627%` (`final`)
  - `get_ab_test_arms` does not hardcode `seven_day_uninstall_rate` (no code change needed).
  - Note: case_41 has one delivery row per arm (delivery_543 for arm_01, delivery_544 for arm_02). The result is valid for the join, but it is a single-observation check, not a statistical comparison.

## 2. Null Exposure Audit (`real-data`)
- **Primary metric (`outcome_reports.count IS NULL`):** 0 / 59 affected pairs.
- **Secondary metric (`secondary_reports.numerator IS NULL`):** 0 / 59 affected pairs.

## 3. Live vs. New Query (`real-data` + `synthetic`)
- **`real-data` (59 allocated pairs):** 59 `live`, 0 `new`, 0 conflicts with sample reasoning. 59/59 live is uninformative by construction, because the sample funds only proven ads. It does not show the query separates live from new cases.
- **`synthetic` new ad (`ad_13` in `scope_110` at `as_of=2026-05-01`, before `2026-05-26` delivery):** `is_live = False` → returns `new`.

## 4. Settlement & Cutoff Test Cases (`real-data` + `synthetic`)
1. **Normal `final` (`real-data`):** `get_primary_metric("case_01", "scope_110", "ad_13", "2026-06-05", ...)` → `status = "final"`, `value = 6.0`.
2. **Null `outcome_reports.count` (`real-data`):** `get_primary_metric` on null-count row → `status = "pending"`, `denominator = None` (excluded from sums).
3. **Null `secondary_reports.numerator` (`real-data`):** `get_secondary_metric` on null-numerator row → `status = "pending"`, `value = None` (excluded from guardrail checks).
4. **`settles_on > as_of` (`synthetic`):** synthetic only; no real row exists in `outcome_reports.sqlite` or `secondary_reports.sqlite` with non-null value and `settles_on > reported_on`. Synthetic check: `reported_on <= as_of` and `settles_on > as_of` with non-null value → `status = "partial_window"`.
5. **`excluded_by_cutoff` (`real-data` with forced `as_of`):** `get_primary_metric("case_01", "scope_110", "ad_13", "2026-05-01", ...)` → `status = "excluded_by_cutoff"`, `excluded_after_as_of = 1`.
6. **`unavailable` (`synthetic`):** `get_primary_metric("case_01", "scope_999999", "ad_999999", "2026-06-05", ...)` → `status = "unavailable"`, `excluded_after_as_of = 0`.

## 5. Ledger Veto & Release Tests (`real-data` + `synthetic`)
1. **`real-data` (`case_01`):** `budget_usd = 180.0`, `rollout_allocated_usd = 165.0`, `unallocated_budget_usd = 15.0`.
   - **Veto test (`synthetic` reservation on `real-data` rollout):** reserving `25.0 > 15.0` → `165.0 + 25.0 = 190.0 > 180.0` → `status = "vetoed"`.
   - **Release test:** releasing rejected reservation back to `0.0` restores committed total to `165.0`.
2. **`synthetic`:** `budget_usd = 100.0`, `rollout = 60.0`, `reserved_test = 40.0`, `reserved_edit = 10.0` → `status = "vetoed"`; releasing `reserved_test = 30.0` restores balance to `70.0`.
