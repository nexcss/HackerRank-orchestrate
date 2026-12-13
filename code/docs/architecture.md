# Architecture Specification: HackerRank Orchestrate December 2026

## 1. System Overview & Agent Topology

The system uses an **Orchestrator + 3 Specialized Sub-Agents** architecture:
- **Orchestrator (Overseer):** Routes requests, resolves conflicts between sub-agents against the client brief and `marketing_requests.csv` row, merges sub-agent outputs, and writes the final `output.csv` row. It **never** executes SQL queries, metric arithmetic, creative inspection, or budget calculations directly.
- **Budget Agent (Gate & Ledger Owner):** Owns `case_scopes.sqlite` eligibility, `ad_limits.sqlite` spend caps, `as_of` cutoff enforcement, secondary guardrail checks, evidence thresholds, and test cost/deadline feasibility (`fits_budget`, `fits_deadline`). Holds veto power over any placement or spend.
- **Ads Agent:** Owns placement selection (`country`, `region`, `audience`, `platform`, `channel`, `device`, `os`, `language`, `age_band`) and creative direction for **new ads** (no delivery spend as of `as_of`) or when placement changes on live ads.
- **Creative Agent:** Owns multimodal creative inspection (images, video timestamps, copy) via lazy on-demand VLM/video inspection with a per-ad disk cache, plus retention/appeal edits and A/B test proposals using `ab_tests.sqlite` and `video_segment_metrics.sqlite` for **live ads**.

### Live vs. New Ad Definition
An ad is **live** for a `scope_id` as of `as_of` if:
```sql
SELECT 1 FROM delivery_report
WHERE ad_id = ? AND scope_id = ? AND delivery_date <= ? AND spend_usd > 0
```
returns a row. Otherwise, the ad is **new** for that scope.

### Lifecycle Rules
1. **New Ad** (no delivery spend as of `as_of`): Budget reserves spend ceiling → Ads proposes placement and creative direction (Ads has priority) → Budget validates and finalizes.
2. **Live Ad** (delivery spend exists as of `as_of`): Budget reserves test/edit costs from leftover → Creative proposes edits and retention tests (Creative has priority) → Budget confirms spend and guardrail (Ads consulted only if placement changes).
3. **Conflict Resolution:** Sub-agents never resolve conflicts between themselves. The Overseer resolves all conflicts against the client brief and request.
4. **Handoff Format:** Each sub-agent returns a fixed structured object containing IDs, metric values, `as_of`, reserved amounts, and status (`approved`, `vetoed`, or `needs-review`).

---

## 2. Resolved Open Items & Scored Set Verification

1. **Scoring Set:** Score **only** the **500** cases in `dataset/marketing_requests.csv`.
   - Verified `dataset/marketing_requests.csv` row count: **500**.
   - Verified every `case_id` has at least one matching `case_scopes` row (**0** missing) and every `campaign_id` has a matching brief in `dataset/campaign_briefs/` (**0** missing).
   - The 37 `case_scopes.case_id` values with no match in `marketing_requests.csv` belong to `dataset/sample_marketing_requests.csv` and are used strictly as calibration/validation inputs, never as scored outputs.
2. **Metric Formats:** Store all `secondary_reports.numerator` and `video_segment_metrics` playback counts (`playbacks_at_start`, `playbacks_at_end`) as numbers. Null checks run **before** any parsing (`NULL` → `pending`, never `0`). Parse only if a non-null string appears at runtime, and raise a `ValueError` on any unexpected format.
3. **Unreferenced Media:** Ignore unreferenced media files in `dataset/media/` for scoring. Log them in `code/reports/media_audit.md` and never use them as evidence.

---

## 3. Schema, Null-Handling, Cutoff, Settlement, and Ledger Rules

### Null-Handling Rules (Applied in Every Deterministic Tool)
- **Null means `pending`, never `0`.**
- `secondary_reports.numerator IS NULL` → status `pending`, excluded from guardrail checks.
- `outcome_reports.count IS NULL` → status `pending`, excluded from outcome sums.
- `ad_limits.remaining_capacity` (null in 774 of 792 rows) → **ignore this column**; use only `max_spend_usd` for spend caps.
- `case_scopes.eligible IS NULL` → treated as **ineligible** (`eligible = 0`).

### Unified `as_of` Cutoff Rule (One Rule Per Table)
- `delivery_report`: filter on `delivery_date <= as_of`.
- `outcome_reports` and `secondary_reports`: filter on `reported_on <= as_of`, and require the row to be **settled** as of `as_of` (see Settlement Table below).
- `ab_tests`: inherit the cutoff from its joined `delivery_report` row (`delivery_date <= as_of`).

### Settlement Status Table
| Status | Condition |
| --- | --- |
| `final` | `reported_on <= as_of` AND (`settles_on IS NULL` OR `settles_on <= as_of`) AND value is not null |
| `partial_window` | `reported_on <= as_of` AND `settles_on > as_of` AND value is not null |
| `pending` | value is null |
| `unavailable` | no row exists for that delivery and metric |
| `excluded_by_cutoff` | no row on or before `as_of`, and at least one row after `as_of` |

Note: the partial_window status is defined but has not been exercised on real data. No non-null row in outcome_reports.sqlite or secondary_reports.sqlite has settles_on > reported_on. It is verified only by a synthetic test.

### `ab_tests` Arm Result Join Path (via `code/data/event_map.csv`)
`ab_tests.sqlite` has no outcome columns. Compute each arm's result via:
1. Map `request.success_event` → `outcome_event` using `code/data/event_map.csv` (`request_event`, `outcome_event`, `mapping_method`). Any `success_event` with no mapping fails its case.
2. Join `ab_tests.delivery_id` → `delivery_report.delivery_id` (`delivery_date <= as_of`) to retrieve `spend_usd`, `impressions`, `clicks`, `scope_id`, `ad_id`.
3. Join `ab_tests.delivery_id` → `outcome_reports.delivery_id` where `outcome_reports.event = <mapped outcome_event>` and `reported_on <= as_of` (settled per Settlement Table, excluding `count IS NULL`).
4. Join `ab_tests.delivery_id` → `secondary_reports.delivery_id` where `secondary_reports.metric = <request.secondary_metric>` and `reported_on <= as_of` (settled per Settlement Table, excluding `numerator IS NULL` from guardrail pass/fail).

### Derived Media Table (`code/data/derived_media.sqlite`)
- Split the 6 multi-line `ads.media_path` values on `\n` into one row per file.
- Store the normalized mapping in `ad_media(ad_id, media_path, media_type)` inside `code/data/derived_media.sqlite`. Never modify `dataset/`.

### Campaign Briefs & Evidence Threshold Extraction
- Each brief in `dataset/campaign_briefs/*.md` is 18 lines with sections: `What the campaign is about`, `Success criteria` (`Primary metric`, `Qualifying outcome`), and `Budget` (`Total budget`, `Testing allowance`, `Decision deadline`).
- Where an evidence threshold (e.g., *"Require at least 9 confirmed outcomes before funding an unproven option"*) appears in `question` in `marketing_requests.csv`, the **Budget agent** extracts it using a **model call**, returning JSON with `threshold_type`, `value`, and `source_span`.
- `source_span` **must** be an exact substring of `question`; fail the case if it is not.
- The deterministic tool checks the extracted `value` against the data; it does not parse `question` text itself.

### Ledger Schema & Veto Rules
Ledger fields: `case_id`, `budget_usd`, `reserved_test_usd`, `reserved_edit_usd`, `rollout_allocated_usd`, `unallocated_budget_usd`, `status`.
- `unallocated_budget_usd = budget_usd - rollout_allocated_usd`.
- Reserved amounts (`reserved_test_usd`, `reserved_edit_usd`) are excluded from `unallocated_budget_usd` and reported in `comparisons_json`.
- If the Creative test is rejected, its reservation is released back to the ledger, and the release is logged.
- The Budget agent alone checks that `rollout_allocated_usd + reserved_test_usd + reserved_edit_usd <= budget_usd`. A breach sets `status = vetoed`.

---

## 4. Deterministic vs. Model-Driven Boundaries

- **Deterministic (`code/tools/`):** Typed Python functions using `sqlite3` and `pandas` taking `(case_id, scope_id, ad_id, as_of)`. All `as_of` cutoff filtering, settlement checks, metric arithmetic (`cost_per_outcome`, `net_value`, `secondary_metric` rates), `case_scopes`/`ad_limits` checks, and `output.csv` schema validation.
- **Model-Driven:** Sub-agent reasoning, threshold extraction from `question` (`threshold_type`, `value`, `source_span`), lazy on-demand multimodal creative inspection (cached per `ad_id`), A/B test design, and Overseer conflict resolution.

---

## 5. Evaluation & Calibration Split

- **Layer 1 — Deterministic Gate (100% pass required):** Schema/header order, `sum(allocations) + unallocated_budget_usd == budget_usd` (±$0.01), `case_scopes`/`ad_limits` eligibility, `as_of` cutoff compliance, secondary guardrail math, primary metric match, and evidence-threshold enforcement.
- **Layer 2 — LLM-as-a-Judge (different model, runs only on Layer 1 passes):** Checks creative citations, A/B arm/conclusion validity, test feasibility disclosure (`fits_budget`, `fits_deadline`), and rationale consistency. Severity: Critical (0 allowed), Major (≤2 allowed), Minor (no impact). Target: ≥90% judged pass rate across all 500 scored requests.

### Judge Calibration Split (`seed = 42` on 37 `sample_output.csv` cases)
- **Tuning set (20 cases):** `case_05`, `case_06`, `case_07`, `case_10`, `case_11`, `case_12`, `case_13`, `case_17`, `case_20`, `case_21`, `case_23`, `case_25`, `case_27`, `case_28`, `case_29`, `case_30`, `case_32`, `case_33`, `case_34`, `case_637`
- **Held-out set (17 cases, used for reported judge agreement ≥80%):** `case_01`, `case_02`, `case_03`, `case_04`, `case_08`, `case_09`, `case_14`, `case_15`, `case_16`, `case_18`, `case_19`, `case_22`, `case_24`, `case_26`, `case_31`, `case_35`, `case_636`
