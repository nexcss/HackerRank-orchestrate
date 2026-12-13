"""Ads Agent: placement selection and creative direction for new ads or placement changes."""

from __future__ import annotations

from typing import Any

from agents.budget import BudgetAgent
from tools import get_case_scopes, get_primary_metric


class AdsAgent:
    """Proposes eligible placements and creative direction."""

    def propose(
        self,
        *,
        case_id: str,
        ad_id: str,
        scope_id: str,
        as_of: str,
        success_event: str,
        objective: str = "cost_per_outcome",
        placement_changed: bool = False,
        budget_context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        # Check if ad is live in this scope as of as_of via typed tool
        pm = get_primary_metric(case_id, scope_id, ad_id, as_of, success_event, objective)
        is_live = pm["status"] in {"final", "partial_window", "pending"}

        if is_live and not placement_changed:
            return {
                "agent": "ads",
                "case_id": case_id,
                "as_of": as_of,
                "ids": {"scope_ids": [scope_id], "ad_ids": [ad_id]},
                "metric_values": {"primary_status": pm["status"]},
                "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
                "proposed_placements": [],
                "creative_direction": None,
                "status": "approved",
                "reasons": ["live_ad_placement_unchanged"],
            }

        scopes_df = get_case_scopes(case_id)
        eligible_df = scopes_df[scopes_df["eligible"] == 1] if not scopes_df.empty else scopes_df
        if eligible_df.empty:
            return {
                "agent": "ads",
                "case_id": case_id,
                "as_of": as_of,
                "ids": {"scope_ids": [], "ad_ids": [ad_id]},
                "metric_values": {},
                "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
                "proposed_placements": [],
                "creative_direction": None,
                "status": "vetoed",
                "reasons": ["no_eligible_scopes"],
            }

        proposals: list[dict[str, Any]] = []
        budget_agent = BudgetAgent()
        for _, srow in eligible_df.iterrows():
            sid = str(srow["scope_id"])
            if budget_context is not None:
                amt = float(srow["max_spend_usd"]) if srow.get("max_spend_usd") is not None else float(budget_context["budget_usd"])
                amt = min(amt, float(budget_context["budget_usd"]))
                b_res = budget_agent.evaluate(
                    case_id=case_id,
                    budget_usd=float(budget_context["budget_usd"]),
                    as_of=as_of,
                    question=str(budget_context["question"]),
                    success_event=success_event,
                    objective=objective,
                    secondary_metric=str(budget_context["secondary_metric"]),
                    secondary_operator=str(budget_context["secondary_operator"]),
                    secondary_limit_pct=float(budget_context["secondary_limit_pct"]),
                    candidate_allocations=[{"ad_id": ad_id, "scope_id": sid, "amount_usd": amt}],
                )
                if b_res["status"] != "approved":
                    continue
            proposals.append(
                {
                    "ad_id": ad_id,
                    "scope_id": sid,
                    "country": srow.get("country"),
                    "region": srow.get("region"),
                    "platform": srow.get("platform"),
                    "channel": srow.get("channel"),
                    "device": srow.get("device"),
                    "os": srow.get("os"),
                    "language": srow.get("language"),
                }
            )

        status = "approved" if proposals else "vetoed"
        return {
            "agent": "ads",
            "case_id": case_id,
            "as_of": as_of,
            "ids": {"scope_ids": [p["scope_id"] for p in proposals], "ad_ids": [ad_id]},
            "metric_values": {},
            "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
            "proposed_placements": proposals,
            "creative_direction": f"Align {ad_id} creative to {proposals[0]['platform']} / {proposals[0]['language']}" if proposals else None,
            "status": status,
            "reasons": [] if proposals else ["no_budget_approved_placements"],
        }
