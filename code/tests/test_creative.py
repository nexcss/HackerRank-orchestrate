"""Unit tests for CreativeAgent (real-data and synthetic)."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code"))

from agents.creative import CreativeAgent


def test_real_data_ad_13_cache_and_ab_test():
    """real-data: ad_13 inspects derived_media, caches by prompt_version, and reads ab-test_01."""
    agent = CreativeAgent()
    res1 = agent.analyze(
        case_id="case_01",
        ad_id="ad_13",
        as_of="2026-06-05",
        success_event="first_fulfilled_attributed_app_order",
        secondary_metric="seven_day_uninstall_rate",
        delivery_ids=["delivery_01", "delivery_03"],
        comparison_ids=["ab-test_01"],
        prompt_version="v1",
    )
    assert res1["status"] == "approved"
    assert len(res1["metric_values"]["ab_tests"]["ab-test_01"]) == 2
    assert len(res1["metric_values"]["video_segments"]["delivery_03"]["segments"]) >= 1

    # Prompt change invalidates cache
    rec_v2 = agent.inspect_ad("ad_13", prompt_version="v2")
    assert rec_v2["prompt_version"] == "v2"


def test_synthetic_uncited_claim_rejected_and_no_audio():
    """synthetic: uncited claim is vetoed; has_audio=False records no_audio note."""
    agent = CreativeAgent()
    res = agent.analyze(
        case_id="case_01",
        ad_id="ad_13",
        as_of="2026-06-05",
        success_event="first_fulfilled_attributed_app_order",
        secondary_metric="seven_day_uninstall_rate",
        has_audio=False,
        proposed_claims=[{"text": "Opening hook", "citation": "nonexistent_timestamp_99999ms"}],
    )
    assert res["status"] == "vetoed"
    assert "no_audio" in (res["audio_note"] or "")
    assert any("rejected_uncited_claim:" in r for r in res["reasons"])


if __name__ == "__main__":
    test_real_data_ad_13_cache_and_ab_test()
    test_synthetic_uncited_claim_rejected_and_no_audio()
    print("All CreativeAgent unit tests passed!")
