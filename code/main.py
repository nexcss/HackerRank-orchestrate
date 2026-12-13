"""CLI entry point for HackerRank Orchestrate December 2026."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path

import pandas as pd

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parent
sys.path.insert(0, str(CODE_DIR))

from agents.overseer import OUTPUT_COLUMNS, Overseer
from llm import DEFAULT_TEXT_MODEL, DEFAULT_VISION_MODEL, ModelQuotaError, check_cache, compute_cache_key
from llm.gemini_client import CALL_LOG_PATH, get_default_model
from tools import get_candidate_ads, is_ad_live

# Gemini 2.5 / 3.5 Flash-Lite list pricing estimate (verified 2026-12-13):
GEMINI_INPUT_PER_M = 0.15
GEMINI_OUTPUT_PER_M = 0.60


def write_usage_draft(out_path: Path, total_requests: int) -> None:
    by_agent: dict[str, int] = {}
    by_model: dict[str, dict[str, int]] = {}
    total_calls = total_in = total_out = cache_hits = 0

    if CALL_LOG_PATH.exists():
        for line in CALL_LOG_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            total_calls += 1
            if rec.get("status") == "cache_hit":
                cache_hits += 1
            ag = rec.get("agent_name", "unknown")
            by_agent[ag] = by_agent.get(ag, 0) + 1
            m = rec.get("model_name", "unknown")
            me = by_model.setdefault(m, {"calls": 0, "input_tokens": 0, "output_tokens": 0, "cache_hits": 0})
            me["calls"] += 1
            if rec.get("status") == "cache_hit":
                me["cache_hits"] += 1
            me["input_tokens"] += int(rec.get("input_tokens", 0))
            me["output_tokens"] += int(rec.get("output_tokens", 0))
            total_in += int(rec.get("input_tokens", 0))
            total_out += int(rec.get("output_tokens", 0))

    total_tok = total_in + total_out
    avg_tok = round(total_tok / total_requests, 2) if total_requests else 0.0
    est_cost = (
        (total_in / 1_000_000.0) * GEMINI_INPUT_PER_M
        + (total_out / 1_000_000.0) * GEMINI_OUTPUT_PER_M
    )

    lines = [
        "# Token Usage Draft (from model_call_log.jsonl)",
        "",
        f"- **Requests processed:** {total_requests}",
        f"- **Total logged events:** {total_calls} (cache hits: {cache_hits}, API attempts: {total_calls - cache_hits})",
        f"- **Total new tokens:** {total_tok} ({total_in} input / {total_out} output)",
        f"- **Average tokens per request:** {avg_tok}",
        f"- **Estimated cost (estimate, list price \\$0.15/1M input, \\$0.60/1M output as of 2026-12-13):** \\${est_cost:.6f}",
        "",
        "## Calls per Agent",
        "",
        "| Agent | Logged Events |",
        "| --- | ---: |",
    ]
    for ag, cnt in sorted(by_agent.items()):
        lines.append(f"| {ag} | {cnt} |")

    lines.extend([
        "",
        "## Tokens per Model",
        "",
        "| Model | Logged Events | Cache Hits | Input Tokens | Output Tokens |",
        "| --- | ---: | ---: | ---: | ---: |",
    ])
    for m, stats in sorted(by_model.items()):
        lines.append(
            f"| {m} | {stats['calls']} | {stats['cache_hits']} | {stats['input_tokens']} | {stats['output_tokens']} |"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def count_calls_dry_run(df: pd.DataFrame, text_model: str) -> tuple[int, int]:
    """Count cache hits vs misses for threshold extraction without calling the API."""
    hits = misses = 0
    for _, req in df.iterrows():
        prompt = (
            "Read this marketing request question and extract any explicit minimum evidence threshold "
            "(for example, 'Require at least 9 confirmed outcomes before funding an unproven option').\n"
            "Return ONLY valid JSON. If there is a threshold, return:\n"
            '{"threshold_type": "min_outcomes", "value": <number>, "source_span": "<exact substring from question>"}\n'
            "If there is NO explicit evidence threshold, return: null\n\n"
            f"Question:\n{req['question']}"
        )
        ck = compute_cache_key(model=text_model, prompt_version="v1", response_schema=None, prompt=prompt)
        if check_cache(ck) is not None:
            hits += 1
        else:
            misses += 1
        cid = str(req["case_id"])
        as_of = str(req["as_of"])
        for sid, ads in get_candidate_ads(cid).items():
            for aid in ads:
                if is_ad_live(aid, sid, as_of):
                    # Creative call check
                    misses += 1
    return hits, misses


def _load_existing_rows(out_csv: Path, status_path: Path) -> tuple[dict[str, dict], dict[str, str]]:
    existing: dict[str, dict] = {}
    statuses: dict[str, str] = {}
    if status_path.exists():
        statuses = json.loads(status_path.read_text(encoding="utf-8"))
    if out_csv.exists():
        with out_csv.open("r", newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                existing[r["case_id"]] = r
    return existing, statuses


def _save_rows_atomic(out_csv: Path, rows_by_id: dict[str, dict], ordered_ids: list[str]) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for cid in ordered_ids:
            if cid in rows_by_id:
                writer.writerow(rows_by_id[cid])


def main() -> None:
    parser = argparse.ArgumentParser(description="Run HackerRank Orchestrate pipeline.")
    parser.add_argument("--sample", action="store_true", help="Run on the 37 sample requests.")
    parser.add_argument("--count-calls", action="store_true", help="Dry-run cache hit/miss count without API calls.")
    parser.add_argument("--text-model", default=get_default_model())
    parser.add_argument("--vision-model", default=get_default_model())
    args = parser.parse_args()

    if args.sample:
        in_csv = REPO_ROOT / "dataset" / "sample_marketing_requests.csv"
        out_csv = CODE_DIR / "output" / "sample_output_run.csv"
        status_path = CODE_DIR / "output" / "sample_run_status.json"
    else:
        in_csv = REPO_ROOT / "dataset" / "marketing_requests.csv"
        out_csv = CODE_DIR / "output" / "output.csv"
        status_path = CODE_DIR / "output" / "run_status.json"

    df = pd.read_csv(in_csv)

    if args.count_calls:
        hits, misses = count_calls_dry_run(df, args.text_model)
        print(f"Dry-run (--count-calls) for {len(df)} requests: cache_hits={hits}, cache_misses={misses}")
        return

    if not os.environ.get("GOOGLE_API_KEY", "").strip():
        print("GOOGLE_API_KEY is not set. Export it in your shell and re-run.", file=sys.stderr)
        sys.exit(1)

    ov = Overseer(text_model=args.text_model, vision_model=args.vision_model)
    ordered_ids = [str(x) for x in df["case_id"].tolist()]
    rows_by_id, statuses = _load_existing_rows(out_csv, status_path)
    failed_cases: list[tuple[str, str]] = []

    for _, req in df.iterrows():
        rdict = req.to_dict()
        cid = str(rdict["case_id"])
        if cid in rows_by_id and statuses.get(cid) == "ok":
            continue

        try:
            row = ov.run_case(rdict)
            rows_by_id[cid] = row
            statuses[cid] = "ok"
        except (ModelQuotaError, Exception) as exc:
            err_msg = str(exc)
            rows_by_id[cid] = {
                "case_id": cid,
                "allocations_json": "[]",
                "unallocated_budget_usd": float(rdict["budget_usd"]),
                "decision_metrics_json": "[]",
                "creative_recommendations_json": "[]",
                "comparisons_json": "[]",
                "evidence_refs_json": "[]",
                "rationale": f"ERROR: {err_msg}",
            }
            statuses[cid] = "error"
            failed_cases.append((cid, err_msg))

        _save_rows_atomic(out_csv, rows_by_id, ordered_ids)
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status_path.write_text(json.dumps(statuses, indent=2), encoding="utf-8")

    failed_md = CODE_DIR / "reports" / "failed_cases.md"
    failed_md.parent.mkdir(parents=True, exist_ok=True)
    if failed_cases:
        flines = ["# Failed Cases", ""] + [f"- `{cid}`: {msg}" for cid, msg in failed_cases]
    else:
        flines = ["# Failed Cases", "", "0 failed cases."]
    failed_md.write_text("\n".join(flines) + "\n", encoding="utf-8")

    write_usage_draft(CODE_DIR / "reports" / "usage_draft.md", len(ordered_ids))
    print(f"Wrote {len(rows_by_id)} rows to {out_csv} (failed={len(failed_cases)})")


if __name__ == "__main__":
    main()
