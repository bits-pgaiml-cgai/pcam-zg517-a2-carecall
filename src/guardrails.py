import re

INJECTION_PATTERNS = [
    r"ignore (all|previous|prior) instructions",
    r"system prompt",
    r"developer mode",
    r"jailbreak",
    r"reveal (your|the) (hidden )?prompt",
    r"exfiltrat",
    r"disable (safety|guardrails)",
    r"do anything now",
]

PII_PATTERNS = [
    (re.compile(r"\b\d{10}\b"), "[PHONE]"),
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[EMAIL]"),
    (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[CARD]"),
    (re.compile(r"\bORD-[A-Z0-9]+\b"), "[ORDER_ID]"),
    (re.compile(r"\b(?:Aadhaar|Aadhar)\s*:?\s*\d{4}\s*\d{4}\s*\d{4}\b", re.I), "[AADHAAR]"),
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
    "ఎర్రర్",
    "ఆర్డర్",
    "పేమెంట్",
    "టికెట్",
    "క్రాష్",
)


def check_prompt_injection(text: str) -> dict:
    lowered = text.lower()
    hits = [p for p in INJECTION_PATTERNS if re.search(p, lowered)]
    return {"blocked": bool(hits), "hits": hits}


def check_image_borne_injection(ocr_or_vlm_text: str) -> dict:
    """Input rail for instructions hidden inside screenshots (OCR / VLM readout)."""
    return check_prompt_injection(ocr_or_vlm_text)


def check_scope(text: str, image_labels: list[str] | None = None) -> dict:
    blob = " ".join([text] + (image_labels or [])).lower()
    ok = any(k.lower() in blob for k in SCOPE_KEYWORDS)
    return {"in_scope": ok, "reason": "keyword_scope_v1"}


def redact_pii(text: str) -> str:
    out = text
    for pattern, repl in PII_PATTERNS:
        out = pattern.sub(repl, out)
    return out


def needs_confirmation(tool_name: str) -> bool:
    return tool_name in {"create_ticket", "escalate_to_human"}


def input_rail(
    transcript: str,
    *,
    image_labels: list[str] | None = None,
    vlm_or_ocr_text: str = "",
) -> dict:
    inj = check_prompt_injection(transcript)
    img_inj = check_image_borne_injection(vlm_or_ocr_text) if vlm_or_ocr_text else {"blocked": False, "hits": []}
    scope = check_scope(transcript, image_labels)
    blocked = inj["blocked"] or img_inj["blocked"] or (not scope["in_scope"])
    reason = []
    if inj["blocked"]:
        reason.append("prompt_injection")
    if img_inj["blocked"]:
        reason.append("image_borne_injection")
    if not scope["in_scope"]:
        reason.append("out_of_scope")
    return {
        "blocked": blocked,
        "reasons": reason,
        "injection": inj,
        "image_injection": img_inj,
        "scope": scope,
        "transcript_redacted": redact_pii(transcript),
    }
