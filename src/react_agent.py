"""Minimal ReAct loop with six mandatory guards."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout
from dataclasses import dataclass, field
from typing import Any, Callable

from pydantic import ValidationError

from src.config import (
    REACT_MAX_ITERS,
    REACT_REPEAT_WINDOW,
    TOOL_MAX_FAILURES,
    TOOL_TIMEOUT_SEC,
)
from src.guardrails import needs_confirmation, redact_pii
from src.tools import TOOL_REGISTRY
from src.tools.schemas import CreateTicketArgs, EscalateArgs, LookupOrderArgs

SCHEMA_BY_TOOL = {
    "lookup_order": LookupOrderArgs,
    "create_ticket": CreateTicketArgs,
    "escalate_to_human": EscalateArgs,
}


@dataclass
class ReactState:
    thoughts: list[str] = field(default_factory=list)
    actions: list[dict] = field(default_factory=list)
    observations: list[dict] = field(default_factory=list)
    failures: dict[str, int] = field(default_factory=dict)
    stopped_reason: str | None = None
    final_answer: str | None = None


def _validate_args(tool_name: str, args: dict) -> tuple[dict | None, str | None]:
    schema = SCHEMA_BY_TOOL.get(tool_name)
    if schema is None:
        return None, f"Unknown tool: {tool_name}"
    try:
        parsed = schema(**args)
        return parsed.model_dump(), None
    except ValidationError as exc:
        return None, json.dumps(exc.errors())


_TOOL_ARG_KEYS = {
    "lookup_order": {"order_id"},
    "create_ticket": {"issue", "category", "order_id", "urgency"},
    "escalate_to_human": {"reason", "emotion_label", "emotion_score", "ticket_id"},
}


def _filter_tool_args(tool_name: str, args: dict) -> dict:
    allowed = _TOOL_ARG_KEYS.get(tool_name)
    if allowed is None:
        return dict(args or {})
    return {k: v for k, v in dict(args or {}).items() if k in allowed}


def _run_tool(tool_name: str, args: dict, *, confirmed: bool) -> dict:
    fn: Callable = TOOL_REGISTRY[tool_name]
    cleaned = _filter_tool_args(tool_name, args)
    if tool_name in {"create_ticket", "escalate_to_human"}:
        return fn(**cleaned, confirmed=confirmed)
    return fn(**cleaned)


def execute_tool_call(
    tool_name: str,
    args: dict,
    *,
    confirmed: bool = False,
    timeout_sec: float = TOOL_TIMEOUT_SEC,
) -> dict:
    cleaned, err = _validate_args(tool_name, args)
    if err:
        return {"ok": False, "error": err, "guard": "input_validation"}

    if needs_confirmation(tool_name) and not confirmed:
        return {
            "ok": False,
            "needs_confirmation": True,
            "preview": cleaned,
            "guard": "confirmation",
        }

    with ThreadPoolExecutor(max_workers=1) as pool:
        fut = pool.submit(_run_tool, tool_name, cleaned, confirmed=confirmed)
        try:
            result = fut.result(timeout=timeout_sec)
        except FuturesTimeout:
            return {"ok": False, "error": "timeout", "guard": "timeout"}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc), "guard": "exception"}

    if isinstance(result, dict):
        for key in ("issue", "reason", "order"):
            if key in result and isinstance(result[key], str):
                result[key] = redact_pii(result[key])
    return result


def run_react(
    planned_calls: list[dict],
    *,
    confirmed_tools: set[str] | None = None,
    allow_parallel: bool = True,
) -> ReactState:
    """Execute a planned thought→action→observation sequence with guards.

    `planned_calls` items: {thought, tool, args} or parallel group
    {thought, parallel: [{tool, args}, ...]}
    """
    state = ReactState()
    confirmed_tools = confirmed_tools or set()
    recent_sigs: list[str] = []

    for step_i, step in enumerate(planned_calls):
        if step_i >= REACT_MAX_ITERS:
            state.stopped_reason = "iteration_limit"
            break

        thought = step.get("thought", "")
        state.thoughts.append(thought)

        calls = step.get("parallel") if "parallel" in step else [step]
        if not isinstance(calls, list):
            calls = [calls]

        if not allow_parallel and len(calls) > 1:
            calls = calls[:1]

        batch_obs: list[dict] = []
        for call in calls:
            tool = call["tool"]
            args = call.get("args", {})
            sig = f"{tool}:{json.dumps(args, sort_keys=True)}"
            recent_sigs.append(sig)
            if len(recent_sigs) >= REACT_REPEAT_WINDOW:
                window = recent_sigs[-REACT_REPEAT_WINDOW:]
                if len(set(window)) == 1:
                    state.stopped_reason = "repetition_detection"
                    state.observations.append({"guard": "repetition_detection", "sig": sig})
                    return state

            if state.failures.get(tool, 0) >= TOOL_MAX_FAILURES:
                state.stopped_reason = "per_tool_failure_count"
                obs = {"tool": tool, "ok": False, "guard": "per_tool_failure_count"}
                state.observations.append(obs)
                batch_obs.append(obs)
                continue

            t0 = time.perf_counter()
            result = execute_tool_call(
                tool,
                args,
                confirmed=tool in confirmed_tools,
            )
            result = dict(result)
            result["latency_ms"] = (time.perf_counter() - t0) * 1000
            state.actions.append({"tool": tool, "args": args})
            state.observations.append({"tool": tool, "result": result})
            batch_obs.append(result)

            if not result.get("ok") and not result.get("needs_confirmation"):
                state.failures[tool] = state.failures.get(tool, 0) + 1

            if result.get("needs_confirmation"):
                state.stopped_reason = "awaiting_confirmation"
                state.final_answer = None
                return state

        # graceful degradation: if all failed, stop with partial answer
        if batch_obs and all(not o.get("ok") for o in batch_obs):
            state.stopped_reason = "graceful_degradation"
            state.final_answer = "I could not complete the tool steps. Please retry or escalate."
            return state

    if state.stopped_reason is None:
        state.stopped_reason = "completed"
    return state


def plan_helpdesk_calls(
    *,
    order_id: str | None,
    want_ticket: bool,
    want_escalate: bool,
    issue: str,
    emotion_label: str | None = None,
    emotion_score: float | None = None,
) -> list[dict]:
    """Deterministic planner used until the LLM JSON emitter is wired in Colab."""
    plan: list[dict] = []
    if order_id:
        plan.append(
            {
                "thought": "Look up the order before creating a ticket.",
                "tool": "lookup_order",
                "args": {"order_id": order_id},
            }
        )
    if want_escalate:
        plan.append(
            {
                "thought": "Emotion or user asked for human hand-off.",
                "tool": "escalate_to_human",
                "args": {
                    "reason": issue[:280],
                    "emotion_label": emotion_label,
                    "emotion_score": emotion_score,
                },
            }
        )
    elif want_ticket:
        if order_id:
            # multi-step already has lookup; ticket next
            plan.append(
                {
                    "thought": "Create a ticket grounded in the order lookup.",
                    "tool": "create_ticket",
                    "args": {
                        "issue": issue[:480],
                        "category": "payment",
                        "order_id": order_id,
                        "urgency": "high",
                    },
                }
            )
        else:
            plan.append(
                {
                    "thought": "No order id; open a generic crash ticket.",
                    "tool": "create_ticket",
                    "args": {
                        "issue": issue[:480],
                        "category": "app_crash",
                        "urgency": "medium",
                    },
                }
            )
    return plan
