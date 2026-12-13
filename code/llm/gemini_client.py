"""Google AI Studio (Gemini) client with RPM rate limiter, 429 retryDelay, SQLite cache, and JSONL logging."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import threading
import time
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

REPO_ROOT = Path(__file__).resolve().parents[2]
CALL_LOG_PATH = REPO_ROOT / "code" / "reports" / "model_call_log.jsonl"
CACHE_DB_PATH = REPO_ROOT / "code" / "data" / "llm_cache.sqlite"

DEFAULT_TEXT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"
DEFAULT_VISION_MODEL = DEFAULT_TEXT_MODEL

_RATE_LOCK = threading.Lock()
_REQUEST_TIMESTAMPS: deque[float] = deque()


class ModelQuotaError(RuntimeError):
    """Raised when all retry attempts fail for a case."""

    def __init__(self, case_id: str, message: str) -> None:
        self.case_id = case_id
        super().__init__(f"[{case_id}] {message}")


def get_default_model() -> str:
    return os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip() or "gemini-3.5-flash-lite"


def get_rpm_limit() -> int:
    try:
        return max(1, int(os.environ.get("GEMINI_RPM", "12")))
    except ValueError:
        return 12


def _acquire_rate_slot() -> None:
    """Thread-safe rolling 60s window rate limiter."""
    rpm = get_rpm_limit()
    while True:
        with _RATE_LOCK:
            now = time.monotonic()
            while _REQUEST_TIMESTAMPS and (now - _REQUEST_TIMESTAMPS[0]) >= 60.0:
                _REQUEST_TIMESTAMPS.popleft()
            if len(_REQUEST_TIMESTAMPS) < rpm:
                _REQUEST_TIMESTAMPS.append(now)
                return
            sleep_for = 60.0 - (now - _REQUEST_TIMESTAMPS[0]) + 0.05
        time.sleep(max(0.05, sleep_for))


def _init_cache_db() -> sqlite3.Connection:
    CACHE_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(CACHE_DB_PATH)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS llm_cache ("
        "cache_key TEXT PRIMARY KEY, "
        "model TEXT, "
        "prompt_version TEXT, "
        "response_text TEXT, "
        "input_tokens INTEGER, "
        "output_tokens INTEGER, "
        "created_at TEXT)"
    )
    return conn


def compute_cache_key(
    *,
    model: str,
    prompt_version: str,
    response_schema: Any,
    prompt: str,
    parts: list[Path | dict[str, Any]] | None = None,
) -> str:
    h = hashlib.sha256()
    schema_name = getattr(response_schema, "__name__", str(response_schema)) if response_schema is not None else "None"
    h.update(f"{model}|{prompt_version}|{schema_name}|".encode("utf-8"))
    h.update(prompt.encode("utf-8"))
    for p in (parts or []):
        if isinstance(p, Path) and p.exists():
            h.update(hashlib.sha256(p.read_bytes()).digest())
        elif isinstance(p, dict) and "bytes" in p:
            h.update(hashlib.sha256(p["bytes"]).digest())
    return h.hexdigest()


def check_cache(cache_key: str) -> dict[str, Any] | None:
    with _init_cache_db() as conn:
        row = conn.execute(
            "SELECT response_text, input_tokens, output_tokens FROM llm_cache WHERE cache_key = ?",
            (cache_key,),
        ).fetchone()
    if not row:
        return None
    return {"response_text": row[0], "input_tokens": int(row[1]), "output_tokens": int(row[2])}


def _save_cache(cache_key: str, model: str, prompt_version: str, text: str, in_tok: int, out_tok: int) -> None:
    with _init_cache_db() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO llm_cache VALUES (?, ?, ?, ?, ?, ?, ?)",
            (cache_key, model, prompt_version, text, in_tok, out_tok, datetime.now(timezone.utc).isoformat()),
        )
        conn.commit()


def _append_log(entry: dict[str, Any]) -> None:
    CALL_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CALL_LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _is_non_retryable(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(tok in msg for tok in ("404", "not_found", "400", "invalid_argument", "401", "403", "api_key_invalid"))


def _is_rate_limit(exc: Exception) -> bool:
    msg = str(exc).lower()
    return "429" in msg or "resource_exhausted" in msg


def _is_5xx(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(tok in msg for tok in ("500", "502", "503", "504", "unavailable", "internal"))


def _extract_retry_delay_seconds(exc: Exception) -> float | None:
    msg = str(exc)
    m = re.search(r"retryDelay[\"'\s:=]+(\d+(?:\.\d+)?)s", msg, flags=re.IGNORECASE)
    if m:
        return float(m.group(1))
    return None


def generate(
    prompt: str,
    *,
    parts: list[Path | dict[str, Any]] | None = None,
    model: str | None = None,
    prompt_version: str = "v1",
    response_schema: Any = None,
    case_id: str = "",
    agent_name: str = "",
) -> tuple[str, int, int]:
    """Call Gemini with cache, RPM rate limiter, and 429/5xx retries."""
    chosen_model = (model or get_default_model()).strip()
    cache_key = compute_cache_key(
        model=chosen_model,
        prompt_version=prompt_version,
        response_schema=response_schema,
        prompt=prompt,
        parts=parts,
    )

    cached = check_cache(cache_key)
    if cached is not None:
        _append_log(
            {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "provider": "google-ai-studio",
                "model_name": chosen_model,
                "prompt_version": prompt_version,
                "case_id": case_id,
                "agent_name": agent_name,
                "input_tokens": 0,
                "output_tokens": 0,
                "latency": 0.0,
                "status": "cache_hit",
            }
        )
        return cached["response_text"], cached["input_tokens"], cached["output_tokens"]

    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not set. Export it in your shell and re-run.")

    client = genai.Client(api_key=api_key)
    contents: list[Any] = []
    for p in (parts or []):
        if isinstance(p, Path) and p.exists():
            ext = p.suffix.lower()
            mime = "image/png" if ext == ".png" else "image/jpeg"
            contents.append(types.Part.from_bytes(data=p.read_bytes(), mime_type=mime))
        elif isinstance(p, dict) and "bytes" in p and "mime_type" in p:
            contents.append(types.Part.from_bytes(data=p["bytes"], mime_type=p["mime_type"]))
    contents.append(prompt)

    config_kwargs: dict[str, Any] = {"temperature": 0.0}
    if response_schema is not None:
        config_kwargs["response_mime_type"] = "application/json"
        config_kwargs["response_schema"] = response_schema
    config = types.GenerateContentConfig(**config_kwargs)

    max_attempts = 5
    for attempt in range(1, max_attempts + 1):
        _acquire_rate_slot()
        t0 = time.monotonic()
        try:
            resp = client.models.generate_content(
                model=chosen_model,
                contents=contents,
                config=config,
            )
            latency = round(time.monotonic() - t0, 4)
            um = getattr(resp, "usage_metadata", None)
            in_tok = int(getattr(um, "prompt_token_count", 0) or 0)
            out_tok = int(getattr(um, "candidates_token_count", 0) or 0)
            text = (resp.text or "").strip()
            _save_cache(cache_key, chosen_model, prompt_version, text, in_tok, out_tok)
            _append_log(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "provider": "google-ai-studio",
                    "model_name": chosen_model,
                    "prompt_version": prompt_version,
                    "case_id": case_id,
                    "agent_name": agent_name,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "latency": latency,
                    "status": "ok",
                }
            )
            return text, in_tok, out_tok
        except Exception as exc:
            latency = round(time.monotonic() - t0, 4)
            if _is_non_retryable(exc):
                _append_log(
                    {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "provider": "google-ai-studio",
                        "model_name": chosen_model,
                        "prompt_version": prompt_version,
                        "case_id": case_id,
                        "agent_name": agent_name,
                        "input_tokens": 0,
                        "output_tokens": 0,
                        "latency": latency,
                        "status": "error",
                    }
                )
                if "404" in str(exc).lower() or "not_found" in str(exc).lower():
                    raise RuntimeError(
                        f"Model {chosen_model!r} unavailable to this API key. Set GEMINI_MODEL to another model. "
                        "Run python code/llm/list_models.py to see available models."
                    ) from exc
                raise

            retryable = (_is_rate_limit(exc) or _is_5xx(exc)) and attempt < max_attempts
            _append_log(
                {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "provider": "google-ai-studio",
                    "model_name": chosen_model,
                    "prompt_version": prompt_version,
                    "case_id": case_id,
                    "agent_name": agent_name,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "latency": latency,
                    "status": "retry" if retryable else "error",
                }
            )
            if not retryable:
                raise ModelQuotaError(case_id, f"All {attempt} attempts failed: {exc}") from exc

            if _is_rate_limit(exc):
                delay = _extract_retry_delay_seconds(exc)
                time.sleep((delay + 1.0) if delay is not None else 60.0)
            else:
                time.sleep(min(2 ** (attempt - 1), 16))

    raise ModelQuotaError(case_id, "All retry attempts exhausted")
