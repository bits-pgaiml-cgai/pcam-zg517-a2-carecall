"""PII-redacted JSONL turn traces (D4)."""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import LOG_DIR
from src.guardrails import redact_pii


def _scrub(obj: Any) -> Any:
    if isinstance(obj, str):
        return redact_pii(obj)
    if isinstance(obj, dict):
        return {k: _scrub(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_scrub(v) for v in obj]
    if is_dataclass(obj):
        return _scrub(asdict(obj))
    return obj


def append_turn_trace(turn: dict | Any, *, path: Path | None = None) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    out = path or (LOG_DIR / "turns.jsonl")
    row = _scrub(turn if isinstance(turn, dict) else asdict(turn))
    row["logged_at"] = datetime.now(timezone.utc).isoformat()
    with out.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return out


def write_json(name: str, payload: Any, *, folder: Path | None = None) -> Path:
    from src.config import RESULTS_DIR

    root = folder or RESULTS_DIR
    root.mkdir(parents=True, exist_ok=True)
    path = root / name
    path.write_text(
        json.dumps(_scrub(payload), ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return path
