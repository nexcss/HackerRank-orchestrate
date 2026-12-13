# Ads Agent Spec vs. Code Review

- **Spec:** `code/agents/ads/spec.md`
- **Implementation:** `code/agents/ads/agent.py`
- **Unit Tests:** `code/tests/test_ads.py` (all 2 tests passed)
- **Sample Run:** `code/reports/ads_sample_run.md` (37/37 verified, 0 mismatches)

## Checklist
- [x] Proposes placements only for new ads or when `placement_changed=True`
- [x] Proposes nothing (`proposed_placements=[]`) for live ads with unchanged placement
- [x] Validates proposed placements against `BudgetAgent` when `budget_context` is provided
- [x] No raw SQL in agent code

**Gate Status:** **PASSED** — proceeding to Creative agent.
