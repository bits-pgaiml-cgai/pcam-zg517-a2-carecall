from src.config import EMOTION_ESCALATE_LABELS, EMOTION_ESCALATE_THRESHOLD


def should_escalate(emotion_label: str | None, emotion_score: float | None) -> bool:
    if emotion_label is None or emotion_score is None:
        return False
    label = emotion_label.lower().strip()
    return label in EMOTION_ESCALATE_LABELS and emotion_score >= EMOTION_ESCALATE_THRESHOLD


def mock_emotion_from_text(transcript: str) -> dict:
    text = transcript.lower()
    if any(w in text for w in ("angry", "furious", "కోపం", "frustrated")):
        return {"label": "angry", "score": 0.82, "backend": "lexicon_stub"}
    if any(w in text for w in ("worried", "scared", "భయం", "anxious")):
        return {"label": "fearful", "score": 0.71, "backend": "lexicon_stub"}
    if any(w in text for w in ("sad", "upset", "బాధ", "disappointed")):
        return {"label": "sad", "score": 0.68, "backend": "lexicon_stub"}
    return {"label": "neutral", "score": 0.55, "backend": "lexicon_stub"}
