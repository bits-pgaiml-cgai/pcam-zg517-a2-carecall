"""Shared live multimodal chat helpers (Streamlit / CLI) — R2 + dialect stack."""

from __future__ import annotations

import tempfile
from dataclasses import asdict
from pathlib import Path
from typing import Any

from src.lexicon import lexicon_style_block, score_lexicon_cues
from src.phonetics import phonetic_style_block, score_phonetic_cues
from src.pipeline import TurnTrace, run_turn


DIALECT_CHOICES: dict[str, str] = {
    "auto": "Auto-detect from speech/text",
    "coastal_andhra": "Coastal Andhra (Central)",
    "telangana": "Telangana (Northern)",
    "rayalaseema": "Rayalaseema (Southern)",
    "north_andhra": "North Andhra / Kalingandhra (Eastern)",
}

SUBDIALECT_CHOICES: dict[str, str] = {
    "auto": "Auto / default for dialect",
    "guntur": "Guntur",
    "krishna": "Krishna / Vijayawada",
    "godavari": "Godavari",
    "hyderabad": "Hyderabad",
    "warangal": "Warangal",
    "kurnool": "Kurnool",
    "nellore": "Nellore",
    "srikakulam": "Srikakulam / Vizianagaram",
    "visakhapatnam": "Visakhapatnam",
}

RUBRIC_LOCAL: list[tuple[str, str]] = [
    ("R1", "Cascaded hear→see→act→ground→repair→reply via src.pipeline + architecture docs"),
    ("R2", "Streamlit / notebook live mic + screenshot loop (Copilot-style chat)"),
    ("R3", "lookup_order / create_ticket / escalate_to_human with confirm gate"),
    ("R4", "CLIP/VLM grounding + ASR confidence + blur repairs"),
    ("R5", "EN+TE with four dialects, sub-dialects, lexicon + phonetics cues"),
    ("R6", "Input rails, image-borne injection, PII redaction"),
    ("R7", "scripts/run_offline_eval.py metrics + config compare"),
    ("R8", "Emotion escalate + optional TTS/VLM/emotion2vec when VRAM allows"),
]


def save_bytes(data: bytes, suffix: str, prefix: str = "carecall_") -> str:
    path = Path(tempfile.gettempdir()) / f"{prefix}{abs(hash(data)) % 10**10}{suffix}"
    path.write_bytes(data)
    return str(path)


def enrich_dialect_meta(turn: TurnTrace) -> dict[str, Any]:
    meta = dict(
        turn.dialect_meta
        or {
            "dialect_id": turn.dialect_id,
            "common_name": turn.dialect,
            "subdialect_id": turn.subdialect_id,
            "subdialect_name": turn.subdialect,
        }
    )
    text = turn.transcript or ""
    try:
        meta["lexicon_scores"] = score_lexicon_cues(text) or {}
        meta["lexicon_style"] = lexicon_style_block(turn.dialect_id, turn.subdialect_id)
    except Exception as exc:  # noqa: BLE001
        meta["lexicon_error"] = str(exc)
    try:
        meta["phonetic_scores"] = score_phonetic_cues(text) or {}
        meta["phonetics"] = phonetic_style_block(turn.dialect_id, turn.subdialect_id)
    except Exception as exc:  # noqa: BLE001
        meta["phonetics_error"] = str(exc)
    return meta


def normalize_chat_messages(history: list | None) -> list[dict[str, str]]:
    """Normalize Gradio/Streamlit chat history to [{role, content}, ...]."""
    history = history or []
    out: list[dict[str, str]] = []
    for item in history:
        if isinstance(item, dict) and item.get("role") is not None:
            content = item.get("content")
            if isinstance(content, list):
                parts: list[str] = []
                for part in content:
                    if isinstance(part, dict):
                        parts.append(str(part.get("text") or part.get("content") or ""))
                    else:
                        parts.append(str(part))
                content = " ".join(p for p in parts if p).strip()
            elif content is None:
                content = ""
            else:
                content = str(content)
            out.append({"role": str(item.get("role")), "content": content})
        elif isinstance(item, (list, tuple)) and len(item) >= 2:
            user_text, assistant_text = item[0], item[1]
            if user_text is not None and str(user_text).strip() != "":
                out.append({"role": "user", "content": str(user_text)})
            if assistant_text is not None and str(assistant_text).strip() != "":
                out.append({"role": "assistant", "content": str(assistant_text)})
    return out


def run_live_turn(
    *,
    text: str | None = None,
    audio_path: str | None = None,
    image_path: str | None = None,
    language: str | None = "te",
    dialect_id: str = "auto",
    subdialect_id: str = "auto",
    confirm_writes: bool = False,
    has_prior_visual: bool = False,
) -> dict[str, Any]:
    typed = (text or "").strip() or None
    lang_pref = None if language in (None, "", "auto", "en+te", "te+en", "code_mix") else language

    turn = run_turn(
        transcript=typed,
        audio_path=audio_path,
        image_path=image_path,
        language=lang_pref,
        dialect_id=None if dialect_id in (None, "", "auto") else dialect_id,
        subdialect_id=None if subdialect_id in (None, "", "auto") else subdialect_id,
        vlm_description=None,
        confirm_writes=confirm_writes,
        has_prior_visual=has_prior_visual,
    )
    dmeta = enrich_dialect_meta(turn)
    payload = asdict(turn)
    payload["dialect"] = dmeta
    payload["dialect_meta"] = dmeta

    try:
        from src.perception import synthesize_tts

        gist = turn.spoken_gist or turn.reply_text or ""
        if gist:
            wav = Path(tempfile.gettempdir()) / f"carecall_tts_{abs(hash(gist)) % 10**8}.wav"
            tts = synthesize_tts(gist, language=turn.language or "te", out_path=str(wav))
            payload["tts"] = tts
            ap = (tts or {}).get("audio_path")
            if ap and Path(ap).exists() and (tts or {}).get("backend") == "mms-tts":
                payload["tts_path"] = ap
            else:
                payload["tts_path"] = _gtts_fallback(gist, turn.language or "te")
        else:
            payload["tts_path"] = None
    except Exception as exc:  # noqa: BLE001
        payload["tts_error"] = str(exc)
        payload["tts_path"] = _gtts_fallback(turn.spoken_gist or turn.reply_text or "", turn.language or "te")

    return payload


def _gtts_fallback(text: str, language: str) -> str | None:
    text = (text or "").strip()
    if not text:
        return None
    try:
        from gtts import gTTS

        out = Path(tempfile.gettempdir()) / f"carecall_gtts_{abs(hash(text)) % 10**8}.mp3"
        gTTS(text=text, lang="te" if str(language).startswith("te") else "en").save(str(out))
        return str(out)
    except Exception:
        return None


def ensure_llm(backend: str, model: str, ollama_url: str) -> dict[str, Any]:
    from src import config as cfg
    from src.llm_core import load_llm, llm_status, set_llm_backend

    if backend == "planner":
        return {"ok": False, "fallback": "planner", "status": llm_status()}
    set_llm_backend(backend)
    cfg.LLM_BACKEND = backend
    if backend == "ollama":
        cfg.OLLAMA_MODEL = model
        cfg.OLLAMA_BASE_URL = ollama_url
        status = load_llm(backend="ollama", ollama_base_url=ollama_url, ollama_model=model)
    else:
        status = load_llm(backend="transformers", model_id=model or None, load_in_4bit=True)
    return {"load": status, "status": llm_status()}


def load_optional_perception(
    *,
    load_tts: bool = True,
    load_vlm: bool = True,
    load_emotion: bool = True,
) -> dict[str, Any]:
    from src.emotion import load_emotion_model
    from src.perception import free_vram_gb, load_optional_heavy, load_perception_models, perception_status

    out: dict[str, Any] = {"free_vram_gb": free_vram_gb()}
    bundle = load_perception_models(
        device="cuda",
        load_asr=True,
        load_vad=True,
        load_clip=True,
        load_tts=False,
        load_vlm=False,
    )
    out["base"] = perception_status()
    out["optional"] = load_optional_heavy(
        load_vlm=load_vlm, load_tts=load_tts, vlm_min_gb=4.8
    )
    if load_emotion:
        out["emotion"] = load_emotion_model(min_free_vram_gb=0.8)
    else:
        out["emotion"] = {"ok": False, "skipped": True}
    out["free_vram_gb_after"] = free_vram_gb()
    out["bundle"] = perception_status()
    out["loaded_keys"] = list((bundle.models or {}).keys())
    return out
