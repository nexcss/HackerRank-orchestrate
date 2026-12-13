"""Overseer: lifecycle router, conflict resolver, and output.csv writer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from agents.ads import AdsAgent
from agents.budget import BudgetAgent, release_test_reservation
from agents.creative import CreativeAgent
from llm import DEFAULT_TEXT_MODEL, DEFAULT_VISION_MODEL
from tools import (
    get_ad_limits,
    get_candidate_ads,
    get_case_scopes,
    get_deliveries_and_comparisons,
    is_ad_live,
)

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

    def __init__(
        self,
        use_model_threshold: bool = True,
        use_vlm: bool = True,
        text_model: str = DEFAULT_TEXT_MODEL,
        vision_model: str = DEFAULT_VISION_MODEL,
    ) -> None:
        self.budget_agent = BudgetAgent(use_model_threshold=use_model_threshold, model=text_model)
        self.ads_agent = AdsAgent()
        self.creative_agent = CreativeAgent(use_vlm=use_vlm, model_name=vision_model)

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

        extracted_threshold = (
            self.budget_agent.extract_threshold(question, case_id=case_id)
            if self.budget_agent.use_model_threshold
            else None
        )

        scopes_df = get_case_scopes(case_id)
        eligible_scopes = scopes_df[scopes_df["eligible"] == 1] if not scopes_df.empty else scopes_df
        cand_by_scope = get_candidate_ads(case_id)

        approved_allocs: list[dict[str, Any]] = []
        decision_metrics: list[dict[str, Any]] = []
        creative_recs: list[dict[str, Any]] = []
        comparisons: list[dict[str, Any]] = []
        evidence_refs: list[dict[str, Any]] = []
        seen_comparisons: set[str] = set()
        pm_statuses: list[str] = []
        sm_statuses: list[str] = []
        guardrail_passed = True

        remaining_budget = budget_usd
        for _, srow in eligible_scopes.iterrows():
            sid = str(srow["scope_id"])
            scope_cap = float(srow["max_spend_usd"]) if pd.notna(srow.get("max_spend_usd")) else remaining_budget
            ads_for_scope = candidate_ads if candidate_ads is not None else cand_by_scope.get(sid, [])

            for aid in ads_for_scope:
                if remaining_budget <= 0:
                    break

                # Apply min(case_scopes.max_spend_usd, ad_limits.max_spend_usd)
                ad_cap = scope_cap
                lim_df = get_ad_limits(aid, sid)
                if not lim_df.empty:
                    for _, lrow in lim_df.iterrows():
                        if pd.notna(lrow.get("max_spend_usd")):
                            ad_cap = min(ad_cap, float(lrow["max_spend_usd"]))

                alloc_amt = min(remaining_budget, ad_cap)
                if alloc_amt <= 0:
                    continue

                # Architecture §1 live/new query
                if is_ad_live(aid, sid, as_of):
                    dc = get_deliveries_and_comparisons(aid, sid, as_of)
                    c_res = self.creative_agent.analyze(
                        case_id=case_id,
                        ad_id=aid,
                        as_of=as_of,
                        success_event=success_event,
                        secondary_metric=secondary_metric,
                        delivery_ids=dc["delivery_ids"],
                        comparison_ids=dc["comparison_ids"],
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
                        extracted_threshold=extracted_threshold,
                    )
                    mv = b_res["metric_values"].get(f"{aid}@{sid}", {})
                    if mv:
                        pm_statuses.append(mv["primary"]["status"])
                        sm_statuses.append(mv["secondary"]["status"])
                    if any(r.startswith("guardrail_breach:") or r.startswith("secondary_not_final:") for r in b_res["reasons"]):
                        guardrail_passed = False

                    if b_res["status"] == "approved":
                        approved_allocs.append(
                            {"ad_variant_id": aid, "scope": sid, "allocation_usd": round(alloc_amt, 2)}
                        )
                        remaining_budget = round(remaining_budget - alloc_amt, 2)
                        decision_metrics.append(mv)
                        evidence_refs.append({"source_id": f"{aid}@{sid}", "note": f"final as of {as_of}"})
                        if c_res["status"] == "approved":
                            creative_recs.extend(c_res["creative_recommendations"])
                            for comp in c_res["comparisons"]:
                                if comp["comparison_id"] not in seen_comparisons:
                                    seen_comparisons.add(comp["comparison_id"])
                                    comparisons.append(comp)
                        else:
                            release_test_reservation(b_res["ledger"], reason="creative_vetoed")
                else:
                    self.ads_agent.propose(
                        case_id=case_id,
                        ad_id=aid,
                        scope_id=sid,
                        as_of=as_of,
                        success_event=success_event,
                        objective=objective,
                        placement_changed=False,
                    )

        rollout_sum = round(sum(a["allocation_usd"] for a in approved_allocs), 2)
        unallocated = round(budget_usd - rollout_sum, 2)
        pm_summary = ",".join(sorted(set(pm_statuses))) if pm_statuses else "unavailable"
        sm_summary = ",".join(sorted(set(sm_statuses))) if sm_statuses else "unavailable"
        guardrail_str = "passed" if (approved_allocs and guardrail_passed) else ("failed_or_unverified" if pm_statuses else "unverified")
        rationale = (
            f"Allocated ${rollout_sum:.2f} across {len(approved_allocs)} eligible placement(s) "
            f"with ${unallocated:.2f} unallocated out of ${budget_usd:.2f} as of {as_of}. "
            f"Primary metric status: {pm_summary}; secondary metric ({secondary_metric}) status: {sm_summary}; "
            f"guardrail {secondary_operator} {secondary_limit_pct}% {guardrail_str}."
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
