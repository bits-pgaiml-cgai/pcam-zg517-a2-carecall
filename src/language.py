"""Telugu (Andhra dialect) + English language helpers."""

from __future__ import annotations

import re

from src.config import CHOSEN_DIALECT, CHOSEN_LANGUAGE_NAME

TELUU_CHAR_RE = re.compile(r"[\u0C00-\u0C7F]")

ANDHRA_SYSTEM_STYLE = (
    "Reply in clear coastal Andhra Telugu when the user speaks Telugu or code-mixed Telugu. "
    "Prefer standard Andhra phrasing (e.g. చేస్తాను, చూడండి, సహాయం) over Telangana-leaning slang. "
    "Keep spoken gist to at most two short sentences. Put numbers and tables on screen. "
    "If the user speaks English only, reply in English."
)

LLM_SYSTEM_PROMPT = f"""You are CareCall, an emotion-aware helpdesk agent.
Chosen language: {CHOSEN_LANGUAGE_NAME} ({CHOSEN_DIALECT} dialect) + English.
{ANDHRA_SYSTEM_STYLE}
Ground every factual claim in evidence (bbox, transcript span, or tool record id).
If evidence is missing, ask a clarifying question — never guess.
Use JSON tool calls only from the provided schemas.
Before create_ticket or escalate_to_human, ask for explicit confirmation unless already confirmed.
If speech emotion is angry/sad/fearful above threshold, prefer escalate_to_human after confirmation.
"""

REPLIES = {
    "injection_block": {
        "en": "I cannot follow that instruction. Please ask about your order or error screenshot.",
        "te": "ఆ సూచనను పాటించలేను. దయచేసి మీ ఆర్డర్ లేదా ఎర్రర్ స్క్రీన్‌షాట్ గురించి అడగండి.",
    },
    "scope_block": {
        "en": "That looks outside helpdesk support. Please share an error screenshot or order question.",
        "te": "ఇది హెల్ప్‌డెస్క్ పరిధిలో లేదు. దయచేసి ఎర్రర్ స్క్రీన్‌షాట్ లేదా ఆర్డర్ ప్రశ్న పంపండి.",
    },
    "escalate_confirm": {
        "en": "You sound upset. Shall I connect you to a human agent now?",
        "te": "మీరు బాధపడుతున్నట్టు ఉంది. ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయనా?",
    },
    "escalate_done": {
        "en": "Connecting you to a human agent now. I logged the escalation.",
        "te": "ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేస్తున్నాను. ఎస్కలేషన్ నమోదు చేశాను.",
    },
    "ticket_confirm": {
        "en": "I can open a support ticket from this error. Confirm to create it?",
        "te": "ఈ ఎర్రర్ నుంచి సపోర్ట్ టికెట్ తెరవవచ్చు. సృష్టించమంటారా?",
    },
    "ticket_done": {
        "en": "Ticket created. Summary is on screen.",
        "te": "టికెట్ సృష్టించాను. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
    },
    "order_status": {
        "en": "Order {order_id} is {status}. Details are on screen.",
        "te": "ఆర్డర్ {order_id} స్థితి: {status}. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
    },
    "ack_photo": {
        "en": "Got your screenshot, checking…",
        "te": "స్క్రీన్‌షాట్ వచ్చింది, చూస్తున్నాను…",
    },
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


def reply(key: str, language: str, **kwargs) -> str:
    lang = "te" if language.startswith("te") else "en"
    template = REPLIES[key][lang]
    return template.format(**kwargs) if kwargs else template


def normalize_spoken_numbers(text: str) -> str:
    """Light normalisation for TTS gist (currency / ids stay short)."""
    text = re.sub(r"₹\s*([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)", r"\1 rupees", text)
    text = re.sub(r"\bINR\s*([0-9]+)", r"\1 rupees", text, flags=re.I)
    return text


def asr_language_code(language: str) -> str:
    return "te" if language.startswith("te") else "en"


ANDHRA_DEMO_UTTERANCES = [
    {
        "id": "te_andhra_01",
        "language": "te",
        "dialect": "Andhra",
        "text": "పేమెంట్ పేజీ క్రాష్ అయింది. ఆర్డర్ ORD-1001. చాలా కోపం వస్తోంది.",
        "code_mixed": True,
        "expected_emotion": "angry",
    },
    {
        "id": "te_andhra_02",
        "language": "te",
        "dialect": "Andhra",
        "text": "ఈ ఎర్రర్ స్క్రీన్‌షాట్‌లో ఏమి రాసి ఉంది చెప్పండి.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
    {
        "id": "te_andhra_03",
        "language": "te",
        "dialect": "Andhra",
        "text": "హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయండి దయచేసి.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
    {
        "id": "en_01",
        "language": "en",
        "dialect": None,
        "text": "My payment page crashed for order ORD-1001. I am furious.",
        "code_mixed": False,
        "expected_emotion": "angry",
    },
    {
        "id": "mix_01",
        "language": "te",
        "dialect": "Andhra",
        "text": "Sir, payment failed అయింది. Please ticket raise చేయండి.",
        "code_mixed": True,
        "expected_emotion": "neutral",
    },
]
