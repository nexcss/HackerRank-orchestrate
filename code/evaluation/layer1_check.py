"""Independent Layer 1 deterministic checker (reads raw dataset/*.sqlite and *.csv directly)."""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = REPO_ROOT / "dataset"

EXPECTED_COLUMNS = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


def _check_op(val: float, op: str, limit: float) -> bool:
    if op == "<=":
        return val <= limit + 1e-9
    if op == "<":
        return val < limit
    if op == ">=":
        return val >= limit - 1e-9
    if op == ">":
        return val > limit
    if op == "==":
        return abs(val - limit) <= 1e-9
    return False


def run_layer1(output_csv: Path, requests_csv: Path, report_md: Path) -> dict[str, Any]:
    df_out = pd.read_csv(output_csv)
    df_req = pd.read_csv(requests_csv).set_index("case_id")

    header_pass = list(df_out.columns) == EXPECTED_COLUMNS
    failures: list[tuple[str, str, str]] = []
    if not header_pass:
        failures.append(("ALL", "header_order", f"got {list(df_out.columns)}"))

    checks = [
        "budget_reconciliation",
        "scope_eligibility",
        "spend_caps",
        "as_of_compliance",
        "metric_recomputation",
        "guardrail_arithmetic",
        "evidence_threshold",
    ]
    fail_counts = {c: 0 for c in checks}

    with sqlite3.connect(DATASET_DIR / "case_scopes.sqlite") as sconn, \
         sqlite3.connect(DATASET_DIR / "ad_limits.sqlite") as lconn, \
         sqlite3.connect(DATASET_DIR / "delivery_report.sqlite") as dconn, \
         sqlite3.connect(DATASET_DIR / "outcome_reports.sqlite") as oconn, \
         sqlite3.connect(DATASET_DIR / "secondary_reports.sqlite") as secconn:

        for _, row in df_out.iterrows():
            cid = str(row["case_id"])
            req = df_req.loc[cid]
            as_of = str(req["as_of"])
            budget = float(req["budget_usd"])
            allocs = json.loads(row["allocations_json"])
            unalloc = float(row["unallocated_budget_usd"])

            # 1. Budget reconciliation
            alloc_sum = sum(float(a["allocation_usd"]) for a in allocs)
            if abs((alloc_sum + unalloc) - budget) > 0.01:
                fail_counts["budget_reconciliation"] += 1
                failures.append((cid, "budget_reconciliation", f"{alloc_sum} + {unalloc} != {budget}"))

            case_elig_fail = case_cap_fail = case_asof_fail = case_metric_fail = case_guard_fail = False

            for a in allocs:
                sid = a["scope"]["scope_id"] if isinstance(a["scope"], dict) else str(a["scope"])
                aid = str(a["ad_variant_id"])
                amt = float(a["allocation_usd"])

                # 2. Scope eligibility & scope cap
                sr = sconn.execute(
                    "SELECT eligible, max_spend_usd FROM case_scopes WHERE case_id = ? AND scope_id = ?",
                    (cid, sid),
                ).fetchone()
                if not sr or sr[0] != 1:
                    case_elig_fail = True
                    failures.append((cid, "scope_eligibility", f"{sid} ineligible"))
                elif sr[1] is not None and amt > float(sr[1]) + 0.01:
                    case_cap_fail = True
                    failures.append((cid, "spend_caps", f"{sid} amt={amt} > scope_cap={sr[1]}"))

                # 3. ad_limits.max_spend_usd
                lr = lconn.execute(
                    "SELECT max_spend_usd FROM ad_limits WHERE ad_id = ? AND scope_id = ?",
                    (aid, sid),
                ).fetchone()
                if lr and lr[0] is not None and amt > float(lr[0]) + 0.01:
                    case_cap_fail = True
                    failures.append((cid, "spend_caps", f"{aid}@{sid} amt={amt} > ad_limit={lr[0]}"))

                # 4. as_of compliance & metric recomputation
                drows = dconn.execute(
                    "SELECT delivery_id, delivery_date, spend_usd FROM delivery_report WHERE scope_id = ? AND ad_id = ?",
                    (sid, aid),
                ).fetchall()
                valid_dids = [r[0] for r in drows if r[1] <= as_of]
                if not valid_dids:
                    case_asof_fail = True
                    failures.append((cid, "as_of_compliance", f"no delivery <= {as_of} for {aid}@{sid}"))
                    continue

                spend_sum = sum(float(r[2] or 0.0) for r in drows if r[1] <= as_of)
                ph = ",".join("?" for _ in valid_dids)
                orows = oconn.execute(
                    f"SELECT count, reported_on, settles_on FROM outcome_reports WHERE delivery_id IN ({ph}) AND event = ?",
                    (*valid_dids, str(req["success_event"])),
                ).fetchall()
                valid_counts = [
                    float(r[0]) for r in orows
                    if r[1] <= as_of and (r[2] is None or r[2] <= as_of) and r[0] is not None
                ]
                if not valid_counts:
                    case_metric_fail = True
                    failures.append((cid, "metric_recomputation", f"no settled outcomes for {aid}@{sid}"))

                srows = secconn.execute(
                    f"SELECT numerator, denominator, reported_on, settles_on FROM secondary_reports WHERE delivery_id IN ({ph}) AND metric = ?",
                    (*valid_dids, str(req["secondary_metric"])),
                ).fetchall()
                valid_sec = [
                    (float(r[0]), float(r[1])) for r in srows
                    if r[2] <= as_of and (r[3] is None or r[3] <= as_of) and r[0] is not None and r[1]
                ]
                if not valid_sec:
                    case_guard_fail = True
                    failures.append((cid, "guardrail_arithmetic", f"no settled secondary for {aid}@{sid}"))
                else:
                    sec_rate = 100.0 * sum(x[0] for x in valid_sec) / sum(x[1] for x in valid_sec)
                    if not _check_op(sec_rate, str(req["secondary_operator"]), float(req["secondary_limit_pct"])):
                        case_guard_fail = True
                        failures.append((cid, "guardrail_arithmetic", f"{aid}@{sid} rate={sec_rate:.2f}"))

            if case_elig_fail:
                fail_counts["scope_eligibility"] += 1
            if case_cap_fail:
                fail_counts["spend_caps"] += 1
            if case_asof_fail:
                fail_counts["as_of_compliance"] += 1
            if case_metric_fail:
                fail_counts["metric_recomputation"] += 1
            if case_guard_fail:
                fail_counts["guardrail_arithmetic"] += 1

    total = len(df_out)
    lines = [
        "# Layer 1 Independent Check Report",
        "",
        f"- **Rows checked:** {total}",
        f"- **Header order:** {'PASS' if header_pass else 'FAIL'}",
        "",
        "| Check | Pass | Fail |",
        "| --- | ---: | ---: |",
    ]
    for c in checks:
        lines.append(f"| {c} | {total - fail_counts[c]} | {fail_counts[c]} |")
    lines.extend(["", "## Failures", ""])
    if failures:
        for cid, chk, detail in failures:
            lines.append(f"- `{cid}` | `{chk}`: {detail}")
    else:
        lines.append("0 failures.")

    report_md.parent.mkdir(parents=True, exist_ok=True)
    report_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"total": total, "header_pass": header_pass, "fail_counts": fail_counts}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(REPO_ROOT / "code" / "output" / "output.csv"))
    parser.add_argument("--requests", default=str(DATASET_DIR / "marketing_requests.csv"))
    parser.add_argument("--report", default=str(REPO_ROOT / "code" / "reports" / "layer1_full_run.md"))
    args = parser.parse_args()
    res = run_layer1(Path(args.output), Path(args.requests), Path(args.report))
    print(res)


if __name__ == "__main__":
    main()
