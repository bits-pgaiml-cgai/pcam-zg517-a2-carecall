"""CareCall turn orchestrator — perception → rails → ReAct → reply."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from typing import Any

from src.emotion import infer_emotion, should_escalate
from src.guardrails import input_rail, redact_pii
from src.language import detect_language, is_code_mixed, reply, resolve_dialect
from src.llm_core import run_agent_turn
from src.perception import (
    clip_triage,
    describe_image_vlm,
    estimate_blur_score,
    run_vad,
    synthesize_tts,
    transcribe_asr,
)
from src.repair import (
    ambiguous_reference_repair,
    asr_repair,
    blurry_image_repair,
    repair_message,
    repeated_asr_failure_to_buttons,
)
from src.trace_log import append_turn_trace


@dataclass
class TurnTrace:
    transcript: str = ""
    transcript_redacted: str = ""
    language: str = "te"
    code_mixed: bool = False
    dialect: str | None = "Coastal Andhra"
    dialect_id: str | None = "coastal_andhra"
    subdialect: str | None = "Guntur"
    subdialect_id: str | None = "guntur"
    dialect_meta: dict | None = None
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
    dialect_id: str | None = None,
    subdialect_id: str | None = None,
    district: str | None = None,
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

    vad = run_vad(audio_path)
    trace.vad = vad
    trace.latency_ms["vad"] = vad.get("latency_ms", 0)

    # Live multimodal: mic ASR + optional typed EN/TE in the same turn.
    # language=None → Whisper auto-detect (better for EN+Telugu code-mix speech).
    typed = (transcript or "").strip() or None
    use_audio = audio_path is not None
    asr = transcribe_asr(
        audio_path,
        language=language or "te",
        transcript_override=None if use_audio else typed,
        confidence_override=asr_confidence,
        auto_detect_language=language is None,
    )
    trace.latency_ms["asr"] = asr.get("latency_ms", 0)
    text = (asr.get("text") or "").strip()
    if use_audio and typed:
        text = f"{text} {typed}".strip() if text else typed
    elif not text and typed:
        text = typed
    trace.transcript = text
    trace.asr_confidence = asr.get("confidence")
    lang = language or detect_language(text)
    if language is None and asr.get("language") in {"te", "en"} and not text:
        lang = str(asr.get("language"))
    trace.language = lang
    trace.code_mixed = is_code_mixed(text)

    # Dialects apply whenever Telugu script/cues appear (incl. EN+TE code-mix).
    if lang.startswith("te") or is_code_mixed(text) or dialect_id:
        dmeta = resolve_dialect(
            text,
            preferred=dialect_id,
            preferred_subdialect=subdialect_id,
            preferred_district=district,
        )
        trace.dialect_meta = dmeta
        trace.dialect_id = dmeta["dialect_id"]
        trace.dialect = dmeta["common_name"]
        trace.subdialect_id = dmeta.get("subdialect_id")
        trace.subdialect = dmeta.get("subdialect_name")
    else:
        trace.dialect_id = None
        trace.dialect = None
        trace.subdialect_id = None
        trace.subdialect = None
        trace.dialect_meta = None

    did = trace.dialect_id
    trace.ack = (
        reply("ack_photo", lang, dialect_id=did)
        if image_path or image_labels or vlm_description
        else ""
    )

    clip = clip_triage(image_path, labels_override=image_labels)
    trace.clip = clip
    trace.latency_ms["clip"] = clip.get("latency_ms", 0)
    labels = image_labels or ([clip["top_label"]] if clip.get("top_label") else [])

    # Early VLM/OCR text for image-borne injection rail (override or later real VLM)
    early_vlm = vlm_description or ""
    rail = input_rail(text, image_labels=labels, vlm_or_ocr_text=early_vlm)
    if rail["blocked"] or clip.get("in_scope") is False:
        trace.blocked = True
        if "image_borne_injection" in rail["reasons"] or "prompt_injection" in rail["reasons"]:
            trace.reply_text = reply("injection_block", lang, dialect_id=did)
        else:
            trace.reply_text = reply("scope_block", lang, dialect_id=did)
        return _finalize(trace, log=True)

    conf = trace.asr_confidence if trace.asr_confidence is not None else 0.9
    repair = asr_repair(conf, text)
    if repair:
        trace.repairs.append(repair)
        btn = repeated_asr_failure_to_buttons(asr_fail_count + 1)
        if btn:
            trace.repairs.append(btn)
            trace.screen = {"mode": "buttons", "buttons": btn["buttons"]}
        trace.reply_text = repair_message(repair, lang, dialect_id=did)
        return _finalize(trace, log=True)

    blur = estimate_blur_score(image_path, override=blur_score)
    blur_fix = blurry_image_repair(blur)
    if blur_fix:
        trace.repairs.append(blur_fix)
        trace.reply_text = repair_message(blur_fix, lang, dialect_id=did)
        return _finalize(trace, log=True)

    amb = ambiguous_reference_repair(has_prior_visual, text)
    if amb:
        trace.repairs.append(amb)
        trace.reply_text = repair_message(amb, lang, dialect_id=did)
        return _finalize(trace, log=True)

    vlm_override = None if vlm_description in (None, "") else vlm_description
    vlm = describe_image_vlm(image_path, description_override=vlm_override)
    trace.vlm_description = vlm.get("description", "")
    trace.latency_ms["vlm"] = vlm.get("latency_ms", 0)

    # Second-pass image-borne injection on VLM readout
    if trace.vlm_description:
        rail2 = input_rail(text, image_labels=labels, vlm_or_ocr_text=trace.vlm_description)
        if "image_borne_injection" in rail2["reasons"]:
            trace.blocked = True
            trace.reply_text = reply("injection_block", lang, dialect_id=did)
            return _finalize(trace, log=True)

    trace.transcript_redacted = redact_pii(text)
    emotion = infer_emotion(audio_path=audio_path, transcript=text)
    trace.emotion = emotion

    order_id = _extract_order_id(text) or _extract_order_id(trace.vlm_description)
    want_escalate = should_escalate(emotion["label"], emotion["score"]) or any(
        k in text.lower() for k in ("human", "agent", "హ్యూమన్", "ఏజెంట్")
    )
    want_ticket = force_ticket or (
        not want_escalate and ("ticket" in text.lower() or "టికెట్" in text)
    )

    if should_escalate(emotion["label"], emotion["score"]):
        want_escalate = True

    confirmed = set()
    if confirm_writes:
        confirmed = {"create_ticket", "escalate_to_human"}

    react_state, agent_backend, plan = run_agent_turn(
        user_text=trace.transcript_redacted or text,
        vlm_description=trace.vlm_description,
        emotion=emotion,
        order_id=order_id,
        want_escalate=want_escalate,
        want_ticket=want_ticket or (order_id is not None and not want_escalate),
        confirmed_tools=confirmed,
    )
    trace.react = {
        "backend": agent_backend,
        "plan": plan,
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
            trace.reply_text = reply("escalate_confirm", lang, dialect_id=did)
        else:
            trace.reply_text = reply("ticket_confirm", lang, dialect_id=did)
        return _finalize(trace)

    for obs in reversed(react_state.observations):
        result = obs.get("result") or {}
        tool = obs.get("tool")
        if not result.get("ok"):
            continue
        if tool == "escalate_to_human":
            trace.reply_text = reply("escalate_done", lang, dialect_id=did)
            trace.screen = {"mode": "table", "rows": [result.get("escalation", {})]}
            return _finalize(trace)
        if tool == "create_ticket":
            trace.reply_text = reply("ticket_done", lang, dialect_id=did)
            trace.screen = {"mode": "table", "rows": [result.get("ticket", {})]}
            return _finalize(trace)
        if tool == "lookup_order":
            order = result.get("order", {})
            trace.reply_text = reply(
                "order_status",
                lang,
                dialect_id=did,
                order_id=order.get("order_id", order_id),
                status=order.get("status", "unknown"),
            )
            trace.screen = {
                "mode": "table",
                "rows": [order],
                "vlm": trace.vlm_description,
                "evidence": trace.evidence,
                "dialect_id": did,
            }
            if react_state.stopped_reason == "completed" and len(react_state.actions) == 1:
                return _finalize(trace)

    if react_state.final_answer:
        trace.reply_text = react_state.final_answer
    elif not trace.reply_text:
        trace.reply_text = reply("scope_block", lang, dialect_id=did)
    return _finalize(trace)


def _finalize(trace: TurnTrace, *, log: bool = True) -> TurnTrace:
    gist = trace.reply_text
    parts = re.split(r"(?<=[。.!?؟۔])\s+", gist)
    if len(parts) > 2:
        gist = " ".join(parts[:2])
    if gist.count("।") >= 2:
        gist = "। ".join(gist.split("।")[:2]).strip()
    trace.spoken_gist = gist
    trace.tts = synthesize_tts(gist, language=trace.language)
    if log:
        try:
            append_turn_trace(trace)
        except Exception:  # noqa: BLE001
            pass
    return trace


def run_text_stub_turn(
    transcript: str,
    *,
    language: str = "te",
    dialect_id: str | None = None,
    subdialect_id: str | None = None,
    district: str | None = None,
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
        dialect_id=dialect_id,
        subdialect_id=subdialect_id,
        district=district,
        asr_confidence=asr_confidence,
        blur_score=blur_score,
        image_labels=image_labels,
        vlm_description=vlm_description,
        has_prior_visual=has_prior_visual,
        confirm_writes=confirm_writes,
    )


def demo_conversation() -> list[dict[str, Any]]:
    """Coastal Andhra Telugu demo: distress → escalate confirm → confirmed escalate."""
    t1 = run_turn(
        transcript="పేమెంట్ పేజీ క్రాష్ అయింది. ఆర్డర్ ORD-1001. చాలా కోపం వస్తోంది.",
        language="te",
        dialect_id="coastal_andhra",
        subdialect_id="guntur",
        image_labels=["payment failed dialog", "app crash dialog"],
        vlm_description="Step1: Red dialog visible with text Payment failed code E-402.",
        asr_confidence=0.91,
        blur_score=250.0,
        confirm_writes=False,
    )
    t2 = run_turn(
        transcript="హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయండి దయచేసి.",
        language="te",
        dialect_id="coastal_andhra",
        subdialect_id="guntur",
        image_labels=["payment failed dialog"],
        vlm_description="Same payment error dialog E-402.",
        has_prior_visual=True,
        asr_confidence=0.88,
        blur_score=250.0,
        confirm_writes=True,
    )
    return [asdict(t1), asdict(t2)]


def demo_all_dialects() -> list[dict[str, Any]]:
    """One short turn per dialect for bias / dialect coverage."""
    samples = [
        ("coastal_andhra", "పేమెంట్ ఫెయిల్ అయింది ORD-1001. స్థితి చెప్పండి."),
        ("telangana", "పేమెంట్ ఫెయిల్ అయింది కదా ORD-1001. స్టేటస్ చెప్పు."),
        ("rayalaseema", "రాయలసీమ నుంచి — ORD-1001 పేమెంట్ ఎర్రర్. స్థితి చెప్పండి."),
        ("north_andhra", "విశాఖ / ఉత్తరాంధ్ర — ORD-1001 పేమెంట్ ఫెయిల్. స్థితి చెప్పండి."),
    ]
    out = []
    for did, text in samples:
        turn = run_turn(
            transcript=text,
            language="te",
            dialect_id=did,
            image_labels=["payment failed dialog"],
            asr_confidence=0.9,
            blur_score=220.0,
            confirm_writes=True,
        )
        out.append(asdict(turn))
    return out
