from src.config import ASR_CONFIDENCE_REPAIR, BLUR_SCORE_REPAIR


def asr_repair(confidence: float, transcript: str) -> dict | None:
    if confidence >= ASR_CONFIDENCE_REPAIR:
        return None
    return {
        "path": "asr_confirm",
        "modality_switch": False,
        "message_en": f'I heard: "{transcript}". Is that correct?',
        "message_te": f'నేను విన్నది: "{transcript}". ఇది సరియైనదేనా?',
    }


def blurry_image_repair(blur_score: float) -> dict | None:
    if blur_score >= BLUR_SCORE_REPAIR:
        return None
    return {
        "path": "blurry_retake",
        "modality_switch": True,
        "message_en": "The screenshot looks blurry. Please retake in better light, or tap to upload again.",
        "message_te": "స్క్రీన్‌షాట్ అస్పష్టంగా ఉంది. కాస్త వెలుతురు బాగుండేలా మళ్లీ తీసి అప్‌లోడ్ చేయండి.",
    }


def ambiguous_reference_repair(has_prior_visual: bool, phrase: str) -> dict | None:
    markers = ("this one", "that error", "ఇది", "అది", "ఈ ఎర్రర్", "ఆ స్క్రీన్")
    lowered = phrase.lower()
    if not any(m.lower() in lowered for m in markers):
        return None
    if has_prior_visual:
        return None
    return {
        "path": "clarify_reference",
        "modality_switch": True,
        "message_en": "Which screenshot do you mean — the latest one, or an earlier photo?",
        "message_te": "మీరు ఏ స్క్రీన్‌షాట్ గురించి అడుగుతున్నారు — ఇప్పటిది లేదా ముందు పంపినది?",
    }


def repeated_asr_failure_to_buttons(fail_count: int) -> dict | None:
    """Modality switch: voice → on-screen buttons after repeated ASR failure."""
    if fail_count < 2:
        return None
    return {
        "path": "voice_to_buttons",
        "modality_switch": True,
        "message_en": "I am having trouble hearing you. Please tap an option on screen.",
        "message_te": "వినడం కష్టంగా ఉంది. దయచేసి స్క్రీన్‌పై ఒక ఆప్షన్ నొక్కండి.",
        "buttons": ["Order status", "Create ticket", "Talk to human", "ఆర్డర్ స్థితి", "టికెట్", "హ్యూమన్"],
    }
