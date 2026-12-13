# Dataset Structure & Top-5 Examples Report

This report summarizes the exact schema, row counts, and first 5 rows of every core dataset in `hackerrank-orchestrate-december26/dataset/`.

---

## 1. CSV Files

### `marketing_requests.csv` (500 rows, 13 columns)
**Columns:** `case_id`, `campaign_id`, `question`, `as_of`, `decision_deadline`, `budget_usd`, `objective`, `success_event`, `outcome_value_usd`, `incentive_cost_usd`, `secondary_metric`, `secondary_operator`, `secondary_limit_pct`

| # | `case_id` | `campaign_id` | `as_of` | `decision_deadline` | `budget_usd` | `objective` | `success_event` | `secondary_metric` | `secondary_operator` | `secondary_limit_pct` |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `case_36` | `campaign_02` | `2026-12-16` | `2026-12-19` | `125` | `net_value` | `net_fulfilled_featured_apple_unit` | `late_gift_fulfillment_rate` | `<=` | `6` |
| 2 | `case_37` | `campaign_21` | `2026-10-15` | `2026-10-19` | `130` | `cost_per_outcome` | `fulfilled_first_app_order_from_new_install` | `seven_day_uninstall_rate` | `<=` | `10` |
| 3 | `case_38` | `campaign_15` | `2026-12-20` | `2026-12-23` | `145` | `cost_per_outcome` | `fulfilled_featured_multipack_order` | `stock_related_cancellation_rate` | `<=` | `8` |
| 4 | `case_41` | `campaign_04` | `2026-12-12` | `2026-12-14` | `135` | `cost_per_outcome` | `confirmed_eligible_gift_claim` | `rejected_eligible_area_claim_rate` | `<=` | `8` |
| 5 | `case_43` | `campaign_09` | `2026-03-24` | `2026-03-27` | `160` | `cost_per_outcome` | `retained_eligible_fold8_switcher_order` | `eligible_fold8_return_rate` | `<=` | `10` |

### `sample_marketing_requests.csv` (37 rows, 13 columns)
Same 13-column schema as `marketing_requests.csv`.
1. `case_01` (`campaign_03`, `as_of=2026-06-05`, `budget_usd=180.0`, `cost_per_outcome`, `first_fulfilled_attributed_app_order`, `seven_day_uninstall_rate <= 10.0`)
2. `case_02` (`campaign_01`, `as_of=2026-01-17`, `budget_usd=171.0`, `cost_per_outcome`, `confirmed_eligible_kit_request`, `kit_request_rejection_rate <= 8`)
3. `case_03` (`campaign_02`, `as_of=2026-12-11`, `budget_usd=185.0`, `max_confirmed_outcomes`, `net_fulfilled_featured_apple_unit`, `late_gift_fulfillment_rate <= 6`)
4. `case_04` (`campaign_03`, `as_of=2026-05-26`, `budget_usd=165.0`, `cost_per_outcome`, `first_fulfilled_attributed_app_order`, `seven_day_uninstall_rate <= 14`)
5. `case_05` (`campaign_04`, `as_of=2026-12-07`, `budget_usd=182.0`, `cost_per_outcome`, `confirmed_eligible_gift_claim`, `gift_claim_rejection_rate <= 11`)

### `sample_output.csv` (37 rows, 8 columns)
**Columns:** `case_id`, `allocations_json`, `unallocated_budget_usd`, `decision_metrics_json`, `creative_recommendations_json`, `comparisons_json`, `evidence_refs_json`, `rationale`
1. `case_01` — `unallocated_budget_usd=15`, has `allocations_json`, `decision_metrics_json`, `creative_recommendations_json` (`ad_13`, `video opening`), `comparisons_json` (`ab-test_01`), `evidence_refs_json`.
2. `case_02` — `unallocated_budget_usd=17`, `creative_recommendations_json=[]`, `comparisons_json=[]`.
3. `case_03` — `unallocated_budget_usd=112`, `creative_recommendations_json=[]`, `comparisons_json=[]`.
4. `case_04` — `unallocated_budget_usd=84`, `creative_recommendations_json=[]`, `comparisons_json=[]`.
5. `case_05` — `unallocated_budget_usd=21`, `creative_recommendations_json=[]`, `comparisons_json=[]`.

---

## 2. SQLite Databases

### `ads.sqlite`
- **Table `ads`:** `ad_id`, `campaign_id`, `ad_copy`, `cta`, `media_path`, `ad_source`, `brand`
  1. `ad_52` (`campaign_11`, `Shop now`, `media/barnes-and-noble/calico-critters-cozy-cottage...`, `campaign`, `Barnes & Noble`)
  2. `ad_121` (`campaign_25`, `Shop now`, `media/jbl/soundgear-sisters-getaway...`, `campaign`, `JBL`)
  3. `ad_116` (`campaign_24`, `None`, `media/lovable/tools-that-fit-15s...`, `campaign`, `Lovable`)
  4. `ad_25` (`campaign_05`, `Download`, `media/postman/api-platform-finserv-guide...`, `campaign`, `Postman`)

### `case_scopes.sqlite` (1,239 rows)
- **Table `case_scopes`:** `scope_id`, `case_id`, `country`, `region`, `audience`, `platform`, `channel`, `device`, `os`, `language`, `age_band`, `eligible`, `max_spend_usd`
  1. `scope_01` (`case_10`, `KR`, `Seoul`, `Facebook`, `facebook_feed`, `mobile`, `iOS`, `ko-KR`, `25–44`, `eligible=0`, `max_spend_usd=None`)
  2. `scope_02` (`case_06`, `US`, `United States`, `Facebook`, `facebook_feed`, `mobile`, `iOS`, `en-US`, `18+`, `eligible=1`, `max_spend_usd=74.0`)
  3. `scope_03` (`case_30`, `SG`, `Singapore`, `Facebook`, `facebook_feed`, `desktop`, `web`, `en-SG`, `25–49`, `eligible=0`, `max_spend_usd=None`)
  4. `scope_04` (`case_04`, `US`, `Boston`, `Facebook`, `facebook_feed`, `mobile`, `iOS`, `en-US`, `18+`, `eligible=0`, `max_spend_usd=None`)
  5. `scope_05` (`case_08`, `IN`, `Mumbai`, `Instagram`, `instagram_reels`, `mobile`, `iOS`, `en-IN`, `18+`, `eligible=0`, `max_spend_usd=None`)

### `delivery_report.sqlite` (2,155 rows)
- **Table `delivery_report`:** `delivery_id`, `scope_id`, `delivery_date`, `impressions`, `clicks`, `interactions`, `video_starts`, `spend_usd`, `ad_id`
  1. `delivery_01` (`scope_110`, `2026-05-26`, `impr=6400`, `clicks=168`, `inter=245`, `v_starts=1040`, `spend=72.0`, `ad_13`)
  2. `delivery_02` (`scope_110`, `2026-05-26`, `impr=6400`, `clicks=132`, `inter=164`, `v_starts=None`, `spend=72.0`, `ad_12`)
  3. `delivery_03` (`scope_29`, `2026-05-27`, `impr=7550`, `clicks=193`, `inter=271`, `v_starts=1180`, `spend=90.0`, `ad_13`)
  4. `delivery_04` (`scope_29`, `2026-05-31`, `impr=7430`, `clicks=151`, `inter=184`, `v_starts=None`, `spend=90.0`, `ad_12`)
  5. `delivery_05` (`scope_54`, `2026-01-06`, `impr=6611`, `clicks=108`, `inter=114`, `v_starts=None`, `spend=68.0`, `ad_02`)

### `outcome_reports.sqlite` (4,571 rows)
- **Table `outcome_reports`:** `report_id`, `delivery_id`, `event`, `stage`, `count`, `reported_on`, `settles_on`, `measurement_definition`
  1. `outcome-report_01` (`delivery_01`, `attributed_new_install`, `funnel`, `25`, `2026-05-29`)
  2. `outcome-report_02` (`delivery_01`, `first_fulfilled_attributed_app_order`, `outcome`, `12`, `2026-05-29`)
  3. `outcome-report_03` (`delivery_02`, `attributed_new_install`, `funnel`, `25`, `2026-05-29`)
  4. `outcome-report_04` (`delivery_02`, `first_fulfilled_attributed_app_order`, `outcome`, `8`, `2026-05-29`)
  5. `outcome-report_05` (`delivery_03`, `attributed_new_install`, `funnel`, `30`, `2026-05-30`)

### `secondary_reports.sqlite` (2,193 rows)
- **Table `secondary_reports`:** `report_id`, `delivery_id`, `metric`, `numerator`, `denominator`, `window_days`, `reported_on`, `settles_on`
  1. `secondary-report_01` (`delivery_01`, `seven_day_uninstall_rate`, `3/25`, `window=7d`, `2026-06-03`)
  2. `secondary-report_02` (`delivery_02`, `seven_day_uninstall_rate`, `1/25`, `window=7d`, `2026-06-03`)
  3. `secondary-report_03` (`delivery_03`, `seven_day_uninstall_rate`, `1/30`, `window=7d`, `2026-06-04`)
  4. `secondary-report_04` (`delivery_04`, `seven_day_uninstall_rate`, `None/28`, `window=7d`, `2026-06-05`, `settles_on=2026-06-08`)
  5. `secondary-report_05` (`delivery_04`, `seven_day_uninstall_rate`, `0/28`, `window=7d`, `2026-06-08`)

### `video_segment_metrics.sqlite` (594 rows)
- **Table `video_segment_metrics`:** `segment_report_id`, `delivery_id`, `segment_start_ms`, `segment_end_ms`, `playbacks_at_start`, `playbacks_at_end`, `cta_clicks`, `reported_on`
  1. `video-segment_01` (`delivery_03`, `0–3000ms`, `1180 -> 690`, `cta_clicks=14`, `2026-05-28`)
  2. `video-segment_02` (`delivery_03`, `3000–4000ms`, `690 -> 580`, `cta_clicks=36`, `2026-05-28`)
  3. `video-segment_03` (`delivery_45`, `0–3100ms`, `567 -> 390`, `cta_clicks=10`, `2026-05-17`)
  4. `video-segment_04` (`delivery_45`, `3100–6400ms`, `390 -> 275`, `cta_clicks=2`, `2026-05-17`)
  5. `video-segment_05` (`delivery_46`, `0–3100ms`, `893 -> 601`, `cta_clicks=1`, `2026-05-17`)

---

## 3. Folders

- **`campaign_briefs/`**: 30 markdown files (e.g., `amazon.md`, `amul.md`, `apple.md`, `att.md`, `barnes-and-noble.md`).
- **`media/`**: 39 brand folders containing 56 images and 28 videos (e.g., `amazon/`, `amul/`, `anker-soundcore/`, `apple/`, `att/`).
