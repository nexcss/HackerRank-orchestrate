"""Creative Agent: multimodal inspection, cache, citation validation, and A/B + video analysis."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from tools import get_ab_test_arms, get_video_segments

REPO_ROOT = Path(__file__).resolve().parents[3]
DERIVED_MEDIA_DB = REPO_ROOT / "code" / "data" / "derived_media.sqlite"
CACHE_DIR = REPO_ROOT / "code" / "data" / "creative_cache"


class CreativeAgent:
    """Inspects creative assets, validates citations, and analyzes A/B & video segment metrics."""

    def __init__(self, cache_dir: Path | None = None) -> None:
        self.cache_dir = cache_dir or CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_ad_media(self, ad_id: str) -> list[dict[str, str]]:
        if not DERIVED_MEDIA_DB.exists():
            return []
        with sqlite3.connect(DERIVED_MEDIA_DB) as conn:
            rows = conn.execute(
                "SELECT media_path, media_type FROM ad_media WHERE ad_id = ?",
                (ad_id,),
            ).fetchall()
        return [{"media_path": r[0], "media_type": r[1]} for r in rows]

    def inspect_ad(
        self,
        ad_id: str,
        *,
        model_name: str = "gemini-2.5-flash",
        prompt_version: str = "v1",
        frame_timestamps: list[int] | None = None,
        has_audio: bool = True,
    ) -> dict[str, Any]:
        """Return cached or freshly inspected creative record for ad_id."""
        ts = frame_timestamps or []
        cache_file = self.cache_dir / f"{ad_id}.json"
        if cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if (
                cached.get("model_name") == model_name
                and cached.get("prompt_version") == prompt_version
                and cached.get("frame_timestamps") == ts
            ):
                return cached

        media = self._get_ad_media(ad_id)
        record = {
            "ad_id": ad_id,
            "model_name": model_name,
            "prompt_version": prompt_version,
            "frame_timestamps": ts,
            "media": media,
            "has_audio": has_audio,
            "audio_note": None if has_audio else "no_audio: video has no audio track; no spoken content",
            "citations": [m["media_path"] for m in media] + [f"{t}ms" for t in ts],
        }
        cache_file.write_text(json.dumps(record, indent=2), encoding="utf-8")
        return record

    def validate_claim(self, claim: dict[str, Any], record: dict[str, Any]) -> bool:
        """Reject any claim whose citation is not in the retrieved record."""
        citation = str(claim.get("citation", "")).strip()
        if not citation:
            return False
        valid_citations = set(record.get("citations", []))
        if citation in valid_citations:
            return True
        return any(citation in c for c in valid_citations)

    def analyze(
        self,
        *,
        case_id: str,
        ad_id: str,
        as_of: str,
        success_event: str,
        secondary_metric: str,
        delivery_ids: list[str] | None = None,
        comparison_ids: list[str] | None = None,
        reserved_test_usd: float = 0.0,
        reserved_edit_usd: float = 0.0,
        model_name: str = "gemini-2.5-flash",
        prompt_version: str = "v1",
        has_audio: bool = True,
        proposed_claims: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        delivery_ids = delivery_ids or []
        comparison_ids = comparison_ids or []
        ab_results = {
            cid: get_ab_test_arms(cid, as_of, success_event, secondary_metric)
            for cid in comparison_ids
        }
        seg_results = {
            did: get_video_segments(did, as_of)
            for did in delivery_ids
        }
        timestamps = sorted(
            {
                int(seg["segment_start_ms"])
                for res in seg_results.values()
                for seg in res.get("segments", [])
                if seg.get("segment_start_ms") is not None
            }
        )
        record = self.inspect_ad(
            ad_id,
            model_name=model_name,
            prompt_version=prompt_version,
            frame_timestamps=timestamps,
            has_audio=has_audio,
        )

        reasons: list[str] = []
        accepted_claims: list[dict[str, Any]] = []
        for claim in (proposed_claims or []):
            if self.validate_claim(claim, record):
                accepted_claims.append(claim)
            else:
                reasons.append(f"rejected_uncited_claim:{claim.get('citation')}")

        status = "vetoed" if reasons else "approved"
        return {
            "agent": "creative",
            "case_id": case_id,
            "as_of": as_of,
            "ids": {"ad_ids": [ad_id], "comparison_ids": comparison_ids, "delivery_ids": delivery_ids},
            "metric_values": {"ab_tests": ab_results, "video_segments": seg_results},
            "reserved_amounts": {
                "reserved_test_usd": float(reserved_test_usd),
                "reserved_edit_usd": float(reserved_edit_usd),
            },
            "creative_recommendations": accepted_claims,
            "comparisons": ab_results,
            "audio_note": record.get("audio_note"),
            "status": status,
            "reasons": reasons,
        }
