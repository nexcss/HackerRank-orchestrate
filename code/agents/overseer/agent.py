"""Overseer: lifecycle router, conflict resolver, and output.csv writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from agents.ads import AdsAgent
from agents.budget import BudgetAgent, release_test_reservation
from agents.creative import CreativeAgent
from tools import get_case_scopes, get_primary_metric, get_secondary_metric

OUTPUT_COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


class Overseer:
    """Routes between Budget, Ads, and Creative agents and writes output.csv."""

    def __init__(self) -> None:
        self.budget_agent = BudgetAgent()
        self.ads_agent = AdsAgent()
        self.creative_agent = CreativeAgent()

    def run_case(
        self,
        req: dict[str, Any],
        *,
        candidate_ads: list[str] | None = None,
        placement_changed: bool = False,
    ) -> dict[str, Any]:
        case_id = str(req["case_id"])
        as_of = str(req["as_of"])
        budget_usd = float(req["budget_usd"])
        question = str(req["question"])
        success_event = str(req["success_event"])
        objective = str(req["objective"])
        secondary_metric = str(req["secondary_metric"])
        secondary_operator = str(req["secondary_operator"])
        secondary_limit_pct = float(req["secondary_limit_pct"])

        scopes_df = get_case_scopes(case_id)
        eligible_scopes = scopes_df[scopes_df["eligible"] == 1] if not scopes_df.empty else scopes_df

        # Discover candidate (ad_id, scope_id) pairs from eligible scopes
        approved_allocs: list[dict[str, Any]] = []
        decision_metrics: list[dict[str, Any]] = []
        creative_recs: list[dict[str, Any]] = []
        comparisons: list[dict[str, Any]] = []
        evidence_refs: list[dict[str, Any]] = []

        remaining_budget = budget_usd
        for _, srow in eligible_scopes.iterrows():
            sid = str(srow["scope_id"])
            scope_cap = float(srow["max_spend_usd"]) if pd.notna(srow.get("max_spend_usd")) else remaining_budget
            for aid in (candidate_ads or []):
                if remaining_budget <= 0:
                    break
                alloc_amt = min(remaining_budget, scope_cap)
                if alloc_amt <= 0:
                    continue

                # Check live vs new via primary metric status
                pm = get_primary_metric(case_id, sid, aid, as_of, success_event, objective)
                is_live = pm["status"] in {"final", "partial_window", "pending"}

                if is_live:
                    # Live ad lifecycle: Budget -> Creative -> Budget (Ads only if placement_changed)
                    c_res = self.creative_agent.analyze(
                        case_id=case_id,
                        ad_id=aid,
                        as_of=as_of,
                        success_event=success_event,
                        secondary_metric=secondary_metric,
                    )
                    if placement_changed:
                        self.ads_agent.propose(
                            case_id=case_id,
                            ad_id=aid,
                            scope_id=sid,
                            as_of=as_of,
                            success_event=success_event,
                            objective=objective,
                            placement_changed=True,
                        )
                    b_res = self.budget_agent.evaluate(
                        case_id=case_id,
                        budget_usd=remaining_budget,
                        as_of=as_of,
                        question=question,
                        success_event=success_event,
                        objective=objective,
                        secondary_metric=secondary_metric,
                        secondary_operator=secondary_operator,
                        secondary_limit_pct=secondary_limit_pct,
                        candidate_allocations=[{"ad_id": aid, "scope_id": sid, "amount_usd": alloc_amt}],
                    )
                    if b_res["status"] == "approved" and c_res["status"] == "approved":
                        approved_allocs.append(
                            {"ad_variant_id": aid, "scope": sid, "allocation_usd": round(alloc_amt, 2)}
                        )
                        remaining_budget = round(remaining_budget - alloc_amt, 2)
                        decision_metrics.append(b_res["metric_values"][f"{aid}@{sid}"])
                        evidence_refs.append({"source_id": f"{aid}@{sid}", "note": f"final as of {as_of}"})
                    elif c_res["status"] == "vetoed":
                        release_test_reservation(b_res["ledger"], reason="creative_vetoed")
                else:
                    # New ad lifecycle: Budget -> Ads -> Budget
                    self.ads_agent.propose(
                        case_id=case_id,
                        ad_id=aid,
                        scope_id=sid,
                        as_of=as_of,
                        success_event=success_event,
                        objective=objective,
                        placement_changed=False,
                    )
                    # New ads have no proven outcomes as of as_of -> remain unallocated

        rollout_sum = round(sum(a["allocation_usd"] for a in approved_allocs), 2)
        unallocated = round(budget_usd - rollout_sum, 2)
        rationale = (
            f"Allocated ${rollout_sum:.2f} across {len(approved_allocs)} eligible placement(s) "
            f"with ${unallocated:.2f} unallocated out of ${budget_usd:.2f} as of {as_of}."
        )

        return {
            "case_id": case_id,
            "allocations_json": json.dumps(approved_allocs),
            "unallocated_budget_usd": unallocated,
            "decision_metrics_json": json.dumps(decision_metrics),
            "creative_recommendations_json": json.dumps(creative_recs),
            "comparisons_json": json.dumps(comparisons),
            "evidence_refs_json": json.dumps(evidence_refs),
            "rationale": rationale,
        }

    def write_output_csv(self, rows: list[dict[str, Any]], out_path: Path, budgets_by_case: dict[str, float]) -> None:
        """Validate header order and budget-sum invariant before writing output.csv."""
        df = pd.DataFrame(rows, columns=OUTPUT_COLUMNS)
        if list(df.columns) != OUTPUT_COLUMNS:
            raise ValueError(f"Header mismatch: {list(df.columns)} != {OUTPUT_COLUMNS}")
        for _, r in df.iterrows():
            cid = r["case_id"]
            allocs = json.loads(r["allocations_json"])
            alloc_sum = sum(float(a["allocation_usd"]) for a in allocs)
            unalloc = float(r["unallocated_budget_usd"])
            if abs((alloc_sum + unalloc) - budgets_by_case[cid]) > 0.01:
                raise ValueError(f"Budget sum mismatch for {cid}: {alloc_sum} + {unalloc} != {budgets_by_case[cid]}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out_path, index=False)
