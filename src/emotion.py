from src.config import EMOTION_ESCALATE_LABELS, EMOTION_ESCALATE_THRESHOLD, MODEL_PLAN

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
        "Colab: pip install funasr; "
        "load emotion2vec_plus_base with hub='hf' (avoid slow ModelScope) "
        f"and map labels to {EMOTION_ESCALATE_LABELS} with threshold {EMOTION_ESCALATE_THRESHOLD}."
    )


def register_emotion_model(model) -> dict:
    """Attach a preloaded FunASR/emotion2vec model from a notebook HEAVY dict."""
    global _EMOTION_MODEL
    _EMOTION_MODEL = model
    return {"ok": model is not None, "backend": "registered"}


def load_emotion_model(*, min_free_vram_gb: float | None = 0.8) -> dict:
    """Best-effort emotion2vec load; returns status dict."""
    global _EMOTION_MODEL
    if min_free_vram_gb is not None:
        try:
            import torch

            if torch.cuda.is_available():
                free, _ = torch.cuda.mem_get_info()
                free_gb = free / float(1024**3)
                if free_gb < min_free_vram_gb:
                    return {
                        "ok": False,
                        "error": f"VRAM gate: need>={min_free_vram_gb}GB free, have {free_gb:.2f}",
                        "fallback": "lexicon_stub",
                    }
        except Exception:  # noqa: BLE001
            pass
    try:
        from funasr import AutoModel

        model_id = MODEL_PLAN.get("emotion", "emotion2vec_plus_base")
        try:
            _EMOTION_MODEL = AutoModel(
                model=model_id,
                hub="hf",
                disable_update=True,
            )
            return {"ok": True, "backend": f"{model_id}@hf"}
        except Exception as hf_exc:  # noqa: BLE001
            _EMOTION_MODEL = AutoModel(
                model="iic/emotion2vec_plus_base",
                hub="ms",
                disable_update=True,
            )
            return {
                "ok": True,
                "backend": "iic/emotion2vec_plus_base@ms",
                "hf_error": str(hf_exc)[:240],
            }
    except Exception as exc:  # noqa: BLE001
        _EMOTION_MODEL = None
        return {"ok": False, "error": str(exc), "fallback": "lexicon_stub"}


def infer_emotion(audio_path: str | None = None, transcript: str | None = None) -> dict:
    if _EMOTION_MODEL is not None and audio_path:
        try:
            res = _EMOTION_MODEL.generate(
                audio_path, granularity="utterance", extract_embedding=False
            )
            label = "neutral"
            score = 0.55
            if isinstance(res, list) and res and isinstance(res[0], dict):
                item = res[0]
                labels = item.get("labels") or []
                scores = item.get("scores") or []
                if labels and scores:
                    best_i = int(max(range(len(scores)), key=lambda i: scores[i]))
                    label = str(labels[best_i]).split("/")[0].strip().lower()
                    score = round(float(scores[best_i]), 3)
                else:
                    label = str(
                        item.get("text") or item.get("label") or "neutral"
                    ).split("/")[0].strip().lower()
                    score = float(item.get("score") or 0.6)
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
