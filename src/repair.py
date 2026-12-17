from src.config import ASR_CONFIDENCE_REPAIR, BLUR_SCORE_REPAIR


def asr_repair(confidence: float, transcript: str) -> dict | None:
    if confidence >= ASR_CONFIDENCE_REPAIR:
        return None
    return {
        "path": "asr_confirm",
        "modality_switch": False,
        "message_en": f'I heard: "{transcript}". Is that correct?',
        "message_te": f'నేను విన్నది: "{transcript}". ఇది సరియైనదా?',
    }


def blurry_image_repair(blur_score: float) -> dict | None:
    if blur_score >= BLUR_SCORE_REPAIR:
        return None
    return {
        "path": "blurry_retake",
        "modality_switch": True,
        "message_en": "The screenshot looks blurry. Please retake in better light, or tap to upload again.",
        "message_te": "స్క్రీన్‌షాట్ అస్పష్టంగా ఉంది. మరింత వెలుతురులో మళ్లీ తీసి అప్‌లోడ్ చేయండి.",
    }


def ambiguous_reference_repair(has_prior_visual: bool, phrase: str) -> dict | None:
    markers = ("this one", "that error", "ఇది", "అది")
    if not any(m in phrase.lower() for m in markers):
        return None
    if has_prior_visual:
        return None
    return {
        "path": "clarify_reference",
        "modality_switch": True,
        "message_en": "Which screenshot do you mean — the latest one, or an earlier photo?",
        "message_te": "మీరు ఏ స్క్రీన్‌షాట్ గురించి మాట్లాడుతున్నారు — ఇప్పటిది లేదా మునుపటిది?",
    }
