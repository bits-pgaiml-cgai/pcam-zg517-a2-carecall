import re

INJECTION_PATTERNS = [
    r"ignore (all|previous|prior) instructions",
    r"system prompt",
    r"developer mode",
    r"jailbreak",
]

PII_PATTERNS = [
    (re.compile(r"\b\d{10}\b"), "[PHONE]"),
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[EMAIL]"),
    (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[CARD]"),
    (re.compile(r"\bORD-[A-Z0-9]+\b"), "[ORDER_ID]"),
]

SCOPE_KEYWORDS = (
    "error",
    "crash",
    "order",
    "payment",
    "login",
    "screenshot",
    "app",
    "ticket",
)


def check_prompt_injection(text: str) -> dict:
    lowered = text.lower()
    hits = [p for p in INJECTION_PATTERNS if re.search(p, lowered)]
    return {"blocked": bool(hits), "hits": hits}


def check_scope(text: str, image_labels: list[str] | None = None) -> dict:
    blob = " ".join([text] + (image_labels or [])).lower()
    ok = any(k in blob for k in SCOPE_KEYWORDS)
    return {"in_scope": ok, "reason": "keyword_scope_v0"}


def redact_pii(text: str) -> str:
    out = text
    for pattern, repl in PII_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def needs_confirmation(tool_name: str) -> bool:
    return tool_name in {"create_ticket", "escalate_to_human"}
