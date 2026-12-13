# Creative Agent Specification

## 1. Role & Ownership
Main creative brain for live ads. Inspects media via `code/data/derived_media.sqlite` (`ad_media` table) with a per-`ad_id` disk cache keyed by `(model_name, prompt_version, frame_timestamps)`, proposes appeal/retention edits, and evaluates completed A/B comparisons (`get_ab_test_arms`) and video segment engagement (`get_video_segments`).

## 2. Inputs
- `case_id: str`
- `ad_id: str`
- `as_of: str`
- `success_event: str`
- `secondary_metric: str`
- `delivery_ids: list[str]`
- `comparison_ids: list[str]`
- `reserved_test_usd: float = 0.0`
- `reserved_edit_usd: float = 0.0`
- `prompt_version: str = "v1"`
- `model_name: str | None = None` (defaults to `GEMINI_MODEL` via `code/llm/gemini_client.py`)

## 3. Outputs (Fixed Handoff Object)
```json
{
  "agent": "creative",
  "case_id": "...",
  "as_of": "YYYY-MM-DD",
  "ids": {"ad_ids": [], "comparison_ids": [], "delivery_ids": []},
  "metric_values": {"ab_tests": {}, "video_segments": {}},
  "reserved_amounts": {"reserved_test_usd": 0.0, "reserved_edit_usd": 0.0},
  "creative_recommendations": [],
  "comparisons": [],
  "status": "approved | vetoed | needs-review",
  "reasons": []
}
```

## 4. Tools Permitted & Forbidden
- **May call:** `code/tools/metrics.py` (`get_ab_test_arms`, `get_video_segments`), `code/data/derived_media.sqlite` (`ad_media`), and its own VLM/LLM inspection with disk cache (`code/data/creative_cache/`).
- **May NOT call:** Raw SQL on `dataset/*.sqlite` directly (except reading `ads.ad_copy` via a helper or `ad_media`).

## 5. Failure Modes
- Claim citation not found in retrieved creative record → claim rejected (`status = "vetoed"`).
- Video has no audio → must state `"no_audio"` and must not describe spoken content.
- Prompt version or model name changes → cache entry invalidated and re-inspected.
