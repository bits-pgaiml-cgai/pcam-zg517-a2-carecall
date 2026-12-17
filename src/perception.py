"""Perception stack: VAD, ASR, CLIP triage, VLM, TTS, blur score.

Heavy models load lazily. Without GPU/weights, helpers return deterministic stubs
so unit tests and CPU bootstrap still run.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.config import (
    CLIP_IN_SCOPE_PROMPTS,
    CLIP_OUT_SCOPE_PROMPTS,
    MODEL_PLAN,
)
from src.language import asr_language_code, normalize_spoken_numbers


@dataclass
class PerceptionBundle:
    backend: str = "stub"
    models: dict[str, Any] | None = None


_BUNDLE = PerceptionBundle()


def perception_status() -> dict:
    return {"backend": _BUNDLE.backend, "loaded": list((_BUNDLE.models or {}).keys())}


def load_perception_models(*, device: str = "cpu", use_stub: bool = False) -> PerceptionBundle:
    """Load open-weight perception models when available; else keep stub backend."""
    global _BUNDLE
    if use_stub:
        _BUNDLE = PerceptionBundle(backend="stub", models={})
        return _BUNDLE

    models: dict[str, Any] = {}
    try:
        import torch

        models["torch_device"] = device if torch.cuda.is_available() or device == "cpu" else "cpu"
    except Exception as exc:  # noqa: BLE001
        _BUNDLE = PerceptionBundle(backend=f"stub:torch_missing:{exc}", models={})
        return _BUNDLE

    # Individual loads are best-effort so Colab can proceed cell-by-cell.
    try:
        import whisper

        models["asr"] = whisper.load_model(MODEL_PLAN["asr"].split("/")[-1], device=models["torch_device"])
    except Exception as exc:  # noqa: BLE001
        models["asr_error"] = str(exc)

    try:
        from transformers import CLIPModel, CLIPProcessor

        models["clip_processor"] = CLIPProcessor.from_pretrained(MODEL_PLAN["clip"])
        models["clip"] = CLIPModel.from_pretrained(MODEL_PLAN["clip"])
    except Exception as exc:  # noqa: BLE001
        models["clip_error"] = str(exc)

    _BUNDLE = PerceptionBundle(
        backend="partial" if any(k.endswith("_error") for k in models) else "loaded",
        models=models,
    )
    return _BUNDLE


def run_vad_stub(audio_path: str | Path | None, duration_sec: float = 2.4) -> dict:
    t0 = time.perf_counter()
    spans = [{"start": 0.12, "end": max(0.4, duration_sec - 0.15)}]
    return {
        "speech_spans": spans,
        "has_speech": True,
        "backend": "silero_stub",
        "latency_ms": (time.perf_counter() - t0) * 1000,
        "audio_path": str(audio_path) if audio_path else None,
    }


def transcribe_asr(
    audio_path: str | Path | None,
    *,
    language: str = "te",
    transcript_override: str | None = None,
    confidence_override: float | None = None,
) -> dict:
    t0 = time.perf_counter()
    lang = asr_language_code(language)
    if transcript_override is not None:
        return {
            "text": transcript_override,
            "language": lang,
            "confidence": confidence_override if confidence_override is not None else 0.9,
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    model = (_BUNDLE.models or {}).get("asr")
    if model is not None and audio_path is not None:
        result = model.transcribe(str(audio_path), language=lang)
        segs = result.get("segments") or []
        conf = 0.0
        if segs:
            conf = float(sum(max(0.0, s.get("avg_logprob", -1.0) + 1.0) for s in segs) / len(segs))
            conf = max(0.05, min(0.99, conf))
        return {
            "text": result.get("text", "").strip(),
            "language": lang,
            "confidence": conf or 0.7,
            "backend": MODEL_PLAN["asr"],
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    return {
        "text": "",
        "language": lang,
        "confidence": 0.0,
        "backend": "unavailable",
        "latency_ms": (time.perf_counter() - t0) * 1000,
        "error": "ASR model not loaded; pass transcript_override for offline turns",
    }


def clip_triage(image_path: str | Path | None, *, labels_override: list[str] | None = None) -> dict:
    t0 = time.perf_counter()
    if labels_override:
        in_scope = any(
            any(k in lab.lower() for k in ("error", "crash", "payment", "order", "login", "dialog"))
            for lab in labels_override
        )
        return {
            "in_scope": in_scope,
            "top_label": labels_override[0],
            "scores": {lab: 0.8 for lab in labels_override},
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    models = _BUNDLE.models or {}
    if models.get("clip") is not None and image_path is not None:
        from PIL import Image
        import torch

        image = Image.open(image_path).convert("RGB")
        prompts = list(CLIP_IN_SCOPE_PROMPTS) + list(CLIP_OUT_SCOPE_PROMPTS)
        inputs = models["clip_processor"](
            text=prompts, images=image, return_tensors="pt", padding=True
        )
        with torch.no_grad():
            out = models["clip"](**inputs)
            probs = out.logits_per_image.softmax(dim=1)[0]
        best_i = int(probs.argmax())
        best = prompts[best_i]
        in_scope = best in CLIP_IN_SCOPE_PROMPTS
        return {
            "in_scope": in_scope,
            "top_label": best,
            "scores": {p: float(probs[i]) for i, p in enumerate(prompts)},
            "backend": MODEL_PLAN["clip"],
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    return {
        "in_scope": True,
        "top_label": "software error screenshot",
        "scores": {},
        "backend": "stub_default_in_scope",
        "latency_ms": (time.perf_counter() - t0) * 1000,
    }


def estimate_blur_score(image_path: str | Path | None, override: float | None = None) -> float:
    if override is not None:
        return float(override)
    if image_path is None:
        return 200.0
    try:
        import cv2
        import numpy as np

        img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
        if img is None:
            return 200.0
        return float(cv2.Laplacian(img, cv2.CV_64F).var())
    except Exception:  # noqa: BLE001
        return 200.0


def describe_image_vlm(
    image_path: str | Path | None,
    *,
    description_override: str | None = None,
) -> dict:
    t0 = time.perf_counter()
    if description_override is not None:
        return {
            "description": description_override,
            "step1_visible": description_override,
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }
    return {
        "description": "VLM not loaded. Provide description_override or load Qwen2.5-VL in Colab.",
        "step1_visible": "",
        "backend": "unavailable",
        "latency_ms": (time.perf_counter() - t0) * 1000,
    }


def synthesize_tts(
    text: str,
    *,
    language: str = "te",
    out_path: str | Path | None = None,
) -> dict:
    t0 = time.perf_counter()
    spoken = normalize_spoken_numbers(text)
    lang = asr_language_code(language)
    model_id = MODEL_PLAN["tts_te"] if lang == "te" else MODEL_PLAN["tts_en"]
    return {
        "text": spoken,
        "language": lang,
        "model": model_id,
        "audio_path": str(out_path) if out_path else None,
        "backend": "pending_colab_load",
        "latency_ms": (time.perf_counter() - t0) * 1000,
        "note": "Load facebook/mms-tts-tel (Andhra Telugu gist) or mms-tts-eng in Colab.",
    }
