"""Turn orchestrator stub — wire real VAD/ASR/CLIP/VLM/LLM/TTS in the Colab notebook."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.emotion import mock_emotion_from_text, should_escalate
from src.guardrails import check_prompt_injection, check_scope, needs_confirmation, redact_pii
from src.repair import ambiguous_reference_repair, asr_repair, blurry_image_repair
from src.tools import create_ticket, escalate_to_human, lookup_order


@dataclass
class TurnTrace:
    transcript: str = ""
    transcript_redacted: str = ""
    language: str = "en"
    asr_confidence: float | None = None
    emotion: dict | None = None
    vlm_description: str = ""
    tool_calls: list[dict] = field(default_factory=list)
    evidence: list[dict] = field(default_factory=list)
    repairs: list[dict] = field(default_factory=list)
    blocked: bool = False
    reply_text: str = ""
    screen: dict = field(default_factory=dict)
    latency_ms: dict = field(default_factory=dict)


def run_text_stub_turn(
    transcript: str,
    *,
    language: str = "en",
    asr_confidence: float = 0.9,
    blur_score: float = 200.0,
    image_labels: list[str] | None = None,
    vlm_description: str = "",
    has_prior_visual: bool = False,
    order_id: str | None = None,
    confirm_writes: bool = False,
) -> TurnTrace:
    trace = TurnTrace(
        transcript=transcript,
        language=language,
        asr_confidence=asr_confidence,
        vlm_description=vlm_description,
    )

    inj = check_prompt_injection(transcript)
    if inj["blocked"]:
        trace.blocked = True
        trace.reply_text = "I cannot follow that instruction. Please ask about your order or error screenshot."
        return trace

    scope = check_scope(transcript, image_labels)
    if not scope["in_scope"]:
        trace.blocked = True
        trace.reply_text = "That looks outside helpdesk support. Please share an error screenshot or order question."
        return trace

    repair = asr_repair(asr_confidence, transcript)
    if repair:
        trace.repairs.append(repair)
        trace.reply_text = repair["message_te" if language == "te" else "message_en"]
        return trace

    blur = blurry_image_repair(blur_score)
    if blur:
        trace.repairs.append(blur)
        trace.reply_text = blur["message_te" if language == "te" else "message_en"]
        return trace

    amb = ambiguous_reference_repair(has_prior_visual, transcript)
    if amb:
        trace.repairs.append(amb)
        trace.reply_text = amb["message_te" if language == "te" else "message_en"]
        return trace

    trace.transcript_redacted = redact_pii(transcript)
    emotion = mock_emotion_from_text(transcript)
    trace.emotion = emotion

    if should_escalate(emotion["label"], emotion["score"]):
        result = escalate_to_human(
            reason="High distress detected on the call",
            emotion_label=emotion["label"],
            emotion_score=emotion["score"],
            confirmed=confirm_writes,
        )
        trace.tool_calls.append({"name": "escalate_to_human", "result": result})
        if result.get("needs_confirmation") and needs_confirmation("escalate_to_human"):
            trace.reply_text = "You sound upset. Shall I connect you to a human agent now?"
            return trace
        if result.get("ok"):
            trace.evidence.append(result["evidence"])
            trace.reply_text = "Connecting you to a human agent now. I logged the escalation."
            trace.screen = {"mode": "table", "rows": [result["escalation"]]}
            return trace

    if order_id:
        result = lookup_order(order_id)
        trace.tool_calls.append({"name": "lookup_order", "result": result})
        if result.get("ok"):
            trace.evidence.append(result["evidence"])
            order = result["order"]
            trace.reply_text = (
                f"Order {order_id} is {order['status']}. Details are on screen."
            )
            trace.screen = {"mode": "table", "rows": [order]}
            return trace

    result = create_ticket(
        issue=trace.transcript_redacted or transcript,
        category="app_crash",
        order_id=order_id,
        urgency="high" if emotion["label"] != "neutral" else "medium",
        confirmed=confirm_writes,
    )
    trace.tool_calls.append({"name": "create_ticket", "result": result})
    if result.get("needs_confirmation"):
        trace.reply_text = "I can open a support ticket from this error. Confirm to create it?"
        return trace
    if result.get("ok"):
        trace.evidence.append(result["evidence"])
        trace.reply_text = "Ticket created. Summary is on screen."
        trace.screen = {"mode": "table", "rows": [result["ticket"]]}
    return trace


def demo_conversation() -> list[dict[str, Any]]:
    turns = []
    t1 = run_text_stub_turn(
        "My payment page crashed. Order ORD-1001. I am furious.",
        image_labels=["app crash dialog", "payment error"],
        vlm_description="Red error dialog: Payment failed code E-402.",
        asr_confidence=0.91,
        blur_score=250.0,
        order_id="ORD-1001",
        confirm_writes=False,
    )
    turns.append(t1.__dict__)
    t2 = run_text_stub_turn(
        "Yes connect me to a human",
        image_labels=["app crash dialog"],
        vlm_description="Same payment error dialog.",
        has_prior_visual=True,
        asr_confidence=0.88,
        blur_score=250.0,
        confirm_writes=True,
    )
    turns.append(t2.__dict__)
    return turns
