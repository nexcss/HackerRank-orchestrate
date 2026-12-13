# Ads Agent Specification

## 1. Role & Ownership
Owns placement selection (`country`, `region`, `audience`, `platform`, `channel`, `device`, `os`, `language`, `age_band`) and creative direction **only** for new ads (no delivery spend as of `as_of`) or when a live ad's placement changes. Every proposed placement must pass `BudgetAgent` validation before being returned.

## 2. Inputs
- `case_id: str`
- `ad_id: str`
- `scope_id: str`
- `as_of: str`
- `placement_changed: bool = False`
- `budget_context: dict | None = None` (optional `BudgetAgent.evaluate` kwargs)

## 3. Outputs (Fixed Handoff Object)
```json
{
  "agent": "ads",
  "case_id": "...",
  "as_of": "YYYY-MM-DD",
  "ids": {"scope_ids": [], "ad_ids": []},
  "metric_values": {},
  "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
  "proposed_placements": [],
  "creative_direction": null,
  "status": "approved | vetoed | needs-review",
  "reasons": []
}
```

## 4. Tools Permitted & Forbidden
- **May call:** `code/tools/metrics.py` (`get_case_scopes`, `get_primary_metric`), `BudgetAgent.evaluate`.
- **May NOT call:** Raw SQLite queries (`sqlite3.connect`), media inspection, or `ab_tests` / `video_segment_metrics`.

## 5. Failure Modes
- Live ad with `placement_changed=False` → returns `proposed_placements = []`, `status = "approved"`, reason `"live_ad_placement_unchanged"`.
- No eligible scopes in `case_scopes` → returns `status = "vetoed"`, reason `"no_eligible_scopes"`.
- Proposed placement fails `BudgetAgent` validation → filtered out; if none remain, `status = "vetoed"`.
