# Dataset Profile Report

## 1. CSV Files
### marketing_requests.csv
- **Row count:** 500
- **Columns (13):** `['case_id', 'campaign_id', 'question', 'as_of', 'decision_deadline', 'budget_usd', 'objective', 'success_event', 'outcome_value_usd', 'incentive_cost_usd', 'secondary_metric', 'secondary_operator', 'secondary_limit_pct']`

| Column | Dtype | Nulls | Distinct |
| --- | --- | ---: | ---: |
| `case_id` | `object` | 0 | 500 |
| `campaign_id` | `object` | 0 | 30 |
| `question` | `object` | 0 | 329 |
| `as_of` | `object` | 0 | 133 |
| `decision_deadline` | `object` | 0 | 133 |
| `budget_usd` | `int64` | 0 | 18 |
| `objective` | `object` | 0 | 3 |
| `success_event` | `object` | 0 | 30 |
| `outcome_value_usd` | `float64` | 464 | 2 |
| `incentive_cost_usd` | `float64` | 490 | 9 |
| `secondary_metric` | `object` | 0 | 33 |
| `secondary_operator` | `object` | 0 | 2 |
| `secondary_limit_pct` | `int64` | 0 | 16 |

#### Low-Cardinality Columns (<= 20 distinct)
- `budget_usd`: {125: 70, 120: 66, 130: 60, 140: 50, 155: 50, 145: 48, 160: 48, 150: 48, 135: 42, 166: 2, 174: 2, 184: 2, 176: 2, 181: 2, 196: 2, 215: 2, 207: 2, 204: 2}
- `objective`: {'cost_per_outcome': 418, 'net_value': 52, 'max_confirmed_outcomes': 30}
- `outcome_value_usd`: {nan: 464, 42.0: 18, 26.0: 18}
- `incentive_cost_usd`: {nan: 490, 0.65: 2, 0.55: 1, 2.0: 1, 0.75: 1, 0.8: 1, 3.0: 1, 0.6: 1, 0.7: 1, 1.25: 1}
- `secondary_operator`: {'<=': 490, '>=': 10}
- `secondary_limit_pct`: {10: 212, 8: 134, 12: 62, 6: 20, 5: 16, 2: 16, 18: 16, 20: 14, 80: 2, 82: 2, 88: 1, 85: 1, 95: 1, 75: 1, 94: 1, 84: 1}

- `as_of`: format=`YYYY-MM-DD`, min=`2026-01-13`, max=`2026-12-20`, unparseable=0 []
- `decision_deadline`: format=`YYYY-MM-DD`, min=`2026-01-17`, max=`2026-12-23`, unparseable=0 []
- `budget_usd`: min=`120`, max=`215`, non_numeric=0 []
- `outcome_value_usd`: min=`26.0`, max=`42.0`, non_numeric=0 []
- `secondary_operator` distinct: {'<=': 490, '>=': 10}
- `secondary_metric` distinct: {'seven_day_uninstall_rate': 32, 'failed_guide_delivery_rate': 30, 'late_gift_fulfillment_rate': 20, 'coastal_collection_return_rate': 20, 'late_gift_delivery_rate': 20, 'invalid_campaign_code_rate': 18, 'stock_related_cancellation_rate': 18, 'first_order_delivery_failure_rate': 18, 'two_channel_publication_failure_rate': 16, 'first_sandbox_publish_failure_rate': 16, 'paid_pickup_cancellation_rate': 16, 'number_transfer_failure_rate': 16, 'kit_eligibility_rejection_rate': 16, 'install_eligibility_rejection_rate': 16, 'first_exercise_test_failure_rate': 16, 'eligible_air_monarch_iv_return_rate': 16, 'eligible_fold8_return_rate': 16, 'post_publish_verification_failure_rate': 16, 'substitution_rate': 16, 'eligible_soundgear_clips_return_rate': 16, 'featured_bar_substitution_rate': 16, 'live_mode_misrouting_rate': 16, 'dealer_no_show_rate': 16, 'eligible_case_return_rate': 16, 'invalid_estimate_rate': 16, 'rejected_eligible_area_claim_rate': 14, 'qualified_demo_no_show_rate': 14, 'workflow_verification_failure_rate': 14, 'approved_poster_share_of_qr_entries': 2, 'correct_practice_org_share_of_workflow_starts': 2, 'target_company_share_of_booked_demos': 2, 'intended_audience_share_of_delivered_guides': 2, 'first_attempt_assigned_test_link_share': 2}

#### 5 Example Rows (verbatim)
```csv
case_id,campaign_id,question,as_of,decision_deadline,budget_usd,objective,success_event,outcome_value_usd,incentive_cost_usd,secondary_metric,secondary_operator,secondary_limit_pct
case_36,campaign_02,"We can run one more $125 block for Target. This request is to maximize the contribution from retained eligible units while preserving our service limit. Which product should lead? Calculate value using the signed contribution per qualifying unit for each product. The signed cont...
case_37,campaign_21,"The latest performance deck credits one creative for fulfilled first app orders. Which version should we fund, where, and how much? Account note: Use the available room in each approved market where the delivery-level results support it. Use the first paid app order after an ad-...
case_38,campaign_15,Which creative earns the next $145 when the client is optimizing for fulfilled featured multipack orders and caps the stock-related cancellation rate at 8%? Count each paid order for the featured multipack once it is fulfilled.,2026-12-20,2026-12-23,145,cost_per_outcome,fulfilled...
case_41,campaign_04,The account team credits a single creative edit for the improvement in confirmed free-gift claims. What can we claim and where could we repeat it? A gift claim counts once an eligible participant receives confirmation that their bar will be sent.,2026-12-12,2026-12-14,135,cost_pe...
case_43,campaign_09,Can we commit the last $160 today? The client needs retained Fold8 switcher orders and wants a plan before the booking deadline. Require at least 9 confirmed outcomes before funding an unproven option. Count one paid and fulfilled Fold8 switcher order per eligible household if th...
```

### sample_marketing_requests.csv
- **Row count:** 37
- **Columns (13):** `['case_id', 'campaign_id', 'question', 'as_of', 'decision_deadline', 'budget_usd', 'objective', 'success_event', 'outcome_value_usd', 'incentive_cost_usd', 'secondary_metric', 'secondary_operator', 'secondary_limit_pct']`

| Column | Dtype | Nulls | Distinct |
| --- | --- | ---: | ---: |
| `case_id` | `object` | 0 | 37 |
| `campaign_id` | `object` | 0 | 30 |
| `question` | `object` | 0 | 37 |
| `as_of` | `object` | 0 | 36 |
| `decision_deadline` | `object` | 0 | 36 |
| `budget_usd` | `float64` | 0 | 24 |
| `objective` | `object` | 0 | 3 |
| `success_event` | `object` | 0 | 30 |
| `outcome_value_usd` | `float64` | 35 | 2 |
| `incentive_cost_usd` | `float64` | 37 | 0 |
| `secondary_metric` | `object` | 0 | 30 |
| `secondary_operator` | `object` | 0 | 2 |
| `secondary_limit_pct` | `float64` | 0 | 18 |

#### Low-Cardinality Columns (<= 20 distinct)
- `objective`: {'cost_per_outcome': 34, 'net_value': 2, 'max_confirmed_outcomes': 1}
- `outcome_value_usd`: {nan: 35, 26.0: 1, 42.0: 1}
- `secondary_operator`: {'<=': 33, '>=': 4}
- `secondary_limit_pct`: {10.0: 5, 8.0: 4, 6.0: 4, 7.0: 3, 12.0: 3, 9.0: 3, 11.0: 2, 14.0: 2, 18.0: 2, 92.0: 1, 13.0: 1, 15.0: 1, 89.0: 1, 5.0: 1, 4.0: 1, 94.0: 1, 90.0: 1, 16.0: 1}

- `as_of`: format=`YYYY-MM-DD`, min=`2026-01-17`, max=`2026-12-17`, unparseable=0 []
- `decision_deadline`: format=`YYYY-MM-DD`, min=`2026-01-20`, max=`2026-12-19`, unparseable=0 []
- `budget_usd`: min=`0.0`, max=`200.0`, non_numeric=0 []
- `outcome_value_usd`: min=`26.0`, max=`42.0`, non_numeric=0 []
- `secondary_operator` distinct: {'<=': 33, '>=': 4}
- `secondary_metric` distinct: {'seven_day_uninstall_rate': 4, 'workflow_verification_failure_rate': 3, 'dealer_no_show_rate': 2, 'paid_pickup_cancellation_rate': 2, 'late_gift_fulfillment_rate': 1, 'kit_request_rejection_rate': 1, 'compatible_case_return_rate': 1, 'trade_in_estimate_disqualification_rate': 1, 'fold8_switcher_return_rate': 1, 'ai_factory_guide_delivery_success_rate': 1, 'playset_return_rate': 1, 'gift_claim_rejection_rate': 1, 'guide_delivery_failure_rate': 1, 'port_completion_failure_rate': 1, 'first_session_eligibility_rejection_rate': 1, 'two_channel_publish_success_rate': 1, 'qualified_demo_no_show_rate': 1, 'parlour_code_rejection_rate': 1, 'substitution_rate': 1, 'first_delivery_failure_rate': 1, 'air_monarch_return_rate': 1, 'multipack_stock_cancellation_rate': 1, 'test_checkout_misrouting_rate': 1, 'published_workflow_verification_rate': 1, 'coastal_collection_return_rate': 1, 'soundgear_clips_return_rate': 1, 'featured_bar_substitution_rate': 1, 'sandbox_publish_verification_rate': 1, 'starter_review_test_failure_rate': 1, 'first_order_delivery_failure_rate': 1}

#### 5 Example Rows (verbatim)
```csv
case_id,campaign_id,question,as_of,decision_deadline,budget_usd,objective,success_event,outcome_value_usd,incentive_cost_usd,secondary_metric,secondary_operator,secondary_limit_pct
case_01,campaign_03,"Boston's cheaper Starbucks video is on the booking list and Seattle has a video and a text ad under review. Divide the $180 using the completed Boston comparison and the Seattle reports visible at cutoff. Explain why the pending Seattle text result cannot change today's booking,...
case_02,campaign_01,"An IKEA reviewer copied the 30 Chicago kit requests into the approval sheet. Find the delivery those requests came from and check whether that audience can be booked. Put together the New York and Chicago allocation with the $171 on hand and show why the city name alone gives th...
case_03,campaign_02,"Target has a Chicago holiday pickup slot open. The Chicago creative with the most eligible fulfilled units also logged late orders. Work out the largest number of late orders that its reviewed cohort could tolerate under the limit. Then book the slot and account for the Twin Cit...
case_04,campaign_03,"Store ops needs a Seattle Starbucks booking today. One uninstall report will arrive tomorrow. Using only today's evidence, choose the pickup ad and check whether tomorrow's pending variant would beat it on cost per fulfilled order if that variant cleared the uninstall limit. Bos...
case_05,campaign_04,Cadbury can still book ads around participating Secret Santa posters in Greater London and the West Midlands. Turn the confirmed gift claims for your two selected placements into claims per $100 of observed ad spend so the field team knows which booking to call first. Use the rev...
```

### sample_output.csv
- **Row count:** 37
- **Columns (8):** `['case_id', 'allocations_json', 'unallocated_budget_usd', 'decision_metrics_json', 'creative_recommendations_json', 'comparisons_json', 'evidence_refs_json', 'rationale']`

| Column | Dtype | Nulls | Distinct |
| --- | --- | ---: | ---: |
| `case_id` | `object` | 0 | 37 |
| `allocations_json` | `object` | 0 | 36 |
| `unallocated_budget_usd` | `int64` | 0 | 21 |
| `decision_metrics_json` | `object` | 0 | 37 |
| `creative_recommendations_json` | `object` | 0 | 7 |
| `comparisons_json` | `object` | 0 | 8 |
| `evidence_refs_json` | `object` | 0 | 37 |
| `rationale` | `object` | 0 | 37 |

#### Low-Cardinality Columns (<= 20 distinct)
- `creative_recommendations_json`: {'[]': 30, '[{"ad_variant_id":"ad_139","element":"second sentence of the copy","reference":"Run the assigned steps and check the result in your practice organization.","proposed_change":"Replace the second sentence with “In your practice organization, compare the generated release notes with the expected output.”","reason":"Name the exact check users need to complete.","source_id":"ad_139"}]': 2, '[{"ad_variant_id":"ad_13","element":"video opening","reference":"00:03–00:04","proposed_change":"Open with the phone shot and the on-screen line “Order ahead in the app.”","reason":"The phone shot gives viewers a clear next step. Test it up front and measure completed orders.","source_id":"video-segment_02"}]': 1, '[{"ad_variant_id":"ad_137","element":"primary copy","proposed_change":"Lead with “Run the assigned starter tests before you submit your review.”"}]': 1, '[{"ad_variant_id":"ad_102","element":"cup count","proposed_change":"Make a two-cup version of the oolong still. Keep the drink, background, and caption.","reference":"The winning still shows one Da Hong Pao oolong cup."}]': 1, '[{"ad_variant_id":"ad_85","element":"delivery copy","proposed_change":"Test a first-order delivery line that the client can actually offer."}]': 1, '[{"ad_variant_id":"ad_13","element":"opening shot","reference":"00:04–00:07.8","proposed_change":"Open on the pickup-time selector.","source_id":"video-segment_473","reason":"The selector drew 29 CTA clicks from 549 starts at that point. That gives us a shot to test up front."}]': 1}
- `comparisons_json`: {'[]': 30, '[{"status":"analyzed","comparison_id":"ab-test_01","arms":["arm_01","arm_02"],"varied":["video attached versus text only"],"held_fixed":["copy","CTA","offer","audience","placement","spend"],"finding":"Video was cheaper at $6 per fulfilled order, but 12% uninstalls missed the 10% limit. Text passed at 4% and cost $9 per order."},{"status":"proposed","comparison_id":null,"arms":["current opening","order ahead shown first"],"varied":["opening scene"],"held_fixed":["Seattle audience","copy","CTA","offer","placement"],"decision_rule":"Switch if the edit lowers cost per fulfilled first order and seven-day uninstalls stay at or below 10% after both arms settle."}]': 1, '[{"status":"proposed","held_fixed":["video","audience","placement","budget"],"decision_rule":"Switch if reviews of passing changes get cheaper and starter-review failures stay at or below 16%.","varied":["starter-test instruction"],"comparison_id":null,"arms":["Current ad_137 copy","ad_137 with a starter-test instruction"]}]': 1, '[{"status":"analyzed","arms":["arm_01","arm_02"],"held_fixed":["audience","placement","caption","spend"],"comparison_id":"ab-test_32","varied":["flavor","composition"],"finding":"At $36 per arm, oolong had 18 fulfilled pickups at $2 each and 2% cancellations. Matcha had 12 at $3 each and 3% cancellations. Oolong’s 50% lift applies to the still as tested. Both the flavor and cup count changed."},{"status":"proposed","comparison_id":null,"arms":["Current one-cup oolong still (ad_102)","Matched two-cup oolong still"],"varied":["Number of oolong cups shown"],"held_fixed":["oolong flavor","caption","offer","Los Angeles pickup audience","placement","delivery dates","arm spend"],"decision_rule":"Switch to two cups if cost per fulfilled pickup falls and paid pickup cancellations stay at or below 8%. Otherwise keep one cup."}]': 1, '[{"status":"proposed","held_fixed":["price","placement","audience"],"decision_rule":"Switch if the delivery line lowers cost per eligible first delivered app order and delivery failures stay at or below 10%.","varied":["approved delivery copy"],"comparison_id":null,"arms":["Current ad_85 copy","ad_85 with the approved first-order delivery message"]}]': 1, '[{"status":"proposed","held_fixed":["copy","store audience","offer"],"decision_rule":"Switch if the pickup selector lowers cost per fulfilled first app order and seven-day uninstalls stay at or below 10%.","varied":["opening shot"],"comparison_id":null,"arms":["Current pickup video opening","Pickup-time selector first"]}]': 1, '[{"status":"proposed","comparison_id":null,"arms":["A: ad_139 with its current verification instruction","B: ad_139 with the second sentence spelling out the expected-output check"],"varied":["Wording of the verification instruction in the second sentence"],"held_fixed":["Opening line","Release-notes video","Download CTA","Assigned workflow","Northeast iOS Facebook Feed audience","Dates","Media budget per arm"],"estimated_cost_usd":50,"available_for_test_usd":60,"fits_budget":true,"decision_rule":"Split the eligible audience at random. Once results settle, switch to B if verified workflows cost less and verification failures stay at or below 6%. Keep A if the result is unclear."}]': 1, '[{"status":"proposed","comparison_id":null,"arms":["A: ad_139 with its current verification instruction","B: ad_139 with the second sentence spelling out the expected-output check"],"varied":["Wording of the verification instruction in the second sentence"],"held_fixed":["Opening line","Release-notes video","Download CTA","Assigned workflow","Northeast iOS Facebook Feed audience","Dates","Media budget per arm"],"estimated_cost_usd":50,"available_for_test_usd":30,"fits_budget":false,"decision_rule":"Split the eligible audience at random. Once results settle, switch to B if verified workflows cost less and verification failures stay at or below 6%. Keep A if the result is unclear."}]': 1}


#### 5 Example Rows (verbatim)
```csv
case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale
case_01,"[{""ad_variant_id"":""ad_12"",""scope"":{""scope_id"":""scope_110""},""allocation_usd"":55},{""ad_variant_id"":""ad_13"",""scope"":{""scope_id"":""scope_29""},""allocation_usd"":110}]",15,"[{""ad_variant_id"":""ad_13"",""scope"":{""scope_id"":""scope_110""},""primary"":{""name"":""cost_per_...
case_02,"[{""ad_variant_id"":""ad_05"",""scope"":{""scope_id"":""scope_54""},""allocation_usd"":77},{""ad_variant_id"":""ad_04"",""scope"":{""scope_id"":""scope_40""},""allocation_usd"":77}]",17,"[{""ad_variant_id"":""ad_01"",""scope"":{""scope_id"":""scope_40""},""spend_usd"":62.0,""qualifying_outc...
case_03,"[{""ad_variant_id"":""ad_06"",""scope"":{""scope_id"":""scope_76""},""allocation_usd"":73}]",112,"[{""ad_variant_id"":""ad_08"",""scope"":{""scope_id"":""scope_115""},""spend_usd"":64.0,""qualifying_outcomes"":17,""primary"":{""name"":""max_confirmed_outcomes"",""unit"":""count"",""value"":...
case_04,"[{""ad_variant_id"":""ad_16"",""scope"":{""scope_id"":""scope_69""},""allocation_usd"":81}]",84,"[{""ad_variant_id"":""ad_14"",""scope"":{""scope_id"":""scope_69""},""spend_usd"":64.0,""qualifying_outcomes"":19,""primary"":{""name"":""cost_per_outcome"",""unit"":""USD"",""value"":3.37,""sta...
case_05,"[{""ad_variant_id"":""ad_21"",""scope"":{""scope_id"":""scope_117""},""allocation_usd"":87},{""ad_variant_id"":""ad_23"",""scope"":{""scope_id"":""scope_88""},""allocation_usd"":74}]",21,"[{""ad_variant_id"":""ad_22"",""scope"":{""scope_id"":""scope_88""},""spend_usd"":72.0,""qualifying_out...
```

### output.csv
- **Row count:** 0
- **Columns (8):** `['case_id', 'allocations_json', 'unallocated_budget_usd', 'decision_metrics_json', 'creative_recommendations_json', 'comparisons_json', 'evidence_refs_json', 'rationale']`

| Column | Dtype | Nulls | Distinct |
| --- | --- | ---: | ---: |
| `case_id` | `object` | 0 | 0 |
| `allocations_json` | `object` | 0 | 0 |
| `unallocated_budget_usd` | `object` | 0 | 0 |
| `decision_metrics_json` | `object` | 0 | 0 |
| `creative_recommendations_json` | `object` | 0 | 0 |
| `comparisons_json` | `object` | 0 | 0 |
| `evidence_refs_json` | `object` | 0 | 0 |
| `rationale` | `object` | 0 | 0 |


#### 5 Example Rows (verbatim)
```csv
case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale
```

## 2. SQLite Databases
### ads.sqlite
#### Table `ads` (221 rows)
```sql
CREATE TABLE "ads" (
            ad_id TEXT PRIMARY KEY NOT NULL,
            campaign_id TEXT NOT NULL,
            ad_copy TEXT,
            cta TEXT,
            media_path TEXT NOT NULL DEFAULT '',
            ad_source TEXT NOT NULL CHECK (ad_source IN ('campaign','peer')),
            brand TEXT NOT NULL,
            UNIQUE (campaign_id, ad_id)
        )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `ad_id` | `TEXT` | `object` | 0 | 221 |
| `campaign_id` | `TEXT` | `object` | 0 | 30 |
| `ad_copy` | `TEXT` | `object` | 3 | 168 |
| `cta` | `TEXT` | `object` | 18 | 19 |
| `media_path` | `TEXT` | `object` | 0 | 81 |
| `ad_source` | `TEXT` | `object` | 0 | 2 |
| `brand` | `TEXT` | `object` | 0 | 40 |

- Text `cta` (<=20 distinct): {'Shop Now': 51, 'Learn More': 51, None: 18, 'Install Now': 17, 'Download': 16, 'Learn more': 15, 'Shop now': 14, 'Sign Up': 11, 'Schedule a test post': 6, 'See Details': 5, 'Check trade-in value': 4, 'Book Now': 3, 'Open the starter exercise': 3, 'Get Directions': 1, 'Try the campaign exercise': 1, 'See first-order offer': 1, 'Request a demo': 1, 'See available sizes': 1, 'See details': 1, 'Check availability': 1}
- Text `ad_source` (<=20 distinct): {'campaign': 207, 'peer': 14}

5 Example Rows:
```json
[
  {
    "ad_id":"ad_28",
    "campaign_id":"campaign_06",
    "ad_copy":"Bring four eligible phones and see whether your household qualifies for the advertised AT&T unlimited plan. Review the terms before transferring your numbers.",
    "cta":"Shop Now",
    "media_path":"media\/att\/bring-your-phone-still-1448495016928983.jpg",
    "ad_source":"campaign",
    "brand":"AT&T"
  },
  {
    "ad_id":"ad_52",
    "campaign_id":"campaign_11",
    "ad_copy":"Discover the Calico Critters Red Roof Cozy Cottage\u2014your new home-sweet-home in Calico Village! \ud83c\udfe1\u2728",
    "cta":"Shop now",
    "media_path":"media\/barnes-and-noble\/calico-critters-cozy-cottage-1540755104503237.mp4",
    "ad_source":"campaign",
    "brand":"Barnes & Noble"
  },
  {
    "ad_id":"ad_121",
    "campaign_id":"campaign_25",
    "ad_copy":"Long distance sisters = saying yes to any excuse to be together \ud83e\udd79 Grateful she\u2019s always down for the adventure!!",
    "cta":"Shop now",
    "media_path":"media\/jbl\/soundgear-sisters-getaway-1148597707925628.mp4",
    "ad_source":"campaign",
    "brand":"JBL"
  },
  {
    "ad_id":"ad_116",
    "campaign_id":"campaign_24",
    "ad_copy":null,
    "cta":null,
    "media_path":"media\/lovable\/tools-that-fit-15s-2671352843267916.mp4",
    "ad_source":"campaign",
    "brand":"Lovable"
  },
  {
    "ad_id":"ad_25",
    "campaign_id":"campaign_05",
    "ad_copy":"Building APIs in financial services? Get the FinServ edition of Postman's guide to managing API sprawl and avoiding unexpected changes.",
    "cta":"Download",
    "media_path":"media\/postman\/api-platform-finserv-guide-4126846444292440.jpg",
    "ad_source":"campaign",
    "brand":"Postman"
  }
]
```

### case_scopes.sqlite
#### Table `case_scopes` (1239 rows)
```sql
CREATE TABLE case_scopes (
        scope_id TEXT PRIMARY KEY NOT NULL,
        case_id TEXT,
        country TEXT NOT NULL,
        region TEXT,
        audience TEXT NOT NULL,
        platform TEXT NOT NULL,
        channel TEXT NOT NULL,
        device TEXT,
        os TEXT,
        language TEXT,
        age_band TEXT,
        eligible INTEGER CHECK (eligible IN (0,1)),
        max_spend_usd REAL CHECK (max_spend_usd >= 0),
        CHECK (case_id IS NOT NULL AND eligible IS NOT NULL
            OR case_id IS NULL AND eligible IS NULL AND max_spend_usd IS NULL)
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `scope_id` | `TEXT` | `object` | 0 | 1239 |
| `case_id` | `TEXT` | `object` | 45 | 537 |
| `country` | `TEXT` | `object` | 0 | 20 |
| `region` | `TEXT` | `object` | 0 | 63 |
| `audience` | `TEXT` | `object` | 0 | 225 |
| `platform` | `TEXT` | `object` | 0 | 6 |
| `channel` | `TEXT` | `object` | 0 | 16 |
| `device` | `TEXT` | `object` | 0 | 3 |
| `os` | `TEXT` | `object` | 0 | 8 |
| `language` | `TEXT` | `object` | 2 | 24 |
| `age_band` | `TEXT` | `object` | 0 | 20 |
| `eligible` | `INTEGER` | `float64` | 45 | 2 |
| `max_spend_usd` | `REAL` | `float64` | 593 | 58 |

- Text `country` (<=20 distinct): {'US': 897, 'IN': 137, 'GB': 120, 'CA': 23, 'MX': 8, 'SG': 7, 'AU': 7, 'DE': 5, 'JP': 5, 'BR': 5, 'VN': 4, 'IE': 4, 'KR': 3, 'AE': 3, 'FR': 3, 'NL': 2, 'SE': 2, 'PL': 2, 'ZA': 1, 'ES': 1}
- Text `platform` (<=20 distinct): {'Facebook': 683, 'Instagram': 275, 'LinkedIn': 110, 'YouTube': 67, 'Google Ads': 64, 'Fanout': 40}
- Text `channel` (<=20 distinct): {'facebook_feed': 668, 'instagram_feed': 213, 'linkedin_feed': 110, 'youtube_in_feed': 67, 'google_display': 64, 'instagram_reels': 32, 'instagram_stories': 30, 'workspace_prompt': 20, 'app_acquisition': 8, 'composer_setup_prompt': 8, 'facebook_stories': 6, 'workspace_home_prompt': 4, 'publishing_checklist': 4, 'onboarding_after_channel_connection': 2, 'dashboard_before_channel_connection': 2, 'mixed_retail_placements': 1}
- Text `device` (<=20 distinct): {'mobile': 943, 'desktop': 254, 'tablet': 42}
- Text `os` (<=20 distinct): {'iOS': 551, 'Android': 412, 'web': 182, 'Windows': 28, 'iPadOS': 22, 'macOS': 20, 'Linux': 12, 'ChromeOS': 12}
- Text `age_band` (<=20 distinct): {'18+': 537, '25-34': 148, '18-24': 120, '25-44': 104, '35-44': 103, '35-54': 81, '45-54': 64, '55+': 48, '25–54': 10, '18–24': 8, '25–44': 6, '21–44': 2, '25–49': 1, '18–34': 1, '18–44': 1, '30–54': 1, '30–59': 1, '25–59': 1, '20–54': 1, '20–49': 1}
- Numeric `eligible`: min=`0.0`, max=`1.0`, mean=`0.6080`
- Numeric `max_spend_usd`: min=`0.0`, max=`160.0`, mean=`111.7059`

5 Example Rows:
```json
[
  {
    "scope_id":"scope_01",
    "case_id":"case_10",
    "country":"KR",
    "region":"Seoul",
    "audience":"working professionals considering a foldable phone",
    "platform":"Facebook",
    "channel":"facebook_feed",
    "device":"mobile",
    "os":"iOS",
    "language":"ko-KR",
    "age_band":"25\u201344",
    "eligible":0.0,
    "max_spend_usd":null
  },
  {
    "scope_id":"scope_02",
    "case_id":"case_06",
    "country":"US",
    "region":"United States",
    "audience":"platform engineering leads",
    "platform":"Facebook",
    "channel":"facebook_feed",
    "device":"mobile",
    "os":"iOS",
    "language":"en-US",
    "age_band":"18+",
    "eligible":1.0,
    "max_spend_usd":74.0
  },
  {
    "scope_id":"scope_03",
    "case_id":"case_30",
    "country":"SG",
    "region":"Singapore",
    "audience":"internal developer-tooling and platform engineering teams",
    "platform":"Facebook",
    "channel":"facebook_feed",
    "device":"desktop",
    "os":"web",
    "language":"en-SG",
    "age_band":"25\u201349",
    "eligible":0.0,
    "max_spend_usd":null
  },
  {
    "scope_id":"scope_04",
    "case_id":"case_04",
    "country":"US",
    "region":"Boston",
    "audience":"commuters who have already placed an app order",
    "platform":"Facebook",
    "channel":"facebook_feed",
    "device":"mobile",
    "os":"iOS",
    "language":"en-US",
    "age_band":"18+",
    "eligible":0.0,
    "max_spend_usd":null
  },
  {
    "scope_id":"scope_05",
    "case_id":"case_08",
    "country":"IN",
    "region":"Mumbai",
    "audience":"shoppers with compatible iPhones",
    "platform":"Instagram",
    "channel":"instagram_reels",
    "device":"mobile",
    "os":"iOS",
    "language":"en-IN",
    "age_band":"18+",
    "eligible":0.0,
    "max_spend_usd":null
  }
]
```

### ad_limits.sqlite
#### Table `ad_limits` (792 rows)
```sql
CREATE TABLE ad_limits (
        limit_id TEXT PRIMARY KEY NOT NULL,
        scope_id TEXT NOT NULL,
        ad_id TEXT NOT NULL,
        max_spend_usd REAL CHECK (max_spend_usd >= 0),
        remaining_capacity INTEGER CHECK (remaining_capacity >= 0),
        effective_on TEXT NOT NULL,
        reported_on TEXT NOT NULL,
        reason TEXT NOT NULL,
        CHECK (max_spend_usd IS NOT NULL OR remaining_capacity IS NOT NULL)
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `limit_id` | `TEXT` | `object` | 0 | 792 |
| `scope_id` | `TEXT` | `object` | 0 | 324 |
| `ad_id` | `TEXT` | `object` | 0 | 94 |
| `max_spend_usd` | `REAL` | `float64` | 0 | 76 |
| `remaining_capacity` | `INTEGER` | `float64` | 774 | 2 |
| `effective_on` | `TEXT` | `object` | 0 | 155 |
| `reported_on` | `TEXT` | `object` | 0 | 141 |
| `reason` | `TEXT` | `object` | 0 | 263 |

- Numeric `max_spend_usd`: min=`0.0`, max=`160.0`, mean=`105.7146`
- Numeric `remaining_capacity`: min=`0.0`, max=`12.0`, mean=`0.6667`

5 Example Rows:
```json
[
  {
    "limit_id":"ad-limit_01",
    "scope_id":"scope_110",
    "ad_id":"ad_12",
    "max_spend_usd":55.0,
    "remaining_capacity":12.0,
    "effective_on":"2026-06-05",
    "reported_on":"2026-06-05",
    "reason":"Boston operations cleared up to $55 of additional spend for this placement and variant."
  },
  {
    "limit_id":"ad-limit_02",
    "scope_id":"scope_114",
    "ad_id":"ad_71",
    "max_spend_usd":0.0,
    "remaining_capacity":null,
    "effective_on":"2026-05-10",
    "reported_on":"2026-05-10",
    "reason":"The creative names the other market's parlour."
  },
  {
    "limit_id":"ad-limit_03",
    "scope_id":"scope_114",
    "ad_id":"ad_74",
    "max_spend_usd":0.0,
    "remaining_capacity":null,
    "effective_on":"2026-05-10",
    "reported_on":"2026-05-10",
    "reason":"The creative names the other market's parlour."
  },
  {
    "limit_id":"ad-limit_04",
    "scope_id":"scope_63",
    "ad_id":"ad_72",
    "max_spend_usd":0.0,
    "remaining_capacity":null,
    "effective_on":"2026-05-10",
    "reported_on":"2026-05-10",
    "reason":"The creative names the other market's parlour."
  },
  {
    "limit_id":"ad-limit_05",
    "scope_id":"scope_93",
    "ad_id":"ad_69",
    "max_spend_usd":30.0,
    "remaining_capacity":null,
    "effective_on":"2026-12-17",
    "reported_on":"2026-12-17",
    "reason":"The available stock supports only $30 of additional spend for this version in the scope."
  }
]
```

### delivery_report.sqlite
#### Table `delivery_report` (2155 rows)
```sql
CREATE TABLE delivery_report (
        delivery_id TEXT PRIMARY KEY NOT NULL,
        scope_id TEXT NOT NULL,
        delivery_date TEXT NOT NULL,
        impressions INTEGER NOT NULL CHECK (impressions >= 0),
        clicks INTEGER NOT NULL CHECK (clicks >= 0),
        interactions INTEGER CHECK (interactions >= 0),
        video_starts INTEGER CHECK (video_starts >= 0),
        spend_usd REAL NOT NULL CHECK (spend_usd >= 0),
        ad_id TEXT NOT NULL
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `delivery_id` | `TEXT` | `object` | 0 | 2155 |
| `scope_id` | `TEXT` | `object` | 0 | 1236 |
| `delivery_date` | `TEXT` | `object` | 0 | 344 |
| `impressions` | `INTEGER` | `int64` | 0 | 1976 |
| `clicks` | `INTEGER` | `int64` | 0 | 1360 |
| `interactions` | `INTEGER` | `int64` | 0 | 1449 |
| `video_starts` | `INTEGER` | `float64` | 1252 | 758 |
| `spend_usd` | `REAL` | `float64` | 0 | 962 |
| `ad_id` | `TEXT` | `object` | 0 | 221 |

- Date/time `delivery_date`: format=`YYYY-MM-DD`, min=`2025-02-18`, max=`2026-12-09`, unparseable=0 []
- Numeric `impressions`: min=`2903`, max=`496802`, mean=`43872.7842`
- Numeric `clicks`: min=`56`, max=`19011`, mean=`1387.2849`
- Numeric `interactions`: min=`63`, max=`21641`, mean=`1777.8450`
- Numeric `video_starts`: min=`420.0`, max=`98644.0`, mean=`11218.1074`
- Numeric `spend_usd`: min=`36.0`, max=`4187.54`, mean=`516.6475`

5 Example Rows:
```json
[
  {
    "delivery_id":"delivery_01",
    "scope_id":"scope_110",
    "delivery_date":"2026-05-26",
    "impressions":6400,
    "clicks":168,
    "interactions":245,
    "video_starts":1040.0,
    "spend_usd":72.0,
    "ad_id":"ad_13"
  },
  {
    "delivery_id":"delivery_02",
    "scope_id":"scope_110",
    "delivery_date":"2026-05-26",
    "impressions":6400,
    "clicks":132,
    "interactions":164,
    "video_starts":null,
    "spend_usd":72.0,
    "ad_id":"ad_12"
  },
  {
    "delivery_id":"delivery_03",
    "scope_id":"scope_29",
    "delivery_date":"2026-05-27",
    "impressions":7550,
    "clicks":193,
    "interactions":271,
    "video_starts":1180.0,
    "spend_usd":90.0,
    "ad_id":"ad_13"
  },
  {
    "delivery_id":"delivery_04",
    "scope_id":"scope_29",
    "delivery_date":"2026-05-31",
    "impressions":7430,
    "clicks":151,
    "interactions":184,
    "video_starts":null,
    "spend_usd":90.0,
    "ad_id":"ad_12"
  },
  {
    "delivery_id":"delivery_05",
    "scope_id":"scope_54",
    "delivery_date":"2026-01-06",
    "impressions":6611,
    "clicks":108,
    "interactions":114,
    "video_starts":null,
    "spend_usd":68.0,
    "ad_id":"ad_02"
  }
]
```

### outcome_reports.sqlite
#### Table `outcome_reports` (4571 rows)
```sql
CREATE TABLE outcome_reports (
        report_id TEXT PRIMARY KEY NOT NULL,
        delivery_id TEXT NOT NULL,
        event TEXT NOT NULL,
        stage TEXT NOT NULL CHECK (stage IN ('funnel','outcome')),
        count INTEGER CHECK (count >= 0),
        reported_on TEXT NOT NULL,
        settles_on TEXT,
        measurement_definition TEXT,
        CHECK (settles_on IS NULL OR (count IS NULL AND settles_on >= reported_on)),
        UNIQUE (delivery_id,event,reported_on)
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `report_id` | `TEXT` | `object` | 0 | 4571 |
| `delivery_id` | `TEXT` | `object` | 0 | 2155 |
| `event` | `TEXT` | `object` | 0 | 82 |
| `stage` | `TEXT` | `object` | 0 | 2 |
| `count` | `INTEGER` | `float64` | 62 | 861 |
| `reported_on` | `TEXT` | `object` | 0 | 492 |
| `settles_on` | `TEXT` | `object` | 4509 | 57 |
| `measurement_definition` | `TEXT` | `object` | 4049 | 166 |

- Text `stage` (<=20 distinct): {'funnel': 2289, 'outcome': 2282}
- Numeric `count`: min=`0.0`, max=`15552.0`, mean=`304.5352`
- `outcome_reports.event` distinct (top 30): {'guide_form_submitted': 125, 'first_fulfilled_attributed_app_order': 89, 'outbound_click': 89, 'first_paid_delivered_eligible_app_order': 87, 'net_fulfilled_featured_apple_unit': 84, 'confirmed_eligible_kit_request': 82, 'retained_eligible_playset_order': 80, 'fulfilled_paid_featured_tiramisu_drink_order': 80, 'featured_units_ordered': 80, 'retained_eligible_coastal_collection_order': 80, 'first_verified_assigned_workflow_after_install': 80, 'confirmed_eligible_gift_claim': 78, 'four_distinct_lines_active_and_ports_complete': 78, 'first_app_order_started': 77, 'attributed_new_install': 77, 'fulfilled_eligible_first_grocery_order': 76, 'first_completed_assigned_test_mode_checkout': 76, 'featured_drink_order_placed': 76, 'first_confirmed_two_channel_cross_post': 76, 'playset_order_placed': 76, 'coastal_order_placed': 76, 'verified_first_published_working_project': 76, 'verified_eligible_in_store_purchase': 76, 'retained_order_with_featured_creme_bar': 74, 'verified_first_sandbox_campaign_published': 74, 'fulfilled_featured_multipack_order': 74, 'gift_claim_started': 74, 'kit_request_started': 72, 'first_submitted_review_of_passing_agent_change': 72, 'parlour_directions_tap': 72}
- `outcome_reports.stage` distinct (top 30): {'funnel': 2289, 'outcome': 2282}

5 Example Rows:
```json
[
  {
    "report_id":"outcome-report_01",
    "delivery_id":"delivery_01",
    "event":"attributed_new_install",
    "stage":"funnel",
    "count":25.0,
    "reported_on":"2026-05-29",
    "settles_on":null,
    "measurement_definition":null
  },
  {
    "report_id":"outcome-report_02",
    "delivery_id":"delivery_01",
    "event":"first_fulfilled_attributed_app_order",
    "stage":"outcome",
    "count":12.0,
    "reported_on":"2026-05-29",
    "settles_on":null,
    "measurement_definition":null
  },
  {
    "report_id":"outcome-report_03",
    "delivery_id":"delivery_02",
    "event":"attributed_new_install",
    "stage":"funnel",
    "count":25.0,
    "reported_on":"2026-05-29",
    "settles_on":null,
    "measurement_definition":null
  },
  {
    "report_id":"outcome-report_04",
    "delivery_id":"delivery_02",
    "event":"first_fulfilled_attributed_app_order",
    "stage":"outcome",
    "count":8.0,
    "reported_on":"2026-05-29",
    "settles_on":null,
    "measurement_definition":null
  },
  {
    "report_id":"outcome-report_05",
    "delivery_id":"delivery_03",
    "event":"attributed_new_install",
    "stage":"funnel",
    "count":30.0,
    "reported_on":"2026-05-30",
    "settles_on":null,
    "measurement_definition":null
  }
]
```

### secondary_reports.sqlite
#### Table `secondary_reports` (2193 rows)
```sql
CREATE TABLE secondary_reports (
        report_id TEXT PRIMARY KEY NOT NULL,
        delivery_id TEXT NOT NULL,
        metric TEXT NOT NULL,
        numerator INTEGER CHECK (numerator BETWEEN 0 AND denominator),
        denominator INTEGER CHECK (denominator >= 0),
        window_days INTEGER NOT NULL CHECK (window_days >= 0),
        reported_on TEXT NOT NULL,
        settles_on TEXT,
        CHECK (numerator IS NULL OR denominator IS NOT NULL),
        CHECK (settles_on IS NULL OR (numerator IS NULL AND settles_on >= reported_on)),
        UNIQUE (delivery_id,metric,reported_on)
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `report_id` | `TEXT` | `object` | 0 | 2193 |
| `delivery_id` | `TEXT` | `object` | 0 | 2096 |
| `metric` | `TEXT` | `object` | 0 | 61 |
| `numerator` | `INTEGER` | `float64` | 77 | 117 |
| `denominator` | `INTEGER` | `int64` | 0 | 617 |
| `window_days` | `INTEGER` | `int64` | 0 | 7 |
| `reported_on` | `TEXT` | `object` | 0 | 431 |
| `settles_on` | `TEXT` | `object` | 2116 | 39 |

- Numeric `numerator`: min=`0.0`, max=`194.0`, mean=`28.6720`
- Numeric `denominator`: min=`6`, max=`2227`, mean=`366.1062`
- Numeric `window_days`: min=`2`, max=`8`, mean=`3.9498`
- `secondary_reports.numerator`: total=2193, None=77, contains_slash=0, sample=['3.0', '1.0', '1.0', '0.0', '5.0']
- `secondary_reports.denominator`: total=2193, None=0, contains_slash=0, sample=['25', '25', '30', '28', '28']

5 Example Rows:
```json
[
  {
    "report_id":"secondary-report_01",
    "delivery_id":"delivery_01",
    "metric":"seven_day_uninstall_rate",
    "numerator":3.0,
    "denominator":25,
    "window_days":7,
    "reported_on":"2026-06-03",
    "settles_on":null
  },
  {
    "report_id":"secondary-report_02",
    "delivery_id":"delivery_02",
    "metric":"seven_day_uninstall_rate",
    "numerator":1.0,
    "denominator":25,
    "window_days":7,
    "reported_on":"2026-06-03",
    "settles_on":null
  },
  {
    "report_id":"secondary-report_03",
    "delivery_id":"delivery_03",
    "metric":"seven_day_uninstall_rate",
    "numerator":1.0,
    "denominator":30,
    "window_days":7,
    "reported_on":"2026-06-04",
    "settles_on":null
  },
  {
    "report_id":"secondary-report_04",
    "delivery_id":"delivery_04",
    "metric":"seven_day_uninstall_rate",
    "numerator":null,
    "denominator":28,
    "window_days":7,
    "reported_on":"2026-06-05",
    "settles_on":"2026-06-08"
  },
  {
    "report_id":"secondary-report_05",
    "delivery_id":"delivery_04",
    "metric":"seven_day_uninstall_rate",
    "numerator":0.0,
    "denominator":28,
    "window_days":7,
    "reported_on":"2026-06-08",
    "settles_on":null
  }
]
```

### ab_tests.sqlite
#### Table `ab_tests` (210 rows)
```sql
CREATE TABLE "ab_tests" (
        comparison_id TEXT NOT NULL,
        arm_id TEXT NOT NULL,
        delivery_id TEXT NOT NULL,
        assignment_method TEXT NOT NULL,
        changed_element TEXT NOT NULL,
        held_fixed TEXT NOT NULL,
        reported_on TEXT NOT NULL,
        PRIMARY KEY (comparison_id,arm_id,delivery_id)
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `comparison_id` | `TEXT` | `object` | 0 | 98 |
| `arm_id` | `TEXT` | `object` | 0 | 2 |
| `delivery_id` | `TEXT` | `object` | 0 | 210 |
| `assignment_method` | `TEXT` | `object` | 0 | 195 |
| `changed_element` | `TEXT` | `object` | 0 | 126 |
| `held_fixed` | `TEXT` | `object` | 0 | 118 |
| `reported_on` | `TEXT` | `object` | 0 | 66 |

- Text `arm_id` (<=20 distinct): {'arm_02': 112, 'arm_01': 98}

5 Example Rows:
```json
[
  {
    "comparison_id":"ab-test_01",
    "arm_id":"arm_01",
    "delivery_id":"delivery_01",
    "assignment_method":"Arm A drew its control group at random from \u201cnew eligible iPhone customers\u201d. Starbucks ran this ad in Boston on 2026-05-26.",
    "changed_element":"This is the Starbucks control in Boston. The caption opens with \u201cOn a tight break? Order in the Starbucks app and choose a pickup time at a participating store.\u201d The button reads \u201cInstall Now\u201d. Arm B contains the change. The attachment changed from video to text only.",
    "held_fixed":"Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks control ran on Facebook feed in Boston on 2026-05-26.",
    "reported_on":"2026-06-03"
  },
  {
    "comparison_id":"ab-test_01",
    "arm_id":"arm_02",
    "delivery_id":"delivery_02",
    "assignment_method":"Arm B received a randomized share of \u201cnew eligible iPhone customers\u201d. Starbucks ran this ad in Boston on 2026-05-26.",
    "changed_element":"This is the Starbucks treatment in Boston. The caption opens with \u201cOn a tight break? Order in the Starbucks app and choose a pickup time at a participating store.\u201d The button reads \u201cInstall Now\u201d. The attachment changed from video to text only.",
    "held_fixed":"Both arms shared copy, CTA label, offer, audience, placement, delivery dates, and total arm spend. The Starbucks treatment ran on Facebook feed in Boston on 2026-05-26.",
    "reported_on":"2026-06-03"
  },
  {
    "comparison_id":"ab-test_32",
    "arm_id":"arm_01",
    "delivery_id":"delivery_517",
    "assignment_method":"Arm A drew its control group at random from \u201cadults in participating shops\u2019 pickup areas\u201d. CHAGEE ran this ad in Los Angeles on 2026-07-02.",
    "changed_element":"This is the CHAGEE control in Los Angeles. The caption opens with \u201cWhich tiramisu tea are you picking up? Choose Da Hong Pao oolong or matcha at a participating CHAGEE\u2026\u201d The ad has no CTA label. Arm B contains the change. The product image changed in both cup composition and featured flavor.",
    "held_fixed":"Both arms shared audience, placement, caption, and total arm spend. The CHAGEE control ran on Facebook feed in Los Angeles on 2026-07-02.",
    "reported_on":"2026-07-12"
  },
  {
    "comparison_id":"ab-test_32",
    "arm_id":"arm_02",
    "delivery_id":"delivery_518",
    "assignment_method":"Arm B received a randomized share of \u201cadults in participating shops\u2019 pickup areas\u201d. CHAGEE ran this ad in Los Angeles on 2026-07-02.",
    "changed_element":"This is the CHAGEE treatment in Los Angeles. The caption opens with \u201cWhich tiramisu tea are you picking up? Choose Da Hong Pao oolong or matcha at a participating CHAGEE\u2026\u201d The ad has no CTA label. The product image changed in both cup composition and featured flavor.",
    "held_fixed":"Both arms shared audience, placement, caption, and total arm spend. The CHAGEE treatment ran on Facebook feed in Los Angeles on 2026-07-02.",
    "reported_on":"2026-07-12"
  },
  {
    "comparison_id":"ab-test_539",
    "arm_id":"arm_01",
    "delivery_id":"delivery_523",
    "assignment_method":"IKEA ran this ad in New York City on 2025-12-06. Arm A drew its control group at random from \u201cDresser owners looking up anchoring instructions\u201d.",
    "changed_element":"This is the IKEA control in New York City. The caption opens with \u201cOwn an eligible IKEA dresser and need a replacement wall anchor? Check your model and request the free\u2026\u201d The button reads \u201cLearn More\u201d. Arm B contains the change. Added an opening line to the existing ad copy.",
    "held_fixed":"Both arms shared audience eligibility, platform and placement, delivery dates, media asset, offer, original body copy, CTA label, and total arm spend. The IKEA control ran on Instagram feed in New York City on 2025-12-06.",
    "reported_on":"2025-12-15"
  }
]
```

### video_segment_metrics.sqlite
#### Table `video_segment_metrics` (594 rows)
```sql
CREATE TABLE video_segment_metrics (
        segment_report_id TEXT PRIMARY KEY NOT NULL,
        delivery_id TEXT NOT NULL,
        segment_start_ms INTEGER NOT NULL CHECK (segment_start_ms >= 0),
        segment_end_ms INTEGER NOT NULL CHECK (segment_end_ms > segment_start_ms),
        playbacks_at_start INTEGER NOT NULL CHECK (playbacks_at_start >= 0),
        playbacks_at_end INTEGER NOT NULL CHECK (playbacks_at_end BETWEEN 0 AND playbacks_at_start),
        cta_clicks INTEGER CHECK (cta_clicks >= 0),
        reported_on TEXT NOT NULL
    )
```
| Column | Declared Type | Pandas Dtype | Nulls | Distinct |
| --- | --- | --- | ---: | ---: |
| `segment_report_id` | `TEXT` | `object` | 0 | 594 |
| `delivery_id` | `TEXT` | `object` | 0 | 270 |
| `segment_start_ms` | `INTEGER` | `int64` | 0 | 79 |
| `segment_end_ms` | `INTEGER` | `int64` | 0 | 110 |
| `playbacks_at_start` | `INTEGER` | `int64` | 0 | 433 |
| `playbacks_at_end` | `INTEGER` | `int64` | 0 | 411 |
| `cta_clicks` | `INTEGER` | `int64` | 0 | 86 |
| `reported_on` | `TEXT` | `object` | 0 | 60 |

- Numeric `segment_start_ms`: min=`0`, max=`34610`, mean=`2592.0438`
- Numeric `segment_end_ms`: min=`550`, max=`35800`, mean=`5139.0303`
- Numeric `playbacks_at_start`: min=`243`, max=`18648`, mean=`2741.2273`
- Numeric `playbacks_at_end`: min=`134`, max=`16305`, mean=`2194.0488`
- Numeric `cta_clicks`: min=`0`, max=`304`, mean=`22.5993`
- `video_segment_metrics.playbacks_at_start`: total=594, None=0, contains_arrow=0, sample=['1180', '690', '567', '390', '893']
- `video_segment_metrics.playbacks_at_end`: total=594, None=0, contains_arrow=0, sample=['690', '580', '390', '275', '601']

5 Example Rows:
```json
[
  {
    "segment_report_id":"video-segment_01",
    "delivery_id":"delivery_03",
    "segment_start_ms":0,
    "segment_end_ms":3000,
    "playbacks_at_start":1180,
    "playbacks_at_end":690,
    "cta_clicks":14,
    "reported_on":"2026-05-28"
  },
  {
    "segment_report_id":"video-segment_02",
    "delivery_id":"delivery_03",
    "segment_start_ms":3000,
    "segment_end_ms":4000,
    "playbacks_at_start":690,
    "playbacks_at_end":580,
    "cta_clicks":36,
    "reported_on":"2026-05-28"
  },
  {
    "segment_report_id":"video-segment_03",
    "delivery_id":"delivery_45",
    "segment_start_ms":0,
    "segment_end_ms":3100,
    "playbacks_at_start":567,
    "playbacks_at_end":390,
    "cta_clicks":10,
    "reported_on":"2026-05-17"
  },
  {
    "segment_report_id":"video-segment_04",
    "delivery_id":"delivery_45",
    "segment_start_ms":3100,
    "segment_end_ms":6400,
    "playbacks_at_start":390,
    "playbacks_at_end":275,
    "cta_clicks":2,
    "reported_on":"2026-05-17"
  },
  {
    "segment_report_id":"video-segment_05",
    "delivery_id":"delivery_46",
    "segment_start_ms":0,
    "segment_end_ms":3100,
    "playbacks_at_start":893,
    "playbacks_at_end":601,
    "cta_clicks":1,
    "reported_on":"2026-05-17"
  }
]
```

### Referential Integrity & Orphan Counts
- `delivery_report.scope_id -> case_scopes.scope_id`: 0 orphan(s) (sample: [])
- `delivery_report.ad_id -> ads.ad_id`: 0 orphan(s) (sample: [])
- `outcome_reports.delivery_id -> delivery_report.delivery_id`: 0 orphan(s) (sample: [])
- `secondary_reports.delivery_id -> delivery_report.delivery_id`: 0 orphan(s) (sample: [])
- `video_segment_metrics.delivery_id -> delivery_report.delivery_id`: 0 orphan(s) (sample: [])
- `ab_tests.ab_tests.delivery_id -> delivery_report.delivery_id`: 0 orphan(s)
- `case_scopes.case_id -> marketing_requests.csv`: 37 not in scored (expected if in sample_marketing_requests); 0 not in either CSV

## 3. Campaign Briefs (`dataset/campaign_briefs/`)
Total files: 30

| Filename | Line Count | Section Headings |
| --- | ---: | --- |
| `amazon.md` | 18 | # Amazon · Win the first Amazon Grocery basket, ## What the campaign is about, ## Success criteria, ## Budget |
| `amul.md` | 18 | # Amul · Bring people to a new Amul parlour, ## What the campaign is about, ## Success criteria, ## Budget |
| `apple.md` | 18 | # Apple · Get more shoppers to price a phone trade-in, ## What the campaign is about, ## Success criteria, ## Budget |
| `att.md` | 18 | # AT&T · Switch the whole household, ## What the campaign is about, ## Success criteria, ## Budget |
| `barnes-and-noble.md` | 18 | # Barnes & Noble · Sell Calico Critters playsets through Barnes & Noble, ## What the campaign is about, ## Success criteria, ## Budget |
| `bose.md` | 18 | # Bose · Sell the Bose Coastal Collection before it sells out, ## What the campaign is about, ## Success criteria, ## Budget |
| `cadbury.md` | 18 | # Cadbury · Secret Santa Postal Service, ## What the campaign is about, ## Success criteria, ## Budget |
| `chagee.md` | 18 | # CHAGEE · Sell the new tiramisu teas, ## What the campaign is about, ## Success criteria, ## Budget |
| `cursor.md` | 18 | # Cursor · Get developers to review their first Cursor agent change, ## What the campaign is about, ## Success criteria, ## Budget |
| `dailyobjects.md` | 18 | # DailyObjects · Sell the Stack Leatherette case, ## What the campaign is about, ## Success criteria, ## Budget |
| `draftkings.md` | 18 | # DraftKings · Get football fans through their first app session, ## What the campaign is about, ## Success criteria, ## Budget |
| `fanout.md` | 18 | # Fanout · Publish the first cross-post, ## What the campaign is about, ## Success criteria, ## Budget |
| `flipkart.md` | 18 | # Flipkart · Turn a Flipkart app visit into a first order, ## What the campaign is about, ## Success criteria, ## Budget |
| `github.md` | 18 | # GitHub · Get more teams to complete a first GitHub Copilot app workflow, ## What the campaign is about, ## Success criteria, ## Budget |
| `hersheys.md` | 18 | # Hershey’s · Sell the new HERSHEY’S Creme Bars, ## What the campaign is about, ## Success criteria, ## Budget |
| `ikea.md` | 18 | # IKEA · Get the free wall-anchoring kit, ## What the campaign is about, ## Success criteria, ## Budget |
| `jbl.md` | 18 | # JBL · Sell Soundgear Clips for everyday plans, ## What the campaign is about, ## Success criteria, ## Budget |
| `linkedin.md` | 18 | # LinkedIn · Get B2B marketers to launch their first LinkedIn ad, ## What the campaign is about, ## Success criteria, ## Budget |
| `lovable.md` | 18 | # Lovable · Get first-time builders to publish a working project, ## What the campaign is about, ## Success criteria, ## Budget |
| `nike.md` | 18 | # Nike · Sell the Air Monarch IV on and off the field, ## What the campaign is about, ## Success criteria, ## Budget |
| `nvidia.md` | 18 | # NVIDIA · Get infrastructure teams to download the AI factory guide, ## What the campaign is about, ## Success criteria, ## Budget |
| `postman.md` | 18 | # Postman · Get more platform engineering guide downloads, ## What the campaign is about, ## Success criteria, ## Budget |
| `puma.md` | 18 | # PUMA · Turn early-access interest into a first PUMA app order, ## What the campaign is about, ## Success criteria, ## Budget |
| `ramp.md` | 18 | # Ramp · Get finance teams to attend a Ramp AI-spend demo, ## What the campaign is about, ## Success criteria, ## Budget |
| `red-bull.md` | 18 | # Red Bull · Get Red Bull into the festive shop, ## What the campaign is about, ## Success criteria, ## Budget |
| `renault.md` | 18 | # Renault · Get small fleets to a Kangoo test drive, ## What the campaign is about, ## Success criteria, ## Budget |
| `samsung.md` | 18 | # Samsung · Make the Galaxy switch feel easier, ## What the campaign is about, ## Success criteria, ## Budget |
| `starbucks.md` | 18 | # Starbucks · From ad click to first app order, ## What the campaign is about, ## Success criteria, ## Budget |
| `stripe.md` | 18 | # Stripe · Get merchants to complete their first Payment Link checkout, ## What the campaign is about, ## Success criteria, ## Budget |
| `target.md` | 18 | # Target · Sell more Apple gifts, ## What the campaign is about, ## Success criteria, ## Budget |

## 4. Media (`dataset/media/`)
File extensions: {'.mp4': 28, '.jpg': 60}

| Brand Folder | Images | Videos | Other |
| --- | ---: | ---: | ---: |
| `amazon` | 0 | 2 | 0 |
| `amul` | 2 | 0 | 0 |
| `anker-soundcore` | 2 | 0 | 0 |
| `apple` | 2 | 0 | 0 |
| `att` | 1 | 1 | 0 |
| `barnes-and-noble` | 0 | 2 | 0 |
| `best-buy` | 1 | 0 | 0 |
| `bose` | 1 | 1 | 0 |
| `cadbury` | 0 | 3 | 0 |
| `chagee` | 6 | 0 | 0 |
| `cursor` | 0 | 2 | 0 |
| `dailyobjects` | 8 | 1 | 0 |
| `draftkings` | 2 | 0 | 0 |
| `dunkin` | 1 | 0 | 0 |
| `flipkart` | 2 | 0 | 0 |
| `ford-pro-uk` | 2 | 0 | 0 |
| `github` | 0 | 2 | 0 |
| `gong-cha-vietnam` | 1 | 0 | 0 |
| `google-pixel` | 1 | 0 | 0 |
| `hersheys` | 0 | 2 | 0 |
| `ikea` | 4 | 0 | 0 |
| `jbl` | 0 | 2 | 0 |
| `lindt` | 1 | 0 | 0 |
| `linkedin` | 2 | 0 | 0 |
| `lovable` | 0 | 2 | 0 |
| `meesho` | 2 | 0 | 0 |
| `new-balance` | 1 | 0 | 0 |
| `nike` | 2 | 0 | 0 |
| `nvidia` | 2 | 0 | 0 |
| `postman` | 2 | 0 | 0 |
| `puma` | 2 | 0 | 0 |
| `ramp` | 2 | 0 | 0 |
| `red-bull` | 0 | 2 | 0 |
| `renault` | 2 | 0 | 0 |
| `samsung` | 0 | 2 | 0 |
| `square` | 2 | 0 | 0 |
| `starbucks` | 0 | 2 | 0 |
| `stripe` | 0 | 2 | 0 |
| `target` | 4 | 0 | 0 |

- **ads.media_path missing on disk (6):** ['media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg', 'media/chagee/tiramisu-teas-1-1714832280077078-01.jpg\nmedia/chagee/tiramisu-teas-1-1714832280077078-02.jpg\nmedia/chagee/tiramisu-teas-1-1714832280077078-03.jpg', 'media/chagee/tiramisu-teas-2-1891550318706123-01.jpg\nmedia/chagee/tiramisu-teas-2-1891550318706123-02.jpg\nmedia/chagee/tiramisu-teas-2-1891550318706123-03.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg', 'media/chagee/tiramisu-teas-1-1714832280077078-01.jpg\nmedia/chagee/tiramisu-teas-1-1714832280077078-02.jpg\nmedia/chagee/tiramisu-teas-1-1714832280077078-03.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-03.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg\nmedia/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg']
- **Media files on disk not referenced by ads.sqlite (11):** ['media/chagee/tiramisu-teas-1-1714832280077078-03.jpg', 'media/chagee/tiramisu-teas-2-1891550318706123-01.jpg', 'media/chagee/tiramisu-teas-2-1891550318706123-02.jpg', 'media/chagee/tiramisu-teas-2-1891550318706123-03.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-01.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-02.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-04.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-05.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-06.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-07.jpg', 'media/dailyobjects/stack-leatherette-fit-and-finish-2566306807184176-08.jpg']

## 5. Video Segment Range vs. Video Length
`ffprobe` is available; checking video durations...
Checked 28 unique videos; segments exceeding video length: 0 []

## 6. Summary
- **Files failed to load:** 0 []
- **Orphan key counts:** {'delivery_report.scope_id -> case_scopes.scope_id': 0, 'delivery_report.ad_id -> ads.ad_id': 0, 'outcome_reports.delivery_id -> delivery_report.delivery_id': 0, 'secondary_reports.delivery_id -> delivery_report.delivery_id': 0, 'video_segment_metrics.delivery_id -> delivery_report.delivery_id': 0, 'ab_tests.ab_tests.delivery_id -> delivery_report.delivery_id': 0, 'case_scopes.case_id -> marketing_requests.csv': 37, 'case_scopes.case_id -> (marketing_requests + sample_marketing_requests)': 0}
- **Missing media_path count:** 6
- **Unreferenced media files count:** 11

### Open Questions (max 5)
1. Should `case_scopes.case_id` rows that only appear in `sample_marketing_requests.csv` be excluded from `marketing_requests.csv` scoring?
2. For `secondary_reports.numerator` / `denominator` or `video_segment_metrics` string formats, should our deterministic tools parse them directly?
3. Are unreferenced media files in `dataset/media/` expected (e.g., unused variants), or should they be ignored?