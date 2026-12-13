"""Creative Agent: multimodal inspection (ffmpeg/ffprobe + VLM), cache, citation validation, and A/B analysis."""

from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path
from typing import Any

from tools import get_ab_test_arms, get_ad_copy_and_cta, get_video_segments
from llm import DEFAULT_VISION_MODEL, generate

REPO_ROOT = Path(__file__).resolve().parents[3]
DATASET_DIR = REPO_ROOT / "dataset"
DERIVED_MEDIA_DB = REPO_ROOT / "code" / "data" / "derived_media.sqlite"
CACHE_DIR = REPO_ROOT / "code" / "data" / "creative_cache"
FRAME_DIR = REPO_ROOT / "code" / "data" / "extracted_frames"


def _probe_has_audio(video_path: Path) -> bool:
    """Return True if ffprobe finds an audio stream, False otherwise."""
    if not video_path.exists():
        return False
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(res.stdout.strip())


def _extract_frame(video_path: Path, ts_ms: int, out_path: Path) -> Path | None:
    """Extract a single JPEG frame at ts_ms using ffmpeg."""
    if not video_path.exists():
        return None
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sec = max(0.0, ts_ms / 1000.0)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            f"{sec:.3f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-q:v",
            "3",
            str(out_path),
        ],
        capture_output=True,
        check=False,
    )
    return out_path if out_path.exists() else None


class CreativeAgent:
    """Inspects creative assets, validates citations, and analyzes A/B & video segment metrics."""

    def __init__(self, cache_dir: Path | None = None, use_vlm: bool = True, model_name: str = DEFAULT_VISION_MODEL) -> None:
        self.cache_dir = cache_dir or CACHE_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.use_vlm = use_vlm
        self.model_name = model_name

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
        case_id: str = "",
        model_name: str | None = None,
        prompt_version: str = "v1",
        frame_timestamps: list[int] | None = None,
        has_audio: bool | None = None,
    ) -> dict[str, Any]:
        """Return cached or freshly inspected creative record for ad_id."""
        model_name = model_name or self.model_name
        ts = sorted(set(frame_timestamps or [0]))
        cache_file = self.cache_dir / f"{ad_id}.json"
        if cache_file.exists():
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if (
                cached.get("model_name") == model_name
                and cached.get("prompt_version") == prompt_version
                and cached.get("frame_timestamps") == ts
                and (has_audio is None or cached.get("has_audio") == has_audio)
            ):
                return cached

        media = self._get_ad_media(ad_id)
        copy_info = get_ad_copy_and_cta(ad_id)

        image_paths: list[Path] = []
        detected_audio = True
        video_found = False

        for m in media:
            full_path = DATASET_DIR / m["media_path"]
            if m["media_type"] == "image" and full_path.exists():
                image_paths.append(full_path)
            elif m["media_type"] == "video" and full_path.exists():
                video_found = True
                if not _probe_has_audio(full_path):
                    detected_audio = False
                for t in ts[:3]:
                    frame = _extract_frame(full_path, t, FRAME_DIR / ad_id / f"frame_{t}ms.jpg")
                    if frame is not None:
                        image_paths.append(frame)

        final_has_audio = has_audio if has_audio is not None else (detected_audio if video_found else True)
        audio_note = None if final_has_audio else "no_audio: video has no audio track; no spoken content"

        vlm_summary = None
        if self.use_vlm and (image_paths or copy_info.get("ad_copy")):
            audio_instr = (
                "This video has NO audio track; do NOT describe any spoken content."
                if not final_has_audio
                else ""
            )
            prompt = (
                f"Inspect ad {ad_id}. Copy: {copy_info.get('ad_copy')!r}, CTA: {copy_info.get('cta')!r}. "
                f"Media paths: {[m['media_path'] for m in media]}, timestamps_ms: {ts}. {audio_instr}\n"
                "Return ONLY valid JSON: "
                '{"visual_summary": "...", "recommended_edit": "...", "citation": "<exact media_path, timestamp like 0ms, or copy substring>"}'
            )
            try:
                raw, _, _ = generate(
                    prompt,
                    parts=image_paths[:4],
                    model=model_name,
                    prompt_version=prompt_version,
                    case_id=case_id,
                    agent_name="creative",
                )
                if raw.startswith("```"):
                    raw = raw.strip("`").removeprefix("json").strip()
                vlm_summary = json.loads(raw)
            except Exception as exc:
                vlm_summary = {"error": str(exc)}

        citations = [m["media_path"] for m in media] + [f"{t}ms" for t in ts]
        if copy_info.get("ad_copy"):
            citations.append(str(copy_info["ad_copy"]))
        if copy_info.get("cta"):
            citations.append(str(copy_info["cta"]))

        record = {
            "ad_id": ad_id,
            "model_name": model_name,
            "prompt_version": prompt_version,
            "frame_timestamps": ts,
            "media": media,
            "ad_copy": copy_info.get("ad_copy"),
            "cta": copy_info.get("cta"),
            "has_audio": final_has_audio,
            "audio_note": audio_note,
            "vlm_summary": vlm_summary,
            "citations": citations,
        }
        cache_file.write_text(json.dumps(record, indent=2), encoding="utf-8")
        return record

    def validate_claim(self, claim: dict[str, Any], record: dict[str, Any]) -> bool:
        """Reject any claim whose citation is not in the retrieved record."""
        citation = str(claim.get("citation", "")).strip()
        if not citation:
            return False
        valid_citations = [str(c) for c in record.get("citations", []) if c]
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
        model_name: str | None = None,
        prompt_version: str = "v1",
        has_audio: bool | None = None,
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
            case_id=case_id,
            model_name=model_name or self.model_name,
            prompt_version=prompt_version,
            frame_timestamps=timestamps or [0],
            has_audio=has_audio,
        )

        reasons: list[str] = []
        accepted_claims: list[dict[str, Any]] = []
        claims_to_check = list(proposed_claims or [])
        if not claims_to_check and isinstance(record.get("vlm_summary"), dict) and record["vlm_summary"].get("citation"):
            claims_to_check.append(
                {
                    "ad_id": ad_id,
                    "element": record["vlm_summary"].get("recommended_edit", "creative_inspection"),
                    "citation": record["vlm_summary"]["citation"],
                    "visual_summary": record["vlm_summary"].get("visual_summary"),
                }
            )

        for claim in claims_to_check:
            if self.validate_claim(claim, record):
                accepted_claims.append(claim)
            else:
                reasons.append(f"rejected_uncited_claim:{claim.get('citation')}")

        comparisons_list = [
            {"comparison_id": cid, "arms": arms}
            for cid, arms in ab_results.items()
            if arms
        ]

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
            "comparisons": comparisons_list,
            "audio_note": record.get("audio_note"),
            "status": status,
            "reasons": reasons,
        }
