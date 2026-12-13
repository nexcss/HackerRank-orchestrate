# Architecture Status Report

## 1. Resolved Items
- **Scoring set:** Strictly the 500 cases in `dataset/marketing_requests.csv`. The 37 `case_scopes.case_id` values with no match belong to `dataset/sample_marketing_requests.csv` and are used only for calibration/validation.
- **Metric formats:** `secondary_reports.numerator` and `video_segment_metrics` playbacks are parsed as numbers; unexpected string formats raise `ValueError`.
- **Null-handling:** `NULL` means `pending`, never `0` (for `outcome_reports.count` and `secondary_reports.numerator`). `ad_limits.remaining_capacity` is ignored (`max_spend_usd` used). `case_scopes.eligible IS NULL` is treated as ineligible (`0`).
- **Derived media DB:** 6 multi-line `ads.media_path` rows split into 240 rows in `code/data/derived_media.sqlite` (`ad_media` table). `dataset/` was not modified.
- **Media audit:** Logged in `code/reports/media_audit.md` (0 unreferenced files found against `ads.sqlite`).
- **Briefs & thresholds:** Campaign briefs (`dataset/campaign_briefs/*.md`) hold `Success criteria` and `Budget`; request-specific evidence thresholds (e.g., minimum confirmed outcomes) are read from `question` in `marketing_requests.csv`.

## 2. Tool Validation Results
- **Sample cases checked:** 37 / 37
- **Allocated `(ad_id, scope_id)` pairs checked:** 59 / 59
- **Mismatches:** 0 (all 37 cases passed budget reconciliation, scope lookup, and primary/secondary metric tool execution).
- Full details in `code/reports/tool_validation.md`.

## 3. Remaining Mismatches & Open Questions
- **Remaining mismatches:** None.
- **Open questions:** None.

## 4. Next Step
**Current Status:** Architecture specification (`code/docs/architecture.md`), derived media DB (`code/data/derived_media.sqlite`), event mapping (`code/data/event_map.csv`), deterministic tools (`code/tools/metrics.py`), and sample validation (`code/reports/tool_validation.md`) are **complete**. Pending: implementation of the Budget, Ads, and Creative agents, the Overseer, and the evaluator.
