"""Typed SQLite query helpers for candidate ads, live/new status, and ad copy."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = REPO_ROOT / "dataset"


def get_candidate_ads(case_id: str) -> dict[str, list[str]]:
    """Return {scope_id: [ad_id, ...]} for all eligible scopes of case_id."""
    with sqlite3.connect(DATASET_DIR / "case_scopes.sqlite") as sconn:
        scopes = [
            r[0]
            for r in sconn.execute(
                "SELECT scope_id FROM case_scopes WHERE case_id = ? AND eligible = 1",
                (case_id,),
            ).fetchall()
        ]
    if not scopes:
        return {}
    ph = ",".join("?" for _ in scopes)
    with sqlite3.connect(DATASET_DIR / "delivery_report.sqlite") as dconn:
        rows = dconn.execute(
            f"SELECT DISTINCT scope_id, ad_id FROM delivery_report WHERE scope_id IN ({ph})",
            scopes,
        ).fetchall()
    out: dict[str, list[str]] = {sid: [] for sid in scopes}
    for sid, aid in rows:
        out.setdefault(sid, []).append(aid)
    return out


def is_ad_live(ad_id: str, scope_id: str, as_of: str) -> bool:
    """Architecture §1: live if delivery_report has spend_usd > 0 with delivery_date <= as_of."""
    with sqlite3.connect(DATASET_DIR / "delivery_report.sqlite") as dconn:
        row = dconn.execute(
            "SELECT 1 FROM delivery_report "
            "WHERE ad_id = ? AND scope_id = ? AND delivery_date <= ? AND spend_usd > 0 LIMIT 1",
            (ad_id, scope_id, as_of),
        ).fetchone()
    return row is not None


def get_deliveries_and_comparisons(ad_id: str, scope_id: str, as_of: str) -> dict[str, list[str]]:
    """Return delivery_ids (delivery_date <= as_of) and matching ab_tests comparison_ids."""
    with sqlite3.connect(DATASET_DIR / "delivery_report.sqlite") as dconn:
        dids = [
            r[0]
            for r in dconn.execute(
                "SELECT delivery_id FROM delivery_report "
                "WHERE ad_id = ? AND scope_id = ? AND delivery_date <= ?",
                (ad_id, scope_id, as_of),
            ).fetchall()
        ]
    if not dids:
        return {"delivery_ids": [], "comparison_ids": []}
    ph = ",".join("?" for _ in dids)
    with sqlite3.connect(DATASET_DIR / "ab_tests.sqlite") as aconn:
        cids = [
            r[0]
            for r in aconn.execute(
                f"SELECT DISTINCT comparison_id FROM ab_tests WHERE delivery_id IN ({ph}) AND reported_on <= ?",
                (*dids, as_of),
            ).fetchall()
        ]
    return {"delivery_ids": dids, "comparison_ids": cids}


def get_ad_copy_and_cta(ad_id: str) -> dict[str, Any]:
    """Return ad_copy, cta, and brand from ads.sqlite."""
    with sqlite3.connect(DATASET_DIR / "ads.sqlite") as conn:
        row = conn.execute(
            "SELECT ad_copy, cta, brand FROM ads WHERE ad_id = ?",
            (ad_id,),
        ).fetchone()
    if not row:
        return {"ad_copy": None, "cta": None, "brand": None}
    return {"ad_copy": row[0], "cta": row[1], "brand": row[2]}
