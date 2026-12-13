"""Unit tests for BudgetAgent (real-data and synthetic)."""

import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code"))

from agents.budget import BudgetAgent, release_test_reservation


def test_real_data_case_01_approved():
    """real-data: case_01 worked plan passes BudgetAgent."""
    reqs = pd.read_csv(REPO_ROOT / "dataset" / "sample_marketing_requests.csv").set_index("case_id")
    outs = pd.read_csv(REPO_ROOT / "dataset" / "sample_output.csv").set_index("case_id")
    req = reqs.loc["case_01"]
    allocs = [
        {
            "ad_id": a["ad_variant_id"],
            "scope_id": a["scope"]["scope_id"] if isinstance(a["scope"], dict) else a["scope"],
            "amount_usd": float(a["allocation_usd"]),
        }
        for a in json.loads(outs.loc["case_01", "allocations_json"])
    ]
    res = BudgetAgent().evaluate(
        case_id="case_01",
        budget_usd=float(req["budget_usd"]),
        as_of=str(req["as_of"]),
        question=str(req["question"]),
        success_event=str(req["success_event"]),
        objective=str(req["objective"]),
        secondary_metric=str(req["secondary_metric"]),
        secondary_operator=str(req["secondary_operator"]),
        secondary_limit_pct=float(req["secondary_limit_pct"]),
        candidate_allocations=allocs,
    )
    assert res["status"] == "approved", res["reasons"]
    assert res["ledger"]["unallocated_budget_usd"] == float(outs.loc["case_01", "unallocated_budget_usd"])


def test_synthetic_ledger_veto_and_release():
    """synthetic: breach sets vetoed; release_test_reservation restores ledger."""
    res = BudgetAgent().evaluate(
        case_id="case_01",
        budget_usd=180.0,
        as_of="2026-06-05",
        question="Require at least 5 outcomes.",
        success_event="first_fulfilled_attributed_app_order",
        objective="cost_per_outcome",
        secondary_metric="seven_day_uninstall_rate",
        secondary_operator="<=",
        secondary_limit_pct=15.0,
        candidate_allocations=[{"ad_id": "ad_13", "scope_id": "scope_110", "amount_usd": 165.0}],
        reserved_test_usd=25.0,
    )
    assert res["status"] == "vetoed"
    assert "ledger_budget_exceeded" in res["reasons"]

    released = release_test_reservation(res["ledger"], reason="test_rejected")
    assert released["reserved_test_usd"] == 0.0
    assert released["release_log"][0]["released_usd"] == 25.0


def test_synthetic_below_threshold_and_bad_span_rejected():
    """synthetic: below evidence threshold or bad source_span is vetoed."""
    res_bad_span = BudgetAgent().evaluate(
        case_id="case_01",
        budget_usd=180.0,
        as_of="2026-06-05",
        question="Fund best ad.",
        success_event="first_fulfilled_attributed_app_order",
        objective="cost_per_outcome",
        secondary_metric="seven_day_uninstall_rate",
        secondary_operator="<=",
        secondary_limit_pct=15.0,
        candidate_allocations=[{"ad_id": "ad_13", "scope_id": "scope_110", "amount_usd": 50.0}],
        extracted_threshold={"threshold_type": "min_outcomes", "value": 5, "source_span": "not in question"},
    )
    assert res_bad_span["status"] == "vetoed"
    assert "threshold_source_span_not_in_question" in res_bad_span["reasons"]

    res_low = BudgetAgent().evaluate(
        case_id="case_01",
        budget_usd=180.0,
        as_of="2026-06-05",
        question="Require at least 999 confirmed outcomes.",
        success_event="first_fulfilled_attributed_app_order",
        objective="cost_per_outcome",
        secondary_metric="seven_day_uninstall_rate",
        secondary_operator="<=",
        secondary_limit_pct=15.0,
        candidate_allocations=[{"ad_id": "ad_13", "scope_id": "scope_110", "amount_usd": 50.0}],
        extracted_threshold={"threshold_type": "min_outcomes", "value": 999, "source_span": "at least 999 confirmed outcomes"},
    )
    assert res_low["status"] == "vetoed"
    assert any(r.startswith("below_evidence_threshold:") for r in res_low["reasons"])


def test_real_data_pending_or_cutoff_excluded_vetoed():
    """real-data (forced as_of): excluded_by_cutoff / pending never counts toward threshold."""
    res = BudgetAgent().evaluate(
        case_id="case_01",
        budget_usd=180.0,
        as_of="2026-05-01",
        question="Fund best ad.",
        success_event="first_fulfilled_attributed_app_order",
        objective="cost_per_outcome",
        secondary_metric="seven_day_uninstall_rate",
        secondary_operator="<=",
        secondary_limit_pct=15.0,
        candidate_allocations=[{"ad_id": "ad_13", "scope_id": "scope_110", "amount_usd": 50.0}],
    )
    assert res["status"] == "vetoed"
    assert any("primary_not_final:" in r for r in res["reasons"])


if __name__ == "__main__":
    test_real_data_case_01_approved()
    test_synthetic_ledger_veto_and_release()
    test_synthetic_below_threshold_and_bad_span_rejected()
    test_real_data_pending_or_cutoff_excluded_vetoed()
    print("All BudgetAgent unit tests passed!")
