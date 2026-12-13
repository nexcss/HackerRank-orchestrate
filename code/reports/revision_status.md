# Revision Status Report

| Item | Status | Notes |
| --- | --- | --- |
| 1. Verify judge split IDs | **done** | All 37 IDs (20 tuning + 17 held-out) verified found in `dataset/sample_output.csv` (0 not found). |
| 2. Real `outcome_reports` `settles_on > reported_on` | **partial** | defined in architecture §3 and labeled as not exercised on real data; no real row exists. |
| 3. `excluded_by_cutoff`, `unavailable`, `final` | **done** | Rewrote `excluded_by_cutoff` in `architecture.md` §3 and verified all three statuses. |
| 4. Synthetic `new` ad test | **done** | Asserted `new` for `ad_13` in `scope_110` at `as_of=2026-05-01`. |
| 5. Ledger veto & release on real sample case | **done** | Tested on `case_01` (`budget=180.0`, `rollout=165.0`, `unalloc=15.0`) + synthetic numbers. |
| 6. `ab_tests` comparison end-to-end | **done** | Fixed `comparison_id`/`arm_id` in `metrics.py`; verified `ab-test_01` arm values and secondary metrics. |
| 7. Label tests `real-data` vs `synthetic` | **done** | Labeled every test in `tool_validation.md`. |
| 8. Write `revision_status.md` | **done** | Recorded all items above. |
| Step 1: Judge split | **done** | sample_output.csv and sample_marketing_requests.csv contain the same 37 unique IDs (case_01–case_35, case_636, case_637); none appear in marketing_requests.csv. Split regenerated with random.Random(42).shuffle on sorted IDs; disjointness and coverage asserted. Matches architecture.md §5. |
| Step 4: `ab_tests` non-default metric | **done** | Tested `case_41` (`ab-test_41`) with `rejected_eligible_area_claim_rate`; recorded both arms' spend, outcomes, CPO, and secondary values/statuses. |
| Step 2: `case_41` spend verification | **done** | `arm_01` (`delivery_543`, 1 row, 0 after `2026-12-12`, `spend_usd=665.35`); `arm_02` (`delivery_544`, 1 row, 0 after `2026-12-12`, `spend_usd=665.35`); both match `665.35`. |
| `case_41` caveat | **done** | Added single-observation caveat under `case_41` in `tool_validation.md`. |
