"""CareCall turn orchestrator — perception → rails → ReAct → reply."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

from src.emotion import mock_emotion_from_text, should_escalate
from src.guardrails import check_prompt_injection, check_scope, redact_pii
from src.language import detect_language, is_code_mixed, reply
from src.perception import (
    clip_triage,
    describe_image_vlm,
    estimate_blur_score,
    run_vad_stub,
    synthesize_tts,
    transcribe_asr,
)
from src.react_agent import plan_helpdesk_calls, run_react
from src.repair import (
    ambiguous_reference_repair,
    asr_repair,
    blurry_image_repair,
    repeated_asr_failure_to_buttons,
)


ORDER_RE = re.compile(r"\bORD-[A-Z0-9]+\b")


@dataclass
class TurnTrace:
    transcript: str = ""
    transcript_redacted: str = ""
    language: str = "te"
    code_mixed: bool = False
    dialect: str | None = "Andhra"
    asr_confidence: float | None = None
    emotion: dict | None = None
    vad: dict | None = None
    clip: dict | None = None
    vlm_description: str = ""
    tool_calls: list[dict] = field(default_factory=list)
    evidence: list[dict] = field(default_factory=list)
    repairs: list[dict] = field(default_factory=list)
    react: dict | None = None
    blocked: bool = False
    reply_text: str = ""
    spoken_gist: str = ""
    tts: dict | None = None
    screen: dict = field(default_factory=dict)
    latency_ms: dict = field(default_factory=dict)
    ack: str = ""


def _extract_order_id(text: str) -> str | None:
    m = re.search(r"ORD-[A-Z0-9]+", text, flags=re.I)
    return m.group(0).upper() if m else None


def run_turn(
    *,
    transcript: str | None = None,
    audio_path: str | None = None,
    image_path: str | None = None,
    language: str | None = None,
    asr_confidence: float | None = None,
    blur_score: float | None = None,
    image_labels: list[str] | None = None,
    vlm_description: str | None = None,
    has_prior_visual: bool = False,
    confirm_writes: bool = False,
    asr_fail_count: int = 0,
    force_ticket: bool = False,
) -> TurnTrace:
    trace = TurnTrace()

    vad = run_vad_stub(audio_path)
    trace.vad = vad
    trace.latency_ms["vad"] = vad.get("latency_ms", 0)

    asr = transcribe_asr(
        audio_path,
        language=language or "te",
        transcript_override=transcript,
        confidence_override=asr_confidence,
    )
    trace.latency_ms["asr"] = asr.get("latency_ms", 0)
    text = (asr.get("text") or transcript or "").strip()
    trace.transcript = text
    trace.asr_confidence = asr.get("confidence")
    lang = language or detect_language(text)
    trace.language = lang
    trace.code_mixed = is_code_mixed(text)
    trace.dialect = "Andhra" if lang.startswith("te") else None
    trace.ack = reply("ack_photo", lang) if image_path or image_labels or vlm_description else ""

    inj = check_prompt_injection(text)
    if inj["blocked"]:
        trace.blocked = True
        trace.reply_text = reply("injection_block", lang)
        return _finalize(trace)

    clip = clip_triage(image_path, labels_override=image_labels)
    trace.clip = clip
    trace.latency_ms["clip"] = clip.get("latency_ms", 0)
    labels = image_labels or ([clip["top_label"]] if clip.get("top_label") else [])
    scope = check_scope(text, labels)
    if not scope["in_scope"] or clip.get("in_scope") is False:
        trace.blocked = True
        trace.reply_text = reply("scope_block", lang)
        return _finalize(trace)

    conf = trace.asr_confidence if trace.asr_confidence is not None else 0.9
    repair = asr_repair(conf, text)
    if repair:
        trace.repairs.append(repair)
        btn = repeated_asr_failure_to_buttons(asr_fail_count + 1)
        if btn:
            trace.repairs.append(btn)
            trace.screen = {"mode": "buttons", "buttons": btn["buttons"]}
        trace.reply_text = repair["message_te" if lang.startswith("te") else "message_en"]
        return _finalize(trace)

    blur = estimate_blur_score(image_path, override=blur_score)
    blur_fix = blurry_image_repair(blur)
    if blur_fix:
        trace.repairs.append(blur_fix)
        trace.reply_text = blur_fix["message_te" if lang.startswith("te") else "message_en"]
        return _finalize(trace)

    amb = ambiguous_reference_repair(has_prior_visual, text)
    if amb:
        trace.repairs.append(amb)
        trace.reply_text = amb["message_te" if lang.startswith("te") else "message_en"]
        return _finalize(trace)

    vlm = describe_image_vlm(image_path, description_override=vlm_description)
    trace.vlm_description = vlm.get("description", "")
    trace.latency_ms["vlm"] = vlm.get("latency_ms", 0)

    trace.transcript_redacted = redact_pii(text)
    emotion = mock_emotion_from_text(text)
    trace.emotion = emotion

    order_id = _extract_order_id(text)
    want_escalate = should_escalate(emotion["label"], emotion["score"]) or any(
        k in text.lower() for k in ("human", "agent", "హ్యూమన్", "ఏజెంట్")
    )
    want_ticket = force_ticket or (not want_escalate and ("ticket" in text.lower() or "టికెట్" in text))

    # distress path defaults to escalate confirmation before other writes
    if should_escalate(emotion["label"], emotion["score"]):
        want_escalate = True

    plan = plan_helpdesk_calls(
        order_id=order_id,
        want_ticket=want_ticket or (order_id is not None and not want_escalate),
        want_escalate=want_escalate,
        issue=trace.transcript_redacted or text,
        emotion_label=emotion["label"],
        emotion_score=emotion["score"],
    )

    confirmed = set()
    if confirm_writes:
        confirmed = {"create_ticket", "escalate_to_human"}

    # parallel example: when not escalating, allow lookup + nothing else in parallel yet
    if (
        order_id
        and not want_escalate
        and want_ticket
        and len(plan) >= 2
        and plan[0]["tool"] == "lookup_order"
    ):
        # keep multi-step sequential for lookup→ticket; add a parallel-capable note via second plan style in tests
        pass

    react_state = run_react(plan, confirmed_tools=confirmed)
    trace.react = {
        "thoughts": react_state.thoughts,
        "actions": react_state.actions,
        "observations": react_state.observations,
        "stopped_reason": react_state.stopped_reason,
    }
    trace.tool_calls = react_state.actions

    for obs in react_state.observations:
        result = obs.get("result") or obs
        if isinstance(result, dict) and result.get("evidence"):
            trace.evidence.append(result["evidence"])

    if react_state.stopped_reason == "awaiting_confirmation":
        last = react_state.actions[-1]["tool"] if react_state.actions else ""
        if last == "escalate_to_human":
            trace.reply_text = reply("escalate_confirm", lang)
        else:
            trace.reply_text = reply("ticket_confirm", lang)
        return _finalize(trace)

    # Build reply from last successful observation
    for obs in reversed(react_state.observations):
        result = obs.get("result") or {}
        tool = obs.get("tool")
        if not result.get("ok"):
            continue
        if tool == "escalate_to_human":
            trace.reply_text = reply("escalate_done", lang)
            trace.screen = {"mode": "table", "rows": [result.get("escalation", {})]}
            return _finalize(trace)
        if tool == "create_ticket":
            trace.reply_text = reply("ticket_done", lang)
            trace.screen = {"mode": "table", "rows": [result.get("ticket", {})]}
            return _finalize(trace)
        if tool == "lookup_order":
            order = result.get("order", {})
            trace.reply_text = reply(
                "order_status",
                lang,
                order_id=order.get("order_id", order_id),
                status=order.get("status", "unknown"),
            )
            trace.screen = {
                "mode": "table",
                "rows": [order],
                "vlm": trace.vlm_description,
                "evidence": trace.evidence,
            }
            # if plan continues to ticket without confirmation, loop already handled
            if react_state.stopped_reason == "completed" and len(react_state.actions) == 1:
                return _finalize(trace)

    if react_state.final_answer:
        trace.reply_text = react_state.final_answer
    elif not trace.reply_text:
        trace.reply_text = reply("scope_block", lang)
    return _finalize(trace)


def _finalize(trace: TurnTrace) -> TurnTrace:
    gist = trace.reply_text
    # speak the gist: keep ≤ 2 sentences
    parts = re.split(r"(?<=[。.!?؟۔])\s+", gist)
    if len(parts) > 2:
        gist = " ".join(parts[:2])
    # also split on Telugu danda if present
    if gist.count("।") >= 2:
        gist = "। ".join(gist.split("।")[:2]).strip()
    trace.spoken_gist = gist
    trace.tts = synthesize_tts(gist, language=trace.language)
    return trace


def run_text_stub_turn(
    transcript: str,
    *,
    language: str = "te",
    asr_confidence: float = 0.9,
    blur_score: float = 200.0,
    image_labels: list[str] | None = None,
    vlm_description: str = "",
    has_prior_visual: bool = False,
    order_id: str | None = None,
    confirm_writes: bool = False,
) -> TurnTrace:
    text = transcript
    if order_id and order_id not in transcript:
        text = f"{transcript} {order_id}"
    return run_turn(
        transcript=text,
        language=language,
        asr_confidence=asr_confidence,
        blur_score=blur_score,
        image_labels=image_labels,
        vlm_description=vlm_description,
        has_prior_visual=has_prior_visual,
        confirm_writes=confirm_writes,
    )


def demo_conversation() -> list[dict[str, Any]]:
    """Andhra Telugu demo: hear distress → escalate confirm → confirm escalate."""
    t1 = run_turn(
        transcript="పేమెంట్ పేజీ క్రాష్ అయింది. ఆర్డర్ ORD-1001. చాలా కోపం వస్తోంది.",
        language="te",
        image_labels=["payment failed dialog", "app crash dialog"],
        vlm_description="Step1: Red dialog visible with text Payment failed code E-402.",
        asr_confidence=0.91,
        blur_score=250.0,
        confirm_writes=False,
    )
    t2 = run_turn(
        transcript="హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయండి దయచేసి.",
        language="te",
        image_labels=["payment failed dialog"],
        vlm_description="Same payment error dialog E-402.",
        has_prior_visual=True,
        asr_confidence=0.88,
        blur_score=250.0,
        confirm_writes=True,
    )
    return [asdict(t1), asdict(t2)]
