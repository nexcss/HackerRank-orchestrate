"""Unit tests for AdsAgent (real-data and synthetic)."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code"))

from agents.ads import AdsAgent


def test_real_data_live_ad_unchanged_proposes_nothing():
    """real-data: live ad (ad_13 in scope_110 at 2026-06-05) with unchanged placement proposes nothing."""
    res = AdsAgent().propose(
        case_id="case_01",
        ad_id="ad_13",
        scope_id="scope_110",
        as_of="2026-06-05",
        success_event="first_fulfilled_attributed_app_order",
        placement_changed=False,
    )
    assert res["status"] == "approved"
    assert res["proposed_placements"] == []
    assert "live_ad_placement_unchanged" in res["reasons"]


def test_synthetic_new_ad_proposes_eligible_scopes():
    """synthetic: new ad (before delivery at 2026-05-01) proposes eligible scopes."""
    res = AdsAgent().propose(
        case_id="case_01",
        ad_id="ad_13",
        scope_id="scope_110",
        as_of="2026-05-01",
        success_event="first_fulfilled_attributed_app_order",
        placement_changed=False,
    )
    assert res["status"] == "approved"
    assert len(res["proposed_placements"]) >= 1


if __name__ == "__main__":
    test_real_data_live_ad_unchanged_proposes_nothing()
    test_synthetic_new_ad_proposes_eligible_scopes()
    print("All AdsAgent unit tests passed!")
