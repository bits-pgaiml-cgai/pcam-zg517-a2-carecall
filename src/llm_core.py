"""LLM dialogue core — transformers (Colab) or Ollama, with planner fallback."""

from __future__ import annotations

import json
from typing import Any

import requests

from src import config as cfg
from src.language import LLM_SYSTEM_PROMPT
from src.react_agent import plan_helpdesk_calls, run_react
from src.tools.schemas import TOOL_JSON_SCHEMAS

_ACTIVE_BACKEND: str | None = None
_LLM = None
_TOKENIZER = None
_OLLAMA_URL: str = cfg.OLLAMA_BASE_URL
_OLLAMA_MODEL: str = cfg.OLLAMA_MODEL


def llm_status() -> dict:
    if _ACTIVE_BACKEND == "transformers":
        return {
            "loaded": _LLM is not None,
            "backend": "transformers",
            "model": cfg.MODEL_PLAN.get("llm"),
        }
    if _ACTIVE_BACKEND == "ollama":
        return {
            "loaded": True,
            "backend": "ollama",
            "model": _OLLAMA_MODEL,
            "base_url": _OLLAMA_URL,
        }
    return {"loaded": False, "backend": "planner_fallback", "configured": cfg.LLM_BACKEND}


def set_llm_backend(backend: str) -> dict:
    """Select runtime without loading weights. Values: transformers | ollama."""
    global _ACTIVE_BACKEND, _LLM, _TOKENIZER
    name = (backend or "").strip().lower()
    if name not in {"transformers", "ollama"}:
        return {"ok": False, "error": f"unknown backend: {backend}"}
    if name != _ACTIVE_BACKEND:
        _LLM = None
        _TOKENIZER = None
        _ACTIVE_BACKEND = None
    cfg.LLM_BACKEND = name
    return {"ok": True, "backend": name}


def load_llm(
    *,
    backend: str | None = None,
    model_id: str | None = None,
    load_in_4bit: bool = True,
    ollama_base_url: str | None = None,
    ollama_model: str | None = None,
) -> dict:
    """Load LLM for the selected backend. Falls back to planner if load fails."""
    name = (backend or cfg.LLM_BACKEND or "transformers").strip().lower()
    if name == "ollama":
        return _load_ollama(base_url=ollama_base_url, model=ollama_model or model_id)
    return _load_transformers(model_id=model_id, load_in_4bit=load_in_4bit)


def _load_transformers(*, model_id: str | None, load_in_4bit: bool) -> dict:
    global _ACTIVE_BACKEND, _LLM, _TOKENIZER

    mid = model_id or cfg.MODEL_PLAN["llm"]
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        _TOKENIZER = AutoTokenizer.from_pretrained(mid, trust_remote_code=True)
        if _TOKENIZER.pad_token is None:
            _TOKENIZER.pad_token = _TOKENIZER.eos_token
        kwargs: dict[str, Any] = {"trust_remote_code": True, "device_map": "auto"}
        if load_in_4bit and torch.cuda.is_available():
            from transformers import BitsAndBytesConfig

            kwargs["quantization_config"] = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_quant_type="nf4",
            )
        else:
            kwargs["torch_dtype"] = torch.float16 if torch.cuda.is_available() else torch.float32
        _LLM = AutoModelForCausalLM.from_pretrained(mid, **kwargs)
        _ACTIVE_BACKEND = "transformers"
        return {"ok": True, "backend": "transformers", "model": mid}
    except Exception as exc:  # noqa: BLE001
        _LLM = None
        _TOKENIZER = None
        _ACTIVE_BACKEND = None
        return {"ok": False, "backend": "transformers", "error": str(exc), "fallback": "planner"}


def _load_ollama(*, base_url: str | None, model: str | None) -> dict:
    global _ACTIVE_BACKEND, _LLM, _TOKENIZER, _OLLAMA_URL, _OLLAMA_MODEL

    _LLM = None
    _TOKENIZER = None
    _OLLAMA_URL = (base_url or cfg.OLLAMA_BASE_URL).rstrip("/")
    _OLLAMA_MODEL = model or cfg.OLLAMA_MODEL or cfg.MODEL_PLAN.get("llm_ollama", "qwen2.5:7b")
    try:
        r = requests.get(f"{_OLLAMA_URL}/api/tags", timeout=10)
        r.raise_for_status()
        names = {m.get("name") for m in r.json().get("models", [])}
        short = {_OLLAMA_MODEL.split(":")[0]}
        present = _OLLAMA_MODEL in names or any(
            (n or "").split(":")[0] in short for n in names
        )
        if not present and names:
            return {
                "ok": False,
                "backend": "ollama",
                "error": f"model {_OLLAMA_MODEL!r} not found; available={sorted(names)}",
                "fallback": "planner",
                "hint": f"ollama pull {_OLLAMA_MODEL}",
            }
        _ACTIVE_BACKEND = "ollama"
        return {
            "ok": True,
            "backend": "ollama",
            "model": _OLLAMA_MODEL,
            "base_url": _OLLAMA_URL,
            "models_seen": sorted(names)[:12],
        }
    except Exception as exc:  # noqa: BLE001
        _ACTIVE_BACKEND = None
        return {
            "ok": False,
            "backend": "ollama",
            "error": str(exc),
            "fallback": "planner",
            "hint": "Start Ollama locally, then: ollama pull qwen2.5:7b",
        }


def _parse_tool_calls(text: str) -> list[dict]:
    """Extract brace-balanced JSON objects that contain a tool name."""
    calls: list[dict] = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] != "{":
            i += 1
            continue
        depth = 0
        for j in range(i, n):
            ch = text[j]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    chunk = text[i : j + 1]
                    if '"tool"' in chunk:
                        try:
                            obj = json.loads(chunk)
                            if isinstance(obj, dict) and "tool" in obj:
                                calls.append(
                                    {
                                        "thought": obj.get("thought", ""),
                                        "tool": obj["tool"],
                                        "args": obj.get("args", {}) or {},
                                    }
                                )
                        except json.JSONDecodeError:
                            pass
                    i = j + 1
                    break
        else:
            break
    return calls


def _generate_transformers(prompt: str, *, max_new_tokens: int = 256) -> str:
    import torch

    messages = [
        {
            "role": "system",
            "content": "You are CareCall helpdesk. Reply with ONLY JSON tool-call objects. No markdown fences.",
        },
        {"role": "user", "content": prompt},
    ]
    text = _TOKENIZER.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = _TOKENIZER(text, return_tensors="pt")
    if torch.cuda.is_available():
        inputs = {k: v.to(_LLM.device) for k, v in inputs.items()}
    in_len = inputs["input_ids"].shape[-1]
    with torch.no_grad():
        out = _LLM.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=_TOKENIZER.pad_token_id,
        )
    return _TOKENIZER.decode(out[0, in_len:], skip_special_tokens=True).strip()


def _generate_ollama(prompt: str, *, max_new_tokens: int = 256) -> str:
    payload = {
        "model": _OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"num_predict": max_new_tokens, "temperature": 0},
    }
    payload["keep_alive"] = "30m"
    payload.setdefault("options", {})
    payload["options"].setdefault("num_ctx", 2048)
    r = requests.post(
        f"{_OLLAMA_URL}/api/generate",
        json=payload,
        timeout=cfg.OLLAMA_TIMEOUT_SEC,
    )
    r.raise_for_status()
    return (r.json().get("response") or "").strip()


def generate_text(prompt: str, *, max_new_tokens: int = 256) -> tuple[str, str]:
    """Return (text, backend_tag). Raises if no LLM backend is loaded."""
    if _ACTIVE_BACKEND == "transformers" and _LLM is not None and _TOKENIZER is not None:
        return _generate_transformers(prompt, max_new_tokens=max_new_tokens), "transformers"
    if _ACTIVE_BACKEND == "ollama":
        return _generate_ollama(prompt, max_new_tokens=max_new_tokens), "ollama"
    raise RuntimeError("No LLM backend loaded")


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
    ready = (_ACTIVE_BACKEND == "transformers" and _LLM is not None and _TOKENIZER is not None) or (
        _ACTIVE_BACKEND == "ollama"
    )
    if not ready:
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
        text, tag = generate_text(prompt, max_new_tokens=256)
        calls = _parse_tool_calls(text)
        if calls:
            return calls, f"llm_json:{tag}"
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
