from src.config import EMOTION_ESCALATE_LABELS, EMOTION_ESCALATE_THRESHOLD


def should_escalate(emotion_label: str | None, emotion_score: float | None) -> bool:
    if emotion_label is None or emotion_score is None:
        return False
    label = emotion_label.lower().strip()
    return label in EMOTION_ESCALATE_LABELS and emotion_score >= EMOTION_ESCALATE_THRESHOLD


def mock_emotion_from_text(transcript: str) -> dict:
    """Lexicon stub until emotion2vec is loaded in Colab.

    Includes Andhra Telugu distress cues used in demo utterances.
    """
    text = transcript.lower()
    angry_cues = (
        "angry",
        "furious",
        "frustrated",
        "కోపం",
        "చాలా కోపం",
        "మండిపోతున్న",
        "చిరాకు",
    )
    fear_cues = ("worried", "scared", "anxious", "భయం", "భయపడుతున్న", "ఆందోళన")
    sad_cues = ("sad", "upset", "disappointed", "బాధ", "బాధపడుతున్న", "నిరాశ")

    if any(w in text for w in angry_cues):
        return {"label": "angry", "score": 0.82, "backend": "lexicon_stub_andhra"}
    if any(w in text for w in fear_cues):
        return {"label": "fearful", "score": 0.71, "backend": "lexicon_stub_andhra"}
    if any(w in text for w in sad_cues):
        return {"label": "sad", "score": 0.68, "backend": "lexicon_stub_andhra"}
    return {"label": "neutral", "score": 0.55, "backend": "lexicon_stub_andhra"}


def load_emotion2vec_note() -> str:
    return (
        "Colab: pip install funasr modelscope; "
        "load emotion2vec/emotion2vec_plus_base and map labels to "
        f"{EMOTION_ESCALATE_LABELS} with threshold {EMOTION_ESCALATE_THRESHOLD}."
    )
