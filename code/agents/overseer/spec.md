# Overseer Specification

## 1. Role & Ownership
Lean router, conflict resolver, and `output.csv` writer. Never runs SQL queries, metric arithmetic, creative inspection, or budget calculations directly.

## 2. Lifecycle Routing
- **New ad** (no delivery spend as of `as_of`): `BudgetAgent` (reserve ceiling) → `AdsAgent` (placement + creative direction) → `BudgetAgent` (validate & finalize).
- **Live ad** (delivery spend exists as of `as_of`): `BudgetAgent` (reserve test/edit costs) → `CreativeAgent` (inspection, edits, retention tests) → `BudgetAgent` (confirm spend & guardrail); `AdsAgent` consulted only if `placement_changed=True`.

## 3. Conflict Resolution
Sub-agents never resolve conflicts between themselves. The Overseer resolves conflicts against the client brief and request: if `BudgetAgent` vetoes any candidate allocation, the Overseer drops the vetoed allocation and leaves that budget in `unallocated_budget_usd`.

## 4. `output.csv` Contract
Exact header order:
`case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale`
Runs header order and `sum(allocations) + unallocated_budget_usd == budget_usd` (±$0.01) checks before writing.
