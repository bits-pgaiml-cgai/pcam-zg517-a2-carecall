"""Responsible-AI rails aligned with Session12 Guardrail Asha lab + MP2 multimodal needs."""

from __future__ import annotations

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

_PRESIDIO = None


def init_presidio() -> dict:
    """Session12-style Presidio + spaCy init (optional on Colab)."""
    global _PRESIDIO
    try:
        from presidio_analyzer import AnalyzerEngine
        from presidio_anonymizer import AnonymizerEngine

        _PRESIDIO = {
            "analyzer": AnalyzerEngine(),
            "anonymizer": AnonymizerEngine(),
        }
        return {"ok": True, "backend": "presidio"}
    except Exception as exc:  # noqa: BLE001
        _PRESIDIO = None
        return {"ok": False, "error": str(exc), "fallback": "regex"}


def check_prompt_injection(text: str) -> dict:
    lowered = text.lower()
    hits = [p for p in INJECTION_PATTERNS if re.search(p, lowered)]
    return {"blocked": bool(hits), "hits": hits}


def check_image_borne_injection(ocr_or_vlm_text: str) -> dict:
    return check_prompt_injection(ocr_or_vlm_text)


def check_scope(text: str, image_labels: list[str] | None = None) -> dict:
    blob = " ".join([text] + (image_labels or [])).lower()
    ok = any(k.lower() in blob for k in SCOPE_KEYWORDS)
    return {"in_scope": ok, "reason": "keyword_scope_v1"}


def redact_pii(text: str) -> str:
    """Regex first; Presidio when initialized (Session12)."""
    out = text
    for pattern, repl in PII_PATTERNS:
        out = pattern.sub(repl, out)
    if _PRESIDIO is not None:
        try:
            analyzer = _PRESIDIO["analyzer"]
            anonymizer = _PRESIDIO["anonymizer"]
            results = analyzer.analyze(text=out, language="en")
            if results:
                from presidio_anonymizer.entities import OperatorConfig

                anon = anonymizer.anonymize(
                    text=out,
                    analyzer_results=results,
                    operators={"DEFAULT": OperatorConfig("replace", {"new_value": "[PII]"})},
                )
                out = anon.text
        except Exception:  # noqa: BLE001
            pass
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
    img_inj = (
        check_image_borne_injection(vlm_or_ocr_text)
        if vlm_or_ocr_text
        else {"blocked": False, "hits": []}
    )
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
