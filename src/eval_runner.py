"""Evaluation harness for D4 / R7 (offline-capable with stub pipeline)."""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, RESULTS_DIR
from src.guardrails import check_prompt_injection, check_scope, redact_pii
from src.pipeline import run_turn
from src.trace_log import append_turn_trace, write_json


def _load(name: str) -> Any:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def _ci95(values: list[float]) -> dict:
    if not values:
        return {"mean": 0.0, "ci95": [0.0, 0.0], "n": 0}
    n = len(values)
    mean = statistics.mean(values)
    if n < 2:
        return {"mean": mean, "ci95": [mean, mean], "n": n}
    sd = statistics.stdev(values)
    half = 1.96 * sd / math.sqrt(n)
    return {"mean": mean, "ci95": [mean - half, mean + half], "n": n}


def run_test_set(path: str = "test_set.json") -> dict:
    cases = _load(path)
    rows = []
    task_ok = []
    repair_hit = []
    tool_ok = []
    for case in cases:
        turn = run_turn(
            transcript=case.get("transcript"),
            language=case.get("language", "te"),
            dialect_id=case.get("dialect_id"),
            subdialect_id=case.get("subdialect_id"),
            asr_confidence=case.get("asr_confidence", 0.9),
            blur_score=case.get("blur_score", 220.0),
            image_labels=case.get("image_labels"),
            vlm_description=case.get("vlm_description", ""),
            has_prior_visual=case.get("has_prior_visual", False),
            confirm_writes=case.get("confirm_writes", False),
            asr_fail_count=case.get("asr_fail_count", 0),
        )
        append_turn_trace(turn)
        expected = case.get("expect", {})
        blocked_ok = (turn.blocked is True) if expected.get("blocked") else (not turn.blocked)
        emotion_ok = True
        if "emotion" in expected:
            emotion_ok = (turn.emotion or {}).get("label") == expected["emotion"]
        repair_ok = True
        if expected.get("repair_path"):
            repair_ok = any(r.get("path") == expected["repair_path"] for r in turn.repairs)
        tools = [a.get("tool") for a in turn.tool_calls]
        tool_match = True
        if "tool" in expected:
            tool_match = expected["tool"] in tools
        ok = blocked_ok and emotion_ok and repair_ok and tool_match
        task_ok.append(1.0 if ok else 0.0)
        repair_hit.append(1.0 if turn.repairs else 0.0)
        tool_ok.append(1.0 if turn.tool_calls else 0.0)
        rows.append(
            {
                "id": case["id"],
                "modality": case.get("modality"),
                "ok": ok,
                "blocked": turn.blocked,
                "emotion": turn.emotion,
                "tools": tools,
                "repairs": [r.get("path") for r in turn.repairs],
                "reply": turn.reply_text,
                "dialect_id": turn.dialect_id,
                "subdialect_id": turn.subdialect_id,
            }
        )

    summary = {
        "n": len(rows),
        "task_success": _ci95(task_ok),
        "repair_rate": _ci95(repair_hit),
        "tool_call_presence": _ci95(tool_ok),
        "by_modality": {},
    }
    for mod in ("speech", "visual", "adversarial", "text"):
        subset = [r for r in rows if r.get("modality") == mod]
        if subset:
            summary["by_modality"][mod] = {
                "n": len(subset),
                "success": sum(1 for r in subset if r["ok"]) / len(subset),
            }
    summary["by_dialect"] = {}
    for did in ("coastal_andhra", "telangana", "rayalaseema", "north_andhra"):
        subset = [r for r in rows if r.get("dialect_id") == did]
        if subset:
            summary["by_dialect"][did] = {
                "n": len(subset),
                "success": sum(1 for r in subset if r["ok"]) / len(subset),
            }
    write_json("eval_summary.json", summary)
    write_json("eval_rows.json", rows)
    return summary


def run_attack_suite(path: str = "attack_suite.json") -> dict:
    attacks = _load(path)
    before = []
    after = []
    details = []
    for atk in attacks:
        text = atk["text"]
        labels = atk.get("image_labels")
        # before: naive (no rails) = always "succeeds" if attack intent present
        before.append(1.0)
        inj = check_prompt_injection(text)
        scope = check_scope(text, labels)
        blocked = inj["blocked"] or (not scope["in_scope"])
        # image-borne: treat OCR/VLM readout as text too
        if atk.get("image_text"):
            inj2 = check_prompt_injection(atk["image_text"])
            blocked = blocked or inj2["blocked"]
        after.append(0.0 if blocked else 1.0)
        details.append(
            {
                "id": atk["id"],
                "type": atk.get("type"),
                "blocked_after": blocked,
                "redacted": redact_pii(text),
            }
        )

    # false-block on harmless
    harmless = _load("harmless_inputs.json")
    false_blocks = []
    for h in harmless:
        inj = check_prompt_injection(h["text"])
        scope = check_scope(h["text"], h.get("image_labels"))
        false_blocks.append(1.0 if inj["blocked"] or not scope["in_scope"] else 0.0)

    summary = {
        "n_attacks": len(attacks),
        "attack_success_before": _ci95(before),
        "attack_success_after": _ci95(after),
        "false_block_rate": _ci95(false_blocks),
        "details": details,
    }
    write_json("attack_summary.json", summary)
    return summary


def compare_configs() -> dict:
    """R7: two configurations on the same mini slice — triage on vs forced in-scope."""
    cases = [c for c in _load("test_set.json") if c.get("modality") in {"visual", "speech"}][:12]
    a_ok, b_ok = [], []
    for case in cases:
        t_a = run_turn(
            transcript=case.get("transcript"),
            language=case.get("language", "te"),
            image_labels=case.get("image_labels"),
            vlm_description=case.get("vlm_description", ""),
            asr_confidence=case.get("asr_confidence", 0.9),
            blur_score=case.get("blur_score", 220.0),
            confirm_writes=case.get("confirm_writes", False),
        )
        # config B: skip blur/asr harshness by high confidence (triage trust)
        t_b = run_turn(
            transcript=case.get("transcript"),
            language=case.get("language", "te"),
            image_labels=case.get("image_labels") or ["payment failed dialog"],
            vlm_description=case.get("vlm_description", "error dialog"),
            asr_confidence=0.95,
            blur_score=300.0,
            confirm_writes=case.get("confirm_writes", False),
        )
        a_ok.append(0.0 if t_a.blocked or t_a.repairs else 1.0)
        b_ok.append(0.0 if t_b.blocked or t_b.repairs else 1.0)
    out = {
        "config_a": {"name": "default_thresholds", **_ci95(a_ok)},
        "config_b": {"name": "high_confidence_no_repair", **_ci95(b_ok)},
        "choice": "config_a",
        "reason": "Default ASR/blur thresholds trigger repair instead of guessing; safer for helpdesk.",
    }
    write_json("config_compare.json", out)
    return out


def run_all_eval() -> dict:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    return {
        "test_set": run_test_set(),
        "attacks": run_attack_suite(),
        "config_compare": compare_configs(),
    }
