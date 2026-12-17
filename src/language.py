"""Telugu (four regional dialects) + English language helpers."""

from __future__ import annotations

import re

from src.config import CHOSEN_DIALECT_ID, CHOSEN_LANGUAGE_NAME
from src.dialects import (
    dialect_reply,
    get_dialect,
    list_dialects,
)
from src.subdialects import (
    list_subdialects,
    resolve_variety,
    variety_style_prompt,
)

TELUU_CHAR_RE = re.compile(r"[\u0C00-\u0C7F]")

LLM_SYSTEM_PROMPT = f"""You are CareCall, an emotion-aware helpdesk agent.
Chosen language: {CHOSEN_LANGUAGE_NAME} + English.
Supported Telugu dialects (reply in the user's dialect when detected or selected):
1. Central — Coastal Andhra (default / standard base)
2. Northern — Telangana
3. Southern — Rayalaseema
4. Eastern — North Andhra / Kalingandhra
Default project preference: {get_dialect(CHOSEN_DIALECT_ID).common_name} (Guntur / Central standard-leaning).
Also support district-level sub-dialects (Godavari, Nellore, Srikakulam, Hyderabad, Warangal, …).
Use phonetic tendencies and local slang/particles from the active district (see style block).
Proverbs may appear on-screen as culture colour only — never as factual evidence.
{variety_style_prompt(CHOSEN_DIALECT_ID, "guntur")}
Keep spoken gist to at most two short sentences. Put numbers and tables on screen.
If the user speaks English only, reply in English.
Ground every factual claim in evidence (bbox, transcript span, or tool record id).
If evidence is missing, ask a clarifying question — never guess.
Use JSON tool calls only from the provided schemas.
Before create_ticket or escalate_to_human, ask for explicit confirmation unless already confirmed.
If speech emotion is angry/sad/fearful above threshold, prefer escalate_to_human after confirmation.
"""

REPLIES_EN = {
    "injection_block": "I cannot follow that instruction. Please ask about your order or error screenshot.",
    "scope_block": "That looks outside helpdesk support. Please share an error screenshot or order question.",
    "escalate_confirm": "You sound upset. Shall I connect you to a human agent now?",
    "escalate_done": "Connecting you to a human agent now. I logged the escalation.",
    "ticket_confirm": "I can open a support ticket from this error. Confirm to create it?",
    "ticket_done": "Ticket created. Summary is on screen.",
    "order_status": "Order {order_id} is {status}. Details are on screen.",
    "ack_photo": "Got your screenshot, checking…",
}


def detect_language(text: str) -> str:
    te_chars = len(TELUU_CHAR_RE.findall(text))
    latin = len(re.findall(r"[A-Za-z]", text))
    if te_chars == 0 and latin == 0:
        return "te"
    if te_chars > 0 and latin > 0:
        return "te" if te_chars >= latin * 0.3 else "en"
    if te_chars > 0:
        return "te"
    return "en"


def is_code_mixed(text: str) -> bool:
    return bool(TELUU_CHAR_RE.search(text) and re.search(r"[A-Za-z]{2,}", text))


def reply(key: str, language: str, dialect_id: str | None = None, **kwargs) -> str:
    if not language.startswith("te"):
        template = REPLIES_EN[key]
        return template.format(**kwargs) if kwargs else template
    return dialect_reply(key, dialect_id or CHOSEN_DIALECT_ID, **kwargs)


def normalize_spoken_numbers(text: str) -> str:
    text = re.sub(r"₹\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)", r"\1 rupees", text)
    text = re.sub(r"\bINR\s*([0-9]+)", r"\1 rupees", text, flags=re.I)
    return text


def asr_language_code(language: str) -> str:
    return "te" if language.startswith("te") else "en"


def resolve_dialect(
    text: str,
    *,
    preferred: str | None = None,
    preferred_subdialect: str | None = None,
    preferred_district: str | None = None,
) -> dict:
    """Resolve parent dialect + district sub-dialect (preference or cues)."""
    return resolve_variety(
        text,
        preferred_dialect=preferred,
        preferred_subdialect=preferred_subdialect,
        preferred_district=preferred_district,
    )


DIALECT_DEMO_UTTERANCES = [
    {
        "id": "te_coastal_01",
        "language": "te",
        "dialect_id": "coastal_andhra",
        "dialect": "Coastal Andhra",
        "text": "పేమెంట్ పేజీ క్రాష్ అయింది. ఆర్డర్ ORD-1001. చాలా కోపం వస్తోంది.",
        "code_mixed": True,
        "expected_emotion": "angry",
    },
    {
        "id": "te_telangana_01",
        "language": "te",
        "dialect_id": "telangana",
        "dialect": "Telangana",
        "text": "పేమెంట్ ఫెయిల్ అయింది అన్ని. ORD-1001. చాలా కోపం వస్తోంది కదా.",
        "code_mixed": True,
        "expected_emotion": "angry",
    },
    {
        "id": "te_rayalaseema_01",
        "language": "te",
        "dialect_id": "rayalaseema",
        "dialect": "Rayalaseema",
        "text": "రాయలసీమ నుంచి మాట్లాడుతున్నాను. పేమెంట్ ఎర్రర్ వచ్చింది ORD-1001.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
    {
        "id": "te_north_andhra_01",
        "language": "te",
        "dialect_id": "north_andhra",
        "dialect": "North Andhra",
        "text": "విశాఖ నుంచి కాల్. ఉత్తరాంధ్ర యాసలో — ఆర్డర్ ORD-1001 పేమెంట్ ఫెయిల్.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
    {
        "id": "en_01",
        "language": "en",
        "dialect_id": None,
        "dialect": None,
        "text": "My payment page crashed for order ORD-1001. I am furious.",
        "code_mixed": False,
        "expected_emotion": "angry",
    },
    {
        "id": "mix_01",
        "language": "te",
        "dialect_id": "coastal_andhra",
        "dialect": "Coastal Andhra",
        "text": "Sir, payment failed అయింది. Please ticket raise చేయండి.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
]

ANDHRA_DEMO_UTTERANCES = DIALECT_DEMO_UTTERANCES

__all__ = [
    "ANDHRA_DEMO_UTTERANCES",
    "DIALECT_DEMO_UTTERANCES",
    "LLM_SYSTEM_PROMPT",
    "asr_language_code",
    "detect_language",
    "dialect_style_prompt",
    "get_dialect",
    "is_code_mixed",
    "list_dialects",
    "list_subdialects",
    "normalize_spoken_numbers",
    "reply",
    "resolve_dialect",
    "variety_style_prompt",
]
