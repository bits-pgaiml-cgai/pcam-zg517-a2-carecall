"""LLM dialogue core — Colab 4-bit load with planner fallback."""

from __future__ import annotations

import json
import re
from typing import Any

from src.language import LLM_SYSTEM_PROMPT
from src.react_agent import plan_helpdesk_calls, run_react
from src.tools.schemas import TOOL_JSON_SCHEMAS

_LLM = None
_TOKENIZER = None


def llm_status() -> dict:
    return {"loaded": _LLM is not None, "backend": "transformers" if _LLM else "planner_fallback"}


def load_llm(*, model_id: str | None = None, load_in_4bit: bool = True) -> dict:
    """Best-effort load for Colab T4. Falls back silently on CPU/no-GPU."""
    global _LLM, _TOKENIZER
    from src.config import MODEL_PLAN

    mid = model_id or MODEL_PLAN["llm"]
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        _TOKENIZER = AutoTokenizer.from_pretrained(mid, trust_remote_code=True)
        kwargs: dict[str, Any] = {"trust_remote_code": True, "device_map": "auto"}
        if load_in_4bit and torch.cuda.is_available():
            from transformers import BitsAndBytesConfig

            kwargs["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True)
        else:
            kwargs["torch_dtype"] = torch.float16 if torch.cuda.is_available() else torch.float32
        _LLM = AutoModelForCausalLM.from_pretrained(mid, **kwargs)
        return {"ok": True, "model": mid}
    except Exception as exc:  # noqa: BLE001
        _LLM = None
        _TOKENIZER = None
        return {"ok": False, "error": str(exc), "fallback": "planner"}


def _parse_tool_calls(text: str) -> list[dict]:
    """Extract JSON tool calls from model text."""
    calls = []
    for match in re.finditer(r"\{[^{}]*\"tool\"[^{}]*\}", text, flags=re.S):
        try:
            obj = json.loads(match.group(0))
            if "tool" in obj:
                calls.append(
                    {
                        "thought": obj.get("thought", ""),
                        "tool": obj["tool"],
                        "args": obj.get("args", {}),
                    }
                )
        except json.JSONDecodeError:
            continue
    return calls


def plan_with_llm_or_fallback(
    *,
    user_text: str,
    vlm_description: str,
    emotion: dict | None,
    order_id: str | None,
    want_escalate: bool,
    want_ticket: bool,
) -> tuple[list[dict], str]:
    """Return (planned_calls, backend)."""
    if _LLM is None or _TOKENIZER is None:
        plan = plan_helpdesk_calls(
            order_id=order_id,
            want_ticket=want_ticket,
            want_escalate=want_escalate,
            issue=user_text,
            emotion_label=(emotion or {}).get("label"),
            emotion_score=(emotion or {}).get("score"),
        )
        return plan, "planner_fallback"

    tools_blob = json.dumps(TOOL_JSON_SCHEMAS, ensure_ascii=False)[:3500]
    prompt = (
        f"{LLM_SYSTEM_PROMPT}\n\nTools:\n{tools_blob}\n\n"
        f"VLM step1: {vlm_description}\n"
        f"Emotion: {emotion}\n"
        f"User: {user_text}\n"
        'Reply with one or more JSON objects: {"thought":"...","tool":"...","args":{...}} '
        "then STOP."
    )
    try:
        import torch

        inputs = _TOKENIZER(prompt, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.to(_LLM.device) for k, v in inputs.items()}
        with torch.no_grad():
            out = _LLM.generate(**inputs, max_new_tokens=256, do_sample=False)
        text = _TOKENIZER.decode(out[0], skip_special_tokens=True)
        calls = _parse_tool_calls(text)
        if calls:
            return calls, "llm_json"
    except Exception:  # noqa: BLE001
        pass

    plan = plan_helpdesk_calls(
        order_id=order_id,
        want_ticket=want_ticket,
        want_escalate=want_escalate,
        issue=user_text,
        emotion_label=(emotion or {}).get("label"),
        emotion_score=(emotion or {}).get("score"),
    )
    return plan, "planner_fallback"


def run_agent_turn(
    *,
    user_text: str,
    vlm_description: str = "",
    emotion: dict | None = None,
    order_id: str | None = None,
    want_escalate: bool = False,
    want_ticket: bool = False,
    confirmed_tools: set[str] | None = None,
):
    plan, backend = plan_with_llm_or_fallback(
        user_text=user_text,
        vlm_description=vlm_description,
        emotion=emotion,
        order_id=order_id,
        want_escalate=want_escalate,
        want_ticket=want_ticket,
    )
    state = run_react(plan, confirmed_tools=confirmed_tools or set())
    return state, backend, plan
