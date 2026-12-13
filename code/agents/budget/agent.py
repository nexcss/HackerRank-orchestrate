"""Budget Agent: gate and ledger owner."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from tools import (
    get_ad_limits,
    get_case_scopes,
    get_primary_metric,
    get_secondary_metric,
)
from llm import DEFAULT_TEXT_MODEL, generate

REPO_ROOT = Path(__file__).resolve().parents[3]
THRESHOLD_CACHE_PATH = REPO_ROOT / "code" / "data" / "threshold_cache.json"


def _check_operator(val: float, op: str, limit: float) -> bool:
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
    raise ValueError(f"Unsupported secondary_operator: {op!r}")


def release_test_reservation(ledger: dict[str, Any], reason: str = "test_rejected") -> dict[str, Any]:
    """Release reserved_test_usd back to 0.0 and log the release."""
    released = float(ledger.get("reserved_test_usd", 0.0))
    updated = dict(ledger)
    updated["reserved_test_usd"] = 0.0
    updated["release_log"] = updated.get("release_log", []) + [
        {"released_usd": released, "reason": reason}
    ]
    return updated


class BudgetAgent:
    """Validates eligibility, spend caps, guardrails, thresholds, and ledger."""

    def __init__(self, use_model_threshold: bool = True, model: str = DEFAULT_TEXT_MODEL) -> None:
        self.use_model_threshold = use_model_threshold
        self.model = model
        self._threshold_cache: dict[str, Any] = {}
        if THRESHOLD_CACHE_PATH.exists():
            self._threshold_cache = json.loads(THRESHOLD_CACHE_PATH.read_text(encoding="utf-8"))

    def extract_threshold(self, question: str, *, case_id: str = "", prompt_version: str = "v1") -> dict[str, Any] | None:
        """Extract evidence threshold from question via a model call (no regex)."""
        key = hashlib.sha256(f"{self.model}:{prompt_version}:{question}".encode("utf-8")).hexdigest()
        if key in self._threshold_cache:
            return self._threshold_cache[key]

        prompt = (
            "Read this marketing request question and extract any explicit minimum evidence threshold "
            "(for example, 'Require at least 9 confirmed outcomes before funding an unproven option').\n"
            "Return ONLY valid JSON. If there is a threshold, return:\n"
            '{"threshold_type": "min_outcomes", "value": <number>, "source_span": "<exact substring from question>"}\n'
            "If there is NO explicit evidence threshold, return: null\n\n"
            f"Question:\n{question}"
        )
        raw, _, _ = generate(
            prompt,
            model=self.model,
            prompt_version=prompt_version,
            case_id=case_id,
            agent_name="budget",
        )
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.strip("`").removeprefix("json").strip()
        parsed = None if raw.lower() == "null" else json.loads(raw)
        self._threshold_cache[key] = parsed
        THRESHOLD_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        THRESHOLD_CACHE_PATH.write_text(json.dumps(self._threshold_cache, indent=2), encoding="utf-8")
        return parsed

    def evaluate(
        self,
        *,
        case_id: str,
        budget_usd: float,
        as_of: str,
        question: str,
        success_event: str,
        objective: str,
        secondary_metric: str,
        secondary_operator: str,
        secondary_limit_pct: float,
        candidate_allocations: list[dict[str, Any]],
        reserved_test_usd: float = 0.0,
        reserved_edit_usd: float = 0.0,
        extracted_threshold: dict[str, Any] | None = None,
        auto_extract_threshold: bool = False,
    ) -> dict[str, Any]:
        reasons: list[str] = []
        vetoed = False

        if extracted_threshold is None and auto_extract_threshold and self.use_model_threshold:
            extracted_threshold = self.extract_threshold(question, case_id=case_id)

        # 1. Threshold source_span substring check
        min_outcomes: float | None = None
        if extracted_threshold is not None:
            span = str(extracted_threshold.get("source_span", ""))
            if not span or span not in question:
                vetoed = True
                reasons.append("threshold_source_span_not_in_question")
            else:
                min_outcomes = float(extracted_threshold["value"])

        # 2. Scope eligibility & scope caps
        scopes_df = get_case_scopes(case_id)
        scope_map = {
            r["scope_id"]: r for r in scopes_df.to_dict(orient="records")
        } if not scopes_df.empty else {}

        rollout_allocated = sum(float(a["amount_usd"]) for a in candidate_allocations)
        metric_values: dict[str, Any] = {}
        scope_ids: list[str] = []
        ad_ids: list[str] = []

        for alloc in candidate_allocations:
            sid = str(alloc["scope_id"])
            aid = str(alloc["ad_id"])
            amt = float(alloc["amount_usd"])
            scope_ids.append(sid)
            ad_ids.append(aid)

            srow = scope_map.get(sid)
            if srow is None or int(srow.get("eligible", 0)) != 1:
                vetoed = True
                reasons.append(f"ineligible_scope:{sid}")
            elif srow.get("max_spend_usd") is not None and amt > float(srow["max_spend_usd"]) + 1e-9:
                vetoed = True
                reasons.append(f"scope_cap_exceeded:{sid}")

            # 3. ad_limits.max_spend_usd check (ignore remaining_capacity)
            lim_df = get_ad_limits(aid, sid)
            if not lim_df.empty:
                for _, lrow in lim_df.iterrows():
                    if lrow.get("max_spend_usd") is not None and amt > float(lrow["max_spend_usd"]) + 1e-9:
                        vetoed = True
                        reasons.append(f"ad_limit_exceeded:{aid}@{sid}")

            # 4. Primary & secondary metrics (settlement + guardrail + threshold)
            pm = get_primary_metric(case_id, sid, aid, as_of, success_event, objective)
            sm = get_secondary_metric(case_id, sid, aid, as_of, secondary_metric)
            metric_values[f"{aid}@{sid}"] = {"primary": pm, "secondary": sm}

            if pm["status"] != "final":
                vetoed = True
                reasons.append(f"primary_not_final:{aid}@{sid}:{pm['status']}")
            elif min_outcomes is not None:
                outcomes_cnt = pm["denominator"] if objective == "cost_per_outcome" else pm["numerator"]
                if outcomes_cnt is None or float(outcomes_cnt) < min_outcomes:
                    vetoed = True
                    reasons.append(f"below_evidence_threshold:{aid}@{sid}:{outcomes_cnt}<{min_outcomes}")

            if sm["status"] != "final" or sm["value"] is None:
                vetoed = True
                reasons.append(f"secondary_not_final:{aid}@{sid}:{sm['status']}")
            elif not _check_operator(float(sm["value"]), secondary_operator, float(secondary_limit_pct)):
                vetoed = True
                reasons.append(f"guardrail_breach:{aid}@{sid}:{sm['value']}{secondary_operator}{secondary_limit_pct}")

        # 5. Ledger arithmetic
        unallocated = round(float(budget_usd) - rollout_allocated, 4)
        if rollout_allocated + float(reserved_test_usd) + float(reserved_edit_usd) > float(budget_usd) + 1e-9:
            vetoed = True
            reasons.append("ledger_budget_exceeded")

        status = "vetoed" if vetoed else "approved"
        ledger = {
            "case_id": case_id,
            "budget_usd": float(budget_usd),
            "reserved_test_usd": float(reserved_test_usd),
            "reserved_edit_usd": float(reserved_edit_usd),
            "rollout_allocated_usd": round(rollout_allocated, 4),
            "unallocated_budget_usd": unallocated,
            "status": status,
        }

        return {
            "agent": "budget",
            "case_id": case_id,
            "as_of": as_of,
            "ids": {"scope_ids": scope_ids, "ad_ids": ad_ids},
            "metric_values": metric_values,
            "reserved_amounts": {
                "reserved_test_usd": float(reserved_test_usd),
                "reserved_edit_usd": float(reserved_edit_usd),
            },
            "ledger": ledger,
            "extracted_threshold": extracted_threshold,
            "status": status,
            "reasons": reasons,
        }
