from src.config import EMOTION_ESCALATE_LABELS, EMOTION_ESCALATE_THRESHOLD

_EMOTION_MODEL = None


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


def load_emotion_model() -> dict:
    """Best-effort emotion2vec load; returns status dict."""
    global _EMOTION_MODEL
    try:
        from funasr import AutoModel

        _EMOTION_MODEL = AutoModel(model="iic/emotion2vec_plus_base")
        return {"ok": True, "backend": "emotion2vec_plus_base"}
    except Exception as exc:  # noqa: BLE001
        _EMOTION_MODEL = None
        return {"ok": False, "error": str(exc), "fallback": "lexicon_stub"}


def infer_emotion(audio_path: str | None = None, transcript: str | None = None) -> dict:
    if _EMOTION_MODEL is not None and audio_path:
        try:
            res = _EMOTION_MODEL.generate(audio_path, granularity="utterance")
            # FunASR emotion2vec returns scores; map coarsely
            label = "neutral"
            score = 0.55
            if isinstance(res, list) and res:
                item = res[0]
                if isinstance(item, dict):
                    label = str(item.get("text") or item.get("label") or "neutral").lower()
                    score = float(item.get("score") or 0.6)
            # normalize common names
            if "ang" in label:
                label = "angry"
            elif "sad" in label:
                label = "sad"
            elif "fear" in label:
                label = "fearful"
            return {"label": label, "score": score, "backend": "emotion2vec"}
        except Exception as exc:  # noqa: BLE001
            out = mock_emotion_from_text(transcript or "")
            out["emotion2vec_error"] = str(exc)
            return out
    return mock_emotion_from_text(transcript or "")
