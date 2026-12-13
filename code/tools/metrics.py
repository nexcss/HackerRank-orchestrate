"""Deterministic metric, scope, limit, and A/B test tools."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = REPO_ROOT / "dataset"


def _connect(db_name: str) -> sqlite3.Connection:
    return sqlite3.connect(DATASET_DIR / db_name)


def _parse_number(val: Any) -> float | None:
    """Parse numeric values; raise ValueError on unexpected string formats."""
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        s = val.strip()
        if not s or s.lower() in {"none", "null", "nan"}:
            return None
        try:
            return float(s)
        except ValueError as exc:
            raise ValueError(f"Unexpected numeric format: {val!r}") from exc
    raise ValueError(f"Unexpected value type {type(val).__name__}: {val!r}")


def get_case_scopes(case_id: str) -> pd.DataFrame:
    """Return all scopes for case_id, treating NULL eligible as 0 (ineligible)."""
    with _connect("case_scopes.sqlite") as conn:
        df = pd.read_sql_query(
            "SELECT * FROM case_scopes WHERE case_id = ?",
            conn,
            params=(case_id,),
        )
    if not df.empty:
        df["eligible"] = df["eligible"].fillna(0).astype(int)
    return df


def get_ad_limits(ad_id: str, scope_id: str | None = None) -> pd.DataFrame:
    """Return ad_limits rows for ad_id (and optional scope_id), ignoring remaining_capacity."""
    with _connect("ad_limits.sqlite") as conn:
        if scope_id is not None:
            df = pd.read_sql_query(
                "SELECT * FROM ad_limits WHERE ad_id = ? AND scope_id = ?",
                conn,
                params=(ad_id, scope_id),
            )
        else:
            df = pd.read_sql_query(
                "SELECT * FROM ad_limits WHERE ad_id = ?",
                conn,
                params=(ad_id,),
            )
    return df


def get_primary_metric(
    case_id: str,
    scope_id: str,
    ad_id: str,
    as_of: str,
    success_event: str,
    objective: str = "cost_per_outcome",
) -> dict[str, Any]:
    """Compute primary metric for (case_id, scope_id, ad_id) up to as_of."""
    with _connect("delivery_report.sqlite") as dconn:
        deliveries = pd.read_sql_query(
            "SELECT delivery_id, delivery_date, impressions, clicks, spend_usd "
            "FROM delivery_report WHERE scope_id = ? AND ad_id = ?",
            dconn,
            params=(scope_id, ad_id),
        )

    if deliveries.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": None,
            "status": "unavailable",
            "excluded_after_as_of": 0,
        }

    valid_deliv = deliveries[deliveries["delivery_date"] <= as_of]
    excluded_deliv = int((deliveries["delivery_date"] > as_of).sum())

    if valid_deliv.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": None,
            "status": "excluded_by_cutoff" if excluded_deliv > 0 else "unavailable",
            "excluded_after_as_of": excluded_deliv,
        }

    delivery_ids = tuple(valid_deliv["delivery_id"].tolist())
    placeholders = ",".join("?" for _ in delivery_ids)
    with _connect("outcome_reports.sqlite") as oconn:
        outcomes = pd.read_sql_query(
            f"SELECT delivery_id, event, count, reported_on, settles_on "
            f"FROM outcome_reports WHERE delivery_id IN ({placeholders}) AND event = ?",
            oconn,
            params=(*delivery_ids, success_event),
        )

    excluded_out = int((outcomes["reported_on"] > as_of).sum()) if not outcomes.empty else 0
    valid_out = outcomes[outcomes["reported_on"] <= as_of] if not outcomes.empty else outcomes

    total_excluded = excluded_deliv + excluded_out
    total_spend = float(valid_deliv["spend_usd"].fillna(0.0).sum())

    if valid_out.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": total_spend if objective == "cost_per_outcome" else None,
            "denominator": None,
            "as_of": as_of,
            "review_window": f"{valid_deliv['delivery_date'].min()}..{as_of}",
            "status": "pending",
            "excluded_after_as_of": total_excluded,
        }

    non_null_counts = valid_out["count"].dropna()
    if non_null_counts.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": total_spend if objective == "cost_per_outcome" else None,
            "denominator": None,
            "as_of": as_of,
            "review_window": f"{valid_deliv['delivery_date'].min()}..{as_of}",
            "status": "pending",
            "excluded_after_as_of": total_excluded,
        }

    total_outcomes = float(sum(_parse_number(c) or 0.0 for c in non_null_counts))
    has_pending_rows = bool(valid_out["count"].isna().any())
    status = "partial_window" if has_pending_rows else "final"

    if objective == "cost_per_outcome":
        value = (total_spend / total_outcomes) if total_outcomes > 0 else None
        num, den = total_spend, total_outcomes
    else:
        value = total_outcomes
        num, den = total_outcomes, total_spend

    return {
        "case_id": case_id,
        "scope_id": scope_id,
        "ad_id": ad_id,
        "value": round(value, 4) if value is not None else None,
        "numerator": num,
        "denominator": den,
        "as_of": as_of,
        "review_window": f"{valid_deliv['delivery_date'].min()}..{as_of}",
        "status": status,
        "excluded_after_as_of": total_excluded,
    }


def get_secondary_metric(
    case_id: str,
    scope_id: str,
    ad_id: str,
    as_of: str,
    secondary_metric: str,
) -> dict[str, Any]:
    """Compute secondary guardrail metric for (case_id, scope_id, ad_id) up to as_of."""
    with _connect("delivery_report.sqlite") as dconn:
        deliveries = pd.read_sql_query(
            "SELECT delivery_id, delivery_date FROM delivery_report WHERE scope_id = ? AND ad_id = ?",
            dconn,
            params=(scope_id, ad_id),
        )

    if deliveries.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": None,
            "status": "unavailable",
            "excluded_after_as_of": 0,
        }

    valid_deliv = deliveries[deliveries["delivery_date"] <= as_of]
    excluded_deliv = int((deliveries["delivery_date"] > as_of).sum())
    if valid_deliv.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": None,
            "status": "excluded_by_cutoff" if excluded_deliv > 0 else "unavailable",
            "excluded_after_as_of": excluded_deliv,
        }

    delivery_ids = tuple(valid_deliv["delivery_id"].tolist())
    placeholders = ",".join("?" for _ in delivery_ids)
    with _connect("secondary_reports.sqlite") as sconn:
        sec = pd.read_sql_query(
            f"SELECT delivery_id, metric, numerator, denominator, window_days, reported_on, settles_on "
            f"FROM secondary_reports WHERE delivery_id IN ({placeholders}) AND metric = ?",
            sconn,
            params=(*delivery_ids, secondary_metric),
        )

    excluded_sec = int((sec["reported_on"] > as_of).sum()) if not sec.empty else 0
    valid_sec = sec[sec["reported_on"] <= as_of] if not sec.empty else sec
    total_excluded = excluded_deliv + excluded_sec

    if valid_sec.empty:
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": None,
            "status": "pending",
            "excluded_after_as_of": total_excluded,
        }

    non_null = valid_sec.dropna(subset=["numerator"])
    if non_null.empty:
        win = valid_sec["window_days"].dropna()
        win_str = f"{int(win.iloc[0])}d" if not win.empty else None
        return {
            "case_id": case_id,
            "scope_id": scope_id,
            "ad_id": ad_id,
            "value": None,
            "numerator": None,
            "denominator": None,
            "as_of": as_of,
            "review_window": win_str,
            "status": "pending",
            "excluded_after_as_of": total_excluded,
        }

    num_sum = float(sum(_parse_number(x) or 0.0 for x in non_null["numerator"]))
    den_sum = float(sum(_parse_number(x) or 0.0 for x in non_null["denominator"]))
    rate_pct = (100.0 * num_sum / den_sum) if den_sum > 0 else None
    has_pending = bool(valid_sec["numerator"].isna().any())
    win = non_null["window_days"].dropna()
    win_str = f"{int(win.iloc[0])}d" if not win.empty else None

    return {
        "case_id": case_id,
        "scope_id": scope_id,
        "ad_id": ad_id,
        "value": round(rate_pct, 4) if rate_pct is not None else None,
        "numerator": num_sum,
        "denominator": den_sum,
        "as_of": as_of,
        "review_window": win_str,
        "status": "partial_window" if has_pending else "final",
        "excluded_after_as_of": total_excluded,
    }


def get_ab_test_arms(
    test_id: str,
    as_of: str,
    success_event: str,
    secondary_metric: str | None = None,
) -> list[dict[str, Any]]:
    """Compute arm-level results for ab_tests by joining delivery_report and outcome_reports."""
    with _connect("ab_tests.sqlite") as aconn:
        arms = pd.read_sql_query(
            "SELECT * FROM ab_tests WHERE comparison_id = ?",
            aconn,
            params=(test_id,),
        )
    if arms.empty:
        return []

    results: list[dict[str, Any]] = []
    for arm_name, grp in arms.groupby("arm_id", sort=False):
        dids = tuple(grp["delivery_id"].tolist())
        placeholders = ",".join("?" for _ in dids)
        with _connect("delivery_report.sqlite") as dconn:
            deliv = pd.read_sql_query(
                f"SELECT delivery_id, scope_id, ad_id, delivery_date, impressions, clicks, spend_usd "
                f"FROM delivery_report WHERE delivery_id IN ({placeholders})",
                dconn,
                params=dids,
            )
        valid_deliv = deliv[deliv["delivery_date"] <= as_of]
        excluded_deliv = int((deliv["delivery_date"] > as_of).sum())
        if valid_deliv.empty:
            results.append(
                {
                    "test_id": test_id,
                    "arm": arm_name,
                    "value": None,
                    "numerator": None,
                    "denominator": None,
                    "as_of": as_of,
                    "review_window": None,
                    "status": "unavailable",
                    "excluded_after_as_of": excluded_deliv,
                }
            )
            continue

        vdids = tuple(valid_deliv["delivery_id"].tolist())
        vph = ",".join("?" for _ in vdids)
        with _connect("outcome_reports.sqlite") as oconn:
            out = pd.read_sql_query(
                f"SELECT delivery_id, count, reported_on FROM outcome_reports "
                f"WHERE delivery_id IN ({vph}) AND event = ?",
                oconn,
                params=(*vdids, success_event),
            )
        excluded_out = int((out["reported_on"] > as_of).sum()) if not out.empty else 0
        valid_out = out[out["reported_on"] <= as_of] if not out.empty else out
        spend = float(valid_deliv["spend_usd"].fillna(0.0).sum())
        non_null = valid_out["count"].dropna() if not valid_out.empty else pd.Series(dtype=float)
        outcomes_sum = float(sum(_parse_number(c) or 0.0 for c in non_null))
        cpo = (spend / outcomes_sum) if outcomes_sum > 0 else None
        results.append(
            {
                "test_id": test_id,
                "arm": arm_name,
                "value": round(cpo, 4) if cpo is not None else None,
                "numerator": spend,
                "denominator": outcomes_sum,
                "as_of": as_of,
                "review_window": f"{valid_deliv['delivery_date'].min()}..{as_of}",
                "status": "pending" if non_null.empty else "final",
                "excluded_after_as_of": excluded_deliv + excluded_out,
            }
        )
    return results


def get_video_segments(delivery_id: str, as_of: str) -> dict[str, Any]:
    """Return video segment metrics for delivery_id up to as_of."""
    with _connect("video_segment_metrics.sqlite") as vconn:
        df = pd.read_sql_query(
            "SELECT * FROM video_segment_metrics WHERE delivery_id = ?",
            vconn,
            params=(delivery_id,),
        )
    if df.empty:
        return {"delivery_id": delivery_id, "segments": [], "as_of": as_of, "status": "unavailable", "excluded_after_as_of": 0}
    excluded = int((df["reported_on"] > as_of).sum())
    valid = df[df["reported_on"] <= as_of].copy()
    for col in ("playbacks_at_start", "playbacks_at_end", "cta_clicks"):
        if col in valid.columns:
            valid[col] = valid[col].apply(_parse_number)
    return {
        "delivery_id": delivery_id,
        "segments": valid.to_dict(orient="records"),
        "as_of": as_of,
        "status": "final" if not valid.empty else "unavailable",
        "excluded_after_as_of": excluded,
    }
