from src.config import ASR_CONFIDENCE_REPAIR, BLUR_SCORE_REPAIR

REPAIR_TE = {
    "asr_confirm": {
        "coastal_andhra": 'నేను విన్నది: "{transcript}". ఇది సరియైనదేనా?',
        "telangana": 'నేను విన్నది: "{transcript}". ఇదేనా సరిగ్గా?',
        "rayalaseema": 'నేను విన్నది: "{transcript}". ఇది సరియైనదా?',
        "north_andhra": 'నేను విన్నది: "{transcript}". ఇది సరియైనదేనా?',
    },
    "blurry_retake": {
        "coastal_andhra": "స్క్రీన్‌షాట్ అస్పష్టంగా ఉంది. కాస్త వెలుతురు బాగుండేలా మళ్లీ తీసి అప్‌లోడ్ చేయండి.",
        "telangana": "స్క్రీన్‌షాట్ బ్లర్‌గా ఉంది. కాస్త లైట్ బాగుండేలా మళ్లీ తీసి అప్‌లోడ్ చెయ్యండి.",
        "rayalaseema": "స్క్రీన్‌షాట్ అస్పష్టంగా ఉంది. వెలుతురు బాగుండేలా మళ్లీ తీసి అప్‌లోడ్ చేయండి.",
        "north_andhra": "స్క్రీన్‌షాట్ అస్పష్టంగా ఉంది. వెలుతురు బాగుండేలా మళ్లీ తీసి అప్‌లోడ్ చేయండి.",
    },
    "clarify_reference": {
        "coastal_andhra": "మీరు ఏ స్క్రీన్‌షాట్ గురించి అడుగుతున్నారు — ఇప్పటిది లేదా ముందు పంపినది?",
        "telangana": "ఏ స్క్రీన్‌షాట్ గురించి అడుగుతున్నారు — ఇప్పటిది లేదా ముందు పంపినది?",
        "rayalaseema": "మీరు ఏ స్క్రీన్‌షాట్ గురించి అడుగుతున్నారు — ఇప్పటిది లేదా ముందు పంపినది?",
        "north_andhra": "మీరు ఏ స్క్రీన్‌షాట్ గురించి అడుగుతున్నారు — ఇప్పటిది లేదా ముందు పంపినది?",
    },
    "voice_to_buttons": {
        "coastal_andhra": "వినడం కష్టంగా ఉంది. దయచేసి స్క్రీన్‌పై ఒక ఆప్షన్ నొక్కండి.",
        "telangana": "వినడం కష్టంగా ఉంది. స్క్రీన్ మీద ఒక ఆప్షన్ నొక్కండి.",
        "rayalaseema": "వినడం కష్టంగా ఉంది. దయచేసి స్క్రీన్‌పై ఒక ఆప్షన్ నొక్కండి.",
        "north_andhra": "వినడం కష్టంగా ఉంది. దయచేసి స్క్రీన్‌పై ఒక ఆప్షన్ నొక్కండి.",
    },
}


def asr_repair(confidence: float, transcript: str) -> dict | None:
    if confidence >= ASR_CONFIDENCE_REPAIR:
        return None
    return {
        "path": "asr_confirm",
        "modality_switch": False,
        "message_en": f'I heard: "{transcript}". Is that correct?',
        "transcript": transcript,
    }


def blurry_image_repair(blur_score: float) -> dict | None:
    if blur_score >= BLUR_SCORE_REPAIR:
        return None
    return {
        "path": "blurry_retake",
        "modality_switch": True,
        "message_en": "The screenshot looks blurry. Please retake in better light, or tap to upload again.",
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
    }


def repeated_asr_failure_to_buttons(fail_count: int) -> dict | None:
    if fail_count < 2:
        return None
    return {
        "path": "voice_to_buttons",
        "modality_switch": True,
        "message_en": "I am having trouble hearing you. Please tap an option on screen.",
        "buttons": [
            "Order status",
            "Create ticket",
            "Talk to human",
            "ఆర్డర్ స్థితి",
            "టికెట్",
            "హ్యూమన్",
        ],
    }


def repair_message(repair: dict, language: str, dialect_id: str | None = None) -> str:
    if not language.startswith("te"):
        return repair.get("message_en", "")
    path = repair["path"]
    did = dialect_id or "coastal_andhra"
    template = REPAIR_TE[path].get(did) or REPAIR_TE[path]["coastal_andhra"]
    if "{transcript}" in template:
        return template.format(transcript=repair.get("transcript", ""))
    return template
