"""Unit tests for Overseer (real-data and synthetic)."""

import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code"))

from agents.overseer import OUTPUT_COLUMNS, Overseer


def test_real_data_overseer_case_01():
    """real-data: Overseer runs case_01 and reconciles budget."""
    reqs = pd.read_csv(REPO_ROOT / "dataset" / "sample_marketing_requests.csv").set_index("case_id")
    req = reqs.loc["case_01"].to_dict()
    req["case_id"] = "case_01"
    row = Overseer().run_case(req, candidate_ads=["ad_13", "ad_12"])
    allocs = json.loads(row["allocations_json"])
    alloc_sum = sum(float(a["allocation_usd"]) for a in allocs)
    assert abs((alloc_sum + float(row["unallocated_budget_usd"])) - float(req["budget_usd"])) <= 0.01


def test_synthetic_write_output_csv_checks(tmp_path: Path = Path("/tmp/test_overseer_out.csv")):
    """synthetic: write_output_csv enforces header order and budget sum."""
    ov = Overseer()
    rows = [
        {
            "case_id": "c1",
            "allocations_json": json.dumps([{"ad_variant_id": "ad_1", "scope": "s1", "allocation_usd": 50.0}]),
            "unallocated_budget_usd": 50.0,
            "decision_metrics_json": "[]",
            "creative_recommendations_json": "[]",
            "comparisons_json": "[]",
            "evidence_refs_json": "[]",
            "rationale": "ok",
        }
    ]
    ov.write_output_csv(rows, tmp_path, {"c1": 100.0})
    df = pd.read_csv(tmp_path)
    assert list(df.columns) == OUTPUT_COLUMNS


if __name__ == "__main__":
    test_real_data_overseer_case_01()
    test_synthetic_write_output_csv_checks()
    print("All Overseer unit tests passed!")
