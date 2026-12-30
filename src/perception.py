"""Perception stack aligned with Taxila labs:

- Silero VAD  (11_02_Silero_VAD_Demo)
- Whisper     (11_03_Whisper_Record_and_Transcribe)
- CLIP triage (11_04_CLIP_Meera_Triage_Demo) — ST or transformers
- VLM describe-then-answer (12_01_ELS3 pattern; open-weight Qwen2.5-VL)
- MMS-TTS     (12_01_ELS3 TTS helper pattern)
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

SR = 16000
VAD_THRESHOLD = 0.5

DESCRIBE_THEN_ANSWER_PROMPT = """You are an evidence-first helpdesk vision assistant.
Step 1: List ONLY what is clearly visible in the screenshot (UI text, buttons, error codes, order ids).
Step 2: Answer the user question using ONLY Step 1. If evidence is missing, say what is missing.
Return JSON keys: visible_observations, interpretations, evidence, uncertainties, next_information_needed.
"""


@dataclass
class PerceptionBundle:
    backend: str = "stub"
    models: dict[str, Any] | None = None


_BUNDLE = PerceptionBundle()


def perception_status() -> dict:
    return {"backend": _BUNDLE.backend, "loaded": list((_BUNDLE.models or {}).keys())}


def register_perception_models(models: dict[str, Any] | None, *, backend: str = "notebook") -> PerceptionBundle:
    """Merge notebook HEAVY weights into the module bundle (VAD/ASR/CLIP/VLM/TTS)."""
    global _BUNDLE
    merged: dict[str, Any] = dict(_BUNDLE.models or {})
    for key, value in (models or {}).items():
        if value is None or value is True or value is False:
            continue
        merged[key] = value
        if key == "clip" and hasattr(value, "encode"):
            merged["clip_st"] = value
            merged.setdefault("clip_backend", "sentence_transformers")
    _BUNDLE = PerceptionBundle(backend=backend, models=merged)
    return _BUNDLE


def free_vram_gb() -> float:
    try:
        import torch

        if not torch.cuda.is_available():
            return 0.0
        free, _total = torch.cuda.mem_get_info()
        return float(free) / float(1024**3)
    except Exception:  # noqa: BLE001
        return 0.0


def load_optional_heavy(
    *,
    load_vlm: bool = True,
    load_tts: bool = True,
    vlm_min_gb: float = 4.8,
    tts_min_gb: float = 1.0,
    device: str = "cuda",
) -> dict[str, Any]:
    """Load VLM/TTS only when free VRAM clears the gates (Colab T4 polish)."""
    status: dict[str, Any] = {"free_vram_gb": free_vram_gb(), "loaded": []}
    models = dict(_BUNDLE.models or {})
    torch_device = "cuda" if device == "cuda" else "cpu"
    try:
        import torch

        if not torch.cuda.is_available():
            torch_device = "cpu"
    except Exception:  # noqa: BLE001
        torch_device = "cpu"
    models["torch_device"] = torch_device

    if load_tts and status["free_vram_gb"] >= tts_min_gb:
        try:
            from transformers import AutoTokenizer, VitsModel

            for key, mid in (("tts_te", MODEL_PLAN["tts_te"]), ("tts_en", MODEL_PLAN["tts_en"])):
                if models.get(key) is None:
                    models[key] = VitsModel.from_pretrained(mid)
                    models[f"{key}_tok"] = AutoTokenizer.from_pretrained(mid)
            status["loaded"].append("tts")
        except Exception as exc:  # noqa: BLE001
            status["tts_error"] = str(exc)
    elif load_tts:
        status["tts_skip"] = f"need>={tts_min_gb}GB free, have {status['free_vram_gb']:.2f}"

    status["free_vram_gb"] = free_vram_gb()
    if load_vlm and status["free_vram_gb"] >= vlm_min_gb:
        try:
            from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
            import torch

            mid = MODEL_PLAN["vlm"]
            models["vlm_processor"] = AutoProcessor.from_pretrained(
                mid,
                trust_remote_code=True,
                min_pixels=256 * 28 * 28,
                max_pixels=512 * 28 * 28,
            )
            kwargs: dict[str, Any] = {"trust_remote_code": True, "device_map": "auto"}
            if torch.cuda.is_available():
                try:
                    from transformers import BitsAndBytesConfig

                    kwargs["quantization_config"] = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_compute_dtype=torch.float16,
                    )
                except Exception:
                    kwargs["torch_dtype"] = torch.float16
            models["vlm"] = Qwen2_5_VLForConditionalGeneration.from_pretrained(mid, **kwargs)
            status["loaded"].append("vlm")
        except Exception as exc:  # noqa: BLE001
            status["vlm_error"] = str(exc)
    elif load_vlm:
        status["vlm_skip"] = f"need>={vlm_min_gb}GB free, have {status['free_vram_gb']:.2f}"

    register_perception_models(models, backend="optional_heavy")
    status["free_vram_gb_after"] = free_vram_gb()
    status["bundle"] = perception_status()
    return status


def load_perception_models(
    *,
    device: str = "cpu",
    use_stub: bool = False,
    load_asr: bool = True,
    load_vad: bool = True,
    load_clip: bool = True,
    load_tts: bool = False,
    load_vlm: bool = False,
) -> PerceptionBundle:
    """Best-effort lab-style loads. Skip heavy pieces with flags on CPU."""
    global _BUNDLE
    if use_stub:
        _BUNDLE = PerceptionBundle(backend="stub", models={})
        return _BUNDLE

    models: dict[str, Any] = {}
    try:
        import torch

        models["torch_device"] = "cuda" if (device == "cuda" and torch.cuda.is_available()) else "cpu"
    except Exception as exc:  # noqa: BLE001
        _BUNDLE = PerceptionBundle(backend=f"stub:torch_missing:{exc}", models={})
        return _BUNDLE

    if load_vad:
        try:
            from silero_vad import load_silero_vad

            models["vad"] = load_silero_vad()
        except Exception as exc:  # noqa: BLE001
            models["vad_error"] = str(exc)

    if load_asr:
        try:
            import whisper

            size = MODEL_PLAN["asr"].split("/")[-1].replace("whisper-", "")
            if size not in {"tiny", "base", "small", "medium", "large", "large-v2", "large-v3", "turbo"}:
                size = "small"
            models["asr"] = whisper.load_model(size, device=models["torch_device"])
            models["asr_size"] = size
        except Exception as exc:  # noqa: BLE001
            models["asr_error"] = str(exc)

    if load_clip:
        try:
            from transformers import CLIPModel, CLIPProcessor
            import torch

            device = "cuda" if torch.cuda.is_available() else "cpu"
            models["clip_processor"] = CLIPProcessor.from_pretrained(MODEL_PLAN["clip"])
            models["clip"] = CLIPModel.from_pretrained(MODEL_PLAN["clip"]).to(device).eval()
            models["clip_backend"] = "transformers"
        except Exception:
            try:
                import clip as openai_clip
                import torch

                device = "cuda" if torch.cuda.is_available() else "cpu"
                model, preprocess = openai_clip.load("ViT-B/32", device=device)
                models["clip_openai"] = model
                models["clip_preprocess"] = preprocess
                models["clip_tokenize"] = openai_clip.tokenize
                models["clip_backend"] = "openai_clip"
            except Exception:
                try:
                    from sentence_transformers import SentenceTransformer

                    models["clip_st"] = SentenceTransformer("clip-ViT-B-32")
                    models["clip_backend"] = "sentence_transformers"
                except Exception as exc:  # noqa: BLE001
                    models["clip_error"] = str(exc)

    if load_tts:
        try:
            from transformers import AutoTokenizer, VitsModel
            import torch

            device = "cuda" if torch.cuda.is_available() else "cpu"
            for key, mid in (("tts_te", MODEL_PLAN["tts_te"]), ("tts_en", MODEL_PLAN["tts_en"])):
                models[key] = VitsModel.from_pretrained(mid).to(device).eval()
                models[f"{key}_tok"] = AutoTokenizer.from_pretrained(mid)
        except Exception as exc:  # noqa: BLE001
            models["tts_error"] = str(exc)

    if load_vlm:
        try:
            from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
            import torch

            mid = MODEL_PLAN["vlm"]
            models["vlm_processor"] = AutoProcessor.from_pretrained(
                mid,
                trust_remote_code=True,
                min_pixels=256 * 28 * 28,
                max_pixels=512 * 28 * 28,
            )
            kwargs: dict[str, Any] = {"trust_remote_code": True, "device_map": "auto"}
            if torch.cuda.is_available():
                try:
                    from transformers import BitsAndBytesConfig

                    kwargs["quantization_config"] = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_compute_dtype=torch.float16,
                    )
                except Exception:
                    kwargs["torch_dtype"] = torch.float16
            models["vlm"] = Qwen2_5_VLForConditionalGeneration.from_pretrained(mid, **kwargs)
        except Exception as exc:  # noqa: BLE001
            models["vlm_error"] = str(exc)

    _BUNDLE = PerceptionBundle(
        backend="partial" if any(k.endswith("_error") for k in models) else "loaded",
        models=models,
    )
    return _BUNDLE


def run_vad(audio_path: str | Path | None, duration_sec: float = 2.4) -> dict:
    """Silero VAD timestamps (Taxila 11_02). Falls back to stub."""
    t0 = time.perf_counter()
    model = (_BUNDLE.models or {}).get("vad")
    if model is not None and audio_path is not None:
        try:
            from silero_vad import get_speech_timestamps

            wav = _load_mono_16k(audio_path)
            spans = get_speech_timestamps(
                wav, model, threshold=VAD_THRESHOLD, sampling_rate=SR, return_seconds=True
            )
            return {
                "speech_spans": spans,
                "has_speech": bool(spans),
                "backend": "silero_vad",
                "latency_ms": (time.perf_counter() - t0) * 1000,
                "audio_path": str(audio_path),
            }
        except Exception as exc:  # noqa: BLE001
            out = run_vad_stub(audio_path, duration_sec)
            out["error"] = str(exc)
            return out
    return run_vad_stub(audio_path, duration_sec)


def _load_mono_16k(audio_path: str | Path):
    import numpy as np
    import torch

    try:
        import torchaudio

        wav, sr = torchaudio.load(str(audio_path))
        if wav.shape[0] > 1:
            wav = wav.mean(dim=0, keepdim=True)
        if sr != SR:
            wav = torchaudio.functional.resample(wav, sr, SR)
        return wav.squeeze(0)
    except Exception:
        pass
    try:
        import soundfile as sf

        data, sr = sf.read(str(audio_path), always_2d=True)
        mono = data.mean(axis=1).astype(np.float32)
        if sr != SR:
            import librosa

            mono = librosa.resample(mono, orig_sr=sr, target_sr=SR)
        return torch.from_numpy(mono)
    except Exception:
        pass
    try:
        import librosa

        mono, _ = librosa.load(str(audio_path), sr=SR, mono=True)
        return torch.from_numpy(np.asarray(mono, dtype=np.float32))
    except Exception:
        import whisper

        mono = whisper.load_audio(str(audio_path))
        return torch.from_numpy(np.asarray(mono, dtype=np.float32))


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


def detect_asr_language(audio_path: str | Path) -> dict:
    """Whisper language ID (Taxila 11_03 detect_language cell)."""
    model = (_BUNDLE.models or {}).get("asr")
    if model is None:
        return {"language": None, "probs": {}, "backend": "unavailable"}
    import whisper

    audio = whisper.load_audio(str(audio_path))
    clip = whisper.pad_or_trim(audio)
    mel = whisper.log_mel_spectrogram(clip, n_mels=model.dims.n_mels).to(model.device)
    _, probs = model.detect_language(mel)
    top = sorted(probs.items(), key=lambda x: -x[1])[:3]
    return {
        "language": top[0][0] if top else None,
        "probs": {k: float(v) for k, v in top},
        "backend": "whisper_detect_language",
    }


def transcribe_asr(
    audio_path: str | Path | None,
    *,
    language: str = "te",
    transcript_override: str | None = None,
    confidence_override: float | None = None,
    auto_detect_language: bool = False,
) -> dict:
    """Whisper transcribe (Taxila 11_03). language=te|en|None."""
    t0 = time.perf_counter()
    lang = None if auto_detect_language else asr_language_code(language)
    if transcript_override is not None:
        return {
            "text": transcript_override,
            "language": lang or asr_language_code(language),
            "confidence": confidence_override if confidence_override is not None else 0.9,
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    model = (_BUNDLE.models or {}).get("asr")
    if model is not None and audio_path is not None:
        kwargs = {"task": "transcribe"}
        if lang:
            kwargs["language"] = lang
        result = model.transcribe(str(audio_path), **kwargs)
        segs = result.get("segments") or []
        conf = 0.0
        if segs:
            conf = float(
                sum(max(0.0, s.get("avg_logprob", -1.0) + 1.0) for s in segs) / len(segs)
            )
            conf = max(0.05, min(0.99, conf))
        return {
            "text": result.get("text", "").strip(),
            "language": result.get("language") or lang or "te",
            "confidence": conf or 0.7,
            "backend": f"whisper-{(_BUNDLE.models or {}).get('asr_size', 'small')}",
            "latency_ms": (time.perf_counter() - t0) * 1000,
            "segments": [
                {"start": s.get("start"), "end": s.get("end"), "text": s.get("text")}
                for s in segs[:20]
            ],
        }

    return {
        "text": "",
        "language": lang or "te",
        "confidence": 0.0,
        "backend": "unavailable",
        "latency_ms": (time.perf_counter() - t0) * 1000,
        "error": "ASR model not loaded; pass transcript_override for offline turns",
    }


def clip_triage(image_path: str | Path | None, *, labels_override: list[str] | None = None) -> dict:
    """CLIP zero-shot triage (Taxila 11_04 Meera pattern): softmax over labels + gap."""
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
            "prob": 0.8,
            "gap": 0.2,
            "action": "route_to_vlm" if in_scope else "out_of_scope",
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    models = _BUNDLE.models or {}
    prompts = list(CLIP_IN_SCOPE_PROMPTS) + list(CLIP_OUT_SCOPE_PROMPTS)

    if models.get("clip_st") is not None and image_path is not None:
        from PIL import Image
        from sentence_transformers import util

        img_vec = models["clip_st"].encode(Image.open(image_path))
        txt_vecs = models["clip_st"].encode(prompts)
        scores = util.cos_sim(img_vec, txt_vecs)[0]
        probs = (scores * 100).softmax(dim=0)
        best_i = int(probs.argmax())
        ordered = sorted(enumerate(probs.tolist()), key=lambda x: -x[1])
        gap = float(ordered[0][1] - ordered[1][1]) if len(ordered) > 1 else 1.0
        best = prompts[best_i]
        in_scope = best in CLIP_IN_SCOPE_PROMPTS
        action = "ask_retake" if gap < 0.05 else ("route_to_vlm" if in_scope else "out_of_scope")
        return {
            "in_scope": in_scope,
            "top_label": best,
            "scores": {p: float(probs[i]) for i, p in enumerate(prompts)},
            "prob": float(probs[best_i]),
            "gap": gap,
            "action": action,
            "backend": "sentence_transformers/clip-ViT-B-32",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    if models.get("clip") is not None and image_path is not None:
        from PIL import Image
        import torch

        image = Image.open(image_path).convert("RGB")
        device = next(models["clip"].parameters()).device
        inputs = models["clip_processor"](
            text=prompts, images=image, return_tensors="pt", padding=True
        )
        inputs = {k: v.to(device) for k, v in inputs.items()}
        with torch.no_grad():
            out = models["clip"](**inputs)
            probs = out.logits_per_image.softmax(dim=1)[0]
        best_i = int(probs.argmax())
        ordered = sorted(enumerate(probs.tolist()), key=lambda x: -x[1])
        gap = float(ordered[0][1] - ordered[1][1]) if len(ordered) > 1 else 1.0
        best = prompts[best_i]
        in_scope = best in CLIP_IN_SCOPE_PROMPTS
        return {
            "in_scope": in_scope,
            "top_label": best,
            "scores": {p: float(probs[i]) for i, p in enumerate(prompts)},
            "prob": float(probs[best_i]),
            "gap": gap,
            "action": "route_to_vlm" if in_scope else "out_of_scope",
            "backend": MODEL_PLAN["clip"],
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    if models.get("clip_openai") is not None and image_path is not None:
        from PIL import Image
        import torch

        model = models["clip_openai"]
        preprocess = models["clip_preprocess"]
        tokenize = models["clip_tokenize"]
        device = next(model.parameters()).device
        image = preprocess(Image.open(image_path).convert("RGB")).unsqueeze(0).to(device)
        text = tokenize(prompts).to(device)
        with torch.no_grad():
            logits_per_image, _ = model(image, text)
            probs = logits_per_image.softmax(dim=-1)[0]
        best_i = int(probs.argmax())
        ordered = sorted(enumerate(probs.tolist()), key=lambda x: -x[1])
        gap = float(ordered[0][1] - ordered[1][1]) if len(ordered) > 1 else 1.0
        best = prompts[best_i]
        in_scope = best in CLIP_IN_SCOPE_PROMPTS
        return {
            "in_scope": in_scope,
            "top_label": best,
            "scores": {p: float(probs[i]) for i, p in enumerate(prompts)},
            "prob": float(probs[best_i]),
            "gap": gap,
            "action": "route_to_vlm" if in_scope else "out_of_scope",
            "backend": "openai-clip/ViT-B-32",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    return {
        "in_scope": True,
        "top_label": "software error screenshot",
        "scores": {},
        "prob": 0.5,
        "gap": 0.0,
        "action": "route_to_vlm",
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
    question: str = "What error is shown and which order id if any?",
) -> dict:
    """ELS3-style describe-then-answer; open-weight VLM when loaded."""
    t0 = time.perf_counter()
    if description_override is not None:
        return {
            "description": description_override,
            "step1_visible": description_override,
            "evidence": [{"type": "vlm_span", "text": description_override[:120]}],
            "backend": "override",
            "latency_ms": (time.perf_counter() - t0) * 1000,
        }

    models = _BUNDLE.models or {}
    if models.get("vlm") is not None and image_path is not None:
        try:
            from PIL import Image

            processor = models["vlm_processor"]
            model = models["vlm"]
            image = Image.open(image_path).convert("RGB")
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image"},
                        {"type": "text", "text": DESCRIBE_THEN_ANSWER_PROMPT + f"\nQuestion: {question}"},
                    ],
                }
            ]
            text = processor.apply_chat_template(messages, add_generation_prompt=True)
            inputs = processor(text=[text], images=[image], return_tensors="pt")
            inputs = {k: v.to(model.device) for k, v in inputs.items()}
            in_len = inputs["input_ids"].shape[1]
            out_ids = model.generate(**inputs, max_new_tokens=256)
            decoded = processor.batch_decode(
                out_ids[:, in_len:], skip_special_tokens=True
            )[0].strip()
            return {
                "description": decoded,
                "step1_visible": decoded,
                "evidence": [{"type": "vlm_span", "text": decoded[:160]}],
                "backend": MODEL_PLAN["vlm"],
                "latency_ms": (time.perf_counter() - t0) * 1000,
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "description": f"VLM error: {exc}",
                "step1_visible": "",
                "backend": "vlm_error",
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
    """MMS-TTS (ELS3 pattern). Writes wav when models loaded."""
    t0 = time.perf_counter()
    spoken = normalize_spoken_numbers(text)
    lang = asr_language_code(language)
    key = "tts_te" if lang == "te" else "tts_en"
    model_id = MODEL_PLAN["tts_te"] if lang == "te" else MODEL_PLAN["tts_en"]
    models = _BUNDLE.models or {}
    if models.get(key) is not None:
        try:
            import torch
            import scipy.io.wavfile as wavfile

            tok = models[f"{key}_tok"]
            model = models[key]
            inputs = tok(spoken, return_tensors="pt")
            device = next(model.parameters()).device
            inputs = {k: v.to(device) for k, v in inputs.items()}
            with torch.no_grad():
                wave = model(**inputs).waveform[0].detach().cpu().numpy()
            path = Path(out_path) if out_path else Path("tts_out.wav")
            path.parent.mkdir(parents=True, exist_ok=True)
            wavfile.write(str(path), rate=model.config.sampling_rate, data=wave)
            return {
                "text": spoken,
                "language": lang,
                "model": model_id,
                "audio_path": str(path),
                "backend": "mms-tts",
                "latency_ms": (time.perf_counter() - t0) * 1000,
            }
        except Exception as exc:  # noqa: BLE001
            return {
                "text": spoken,
                "language": lang,
                "model": model_id,
                "backend": f"tts_error:{exc}",
                "latency_ms": (time.perf_counter() - t0) * 1000,
            }

    return {
        "text": spoken,
        "language": lang,
        "model": model_id,
        "audio_path": str(out_path) if out_path else None,
        "backend": "pending_colab_load",
        "latency_ms": (time.perf_counter() - t0) * 1000,
        "note": "Load facebook/mms-tts-tel or mms-tts-eng via load_perception_models(load_tts=True).",
    }
