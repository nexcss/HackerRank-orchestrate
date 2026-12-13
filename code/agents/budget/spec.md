# Budget Agent Specification

## 1. Role & Ownership
Gate and ledger owner. Enforces `case_scopes` eligibility, `ad_limits.max_spend_usd` spend caps, `as_of` cutoffs, settlement status (`final` vs `pending`/`partial_window`/`unavailable`/`excluded_by_cutoff`), secondary guardrail limits, evidence thresholds, and the 7-field ledger.

## 2. Inputs
- `case_id: str`
- `budget_usd: float`
- `as_of: str`
- `question: str`
- `success_event: str`
- `objective: str`
- `secondary_metric: str`
- `secondary_operator: str`
- `secondary_limit_pct: float`
- `candidate_allocations: list[dict]` (`ad_id`, `scope_id`, `amount_usd`)
- `reserved_test_usd: float = 0.0`
- `reserved_edit_usd: float = 0.0`
- `extracted_threshold: dict | None = None` (`threshold_type`, `value`, `source_span`)

## 3. Outputs (Fixed Handoff Object)
```json
{
  "agent": "budget",
  "case_id": "...",
  "as_of": "YYYY-MM-DD",
  "ids": {"scope_ids": [], "ad_ids": []},
  "metric_values": {},
  "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
  "ledger": {
    "case_id": "...",
    "budget_usd": 0.0,
    "reserved_test_usd": 0.0,
    "reserved_edit_usd": 0.0,
    "rollout_allocated_usd": 0.0,
    "unallocated_budget_usd": 0.0,
    "status": "approved | vetoed | needs-review"
  },
  "status": "approved | vetoed | needs-review",
  "reasons": []
}
```

## 4. Tools Permitted & Forbidden
- **May call:** `code/tools/metrics.py` (`get_case_scopes`, `get_ad_limits`, `get_primary_metric`, `get_secondary_metric`), and its own model call for threshold extraction from `question`.
- **May NOT call:** Raw SQLite queries (`sqlite3.connect`), media inspection, or `ab_tests` / `video_segment_metrics` directly.

## 5. Failure Modes & Veto Rules
- `source_span` of extracted threshold is not a substring of `question` → `vetoed`.
- Any candidate `scope_id` is missing or `eligible != 1` → `vetoed`.
- Any candidate `amount_usd > case_scopes.max_spend_usd` or `> ad_limits.max_spend_usd` → `vetoed`.
- `rollout_allocated_usd + reserved_test_usd + reserved_edit_usd > budget_usd` → `vetoed`.
- Secondary metric status is not `final`, or violates `secondary_operator` `secondary_limit_pct` → `vetoed`.
- Primary metric status is not `final`, or confirmed outcomes `< threshold.value` → `vetoed`.
- Rejected test reservation is released back (`reserved_test_usd = 0.0`) and logged.
