"""CareCall local Copilot-style chat (Streamlit) — R2 live mic + vision + dialects.

From repo root:
  streamlit run scripts/streamlit_carecall_chat.py
  python scripts/run_local_carecall.py --ui
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import streamlit as st

from src.live_chat import (
    DIALECT_CHOICES,
    RUBRIC_LOCAL,
    SUBDIALECT_CHOICES,
    ensure_llm,
    load_optional_perception,
    run_live_turn,
    save_bytes,
)


st.set_page_config(
    page_title="CareCall Live",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    ss = st.session_state
    ss.setdefault("messages", [])
    ss.setdefault("has_prior_visual", False)
    ss.setdefault("llm_ready", False)
    ss.setdefault("perception_status", None)
    ss.setdefault("pending_image", None)
    ss.setdefault("pending_audio", None)


def _sidebar() -> dict:
    st.sidebar.title("CareCall controls")
    st.sidebar.caption("Local Streamlit loop · mirrors notebook §7 (R2)")

    backend = st.sidebar.selectbox("LLM backend", ["ollama", "transformers", "planner"], index=0)
    model = st.sidebar.text_input(
        "Model",
        value="qwen2.5:7b" if backend != "transformers" else "Qwen/Qwen2.5-7B-Instruct",
    )
    ollama_url = st.sidebar.text_input("Ollama URL", value="http://127.0.0.1:11434")

    if st.sidebar.button("Load LLM", use_container_width=True):
        with st.sidebar.status("Loading LLM…"):
            st.session_state["llm_info"] = ensure_llm(backend, model, ollama_url)
            st.session_state["llm_ready"] = True
        st.sidebar.success("LLM load attempted")

    st.sidebar.divider()
    if st.sidebar.button("Load perception (VAD/ASR/CLIP + optional VLM/TTS/emotion)", use_container_width=True):
        with st.sidebar.status("Loading perception stack…"):
            st.session_state["perception_status"] = load_optional_perception(
                load_tts=True,
                load_vlm=True,
                load_emotion=True,
            )
        st.sidebar.json(st.session_state["perception_status"])

    language = st.sidebar.selectbox("Language", ["te", "en", "auto"], index=0)
    dialect_id = st.sidebar.selectbox(
        "Dialect",
        list(DIALECT_CHOICES.keys()),
        format_func=lambda k: DIALECT_CHOICES[k],
        index=0,
    )
    subdialect_id = st.sidebar.selectbox(
        "Sub-dialect",
        list(SUBDIALECT_CHOICES.keys()),
        format_func=lambda k: SUBDIALECT_CHOICES[k],
        index=0,
    )
    confirm_writes = st.sidebar.checkbox("Confirm create_ticket / escalate", value=False)
    st.sidebar.caption("Turn on Confirm when the agent asks to open a ticket or escalate.")

    with st.sidebar.expander("Rubric map (R1–R8)", expanded=False):
        for rid, text in RUBRIC_LOCAL:
            st.markdown(f"**{rid}** — {text}")

    if st.sidebar.button("Clear chat", use_container_width=True):
        st.session_state["messages"] = []
        st.session_state["has_prior_visual"] = False
        st.session_state["pending_image"] = None
        st.session_state["pending_audio"] = None
        st.rerun()

    return {
        "backend": backend,
        "model": model,
        "ollama_url": ollama_url,
        "language": language,
        "dialect_id": dialect_id,
        "subdialect_id": subdialect_id,
        "confirm_writes": confirm_writes,
    }


def _normalize_messages(messages: list) -> list[dict]:
    """Keep Streamlit chat history as [{role, content}, ...] only."""
    out: list[dict] = []
    for msg in messages or []:
        if not isinstance(msg, dict):
            continue
        role = str(msg.get("role") or "assistant")
        if role not in {"user", "assistant", "system"}:
            role = "assistant"
        content = msg.get("content")
        if content is None:
            content = ""
        elif not isinstance(content, str):
            content = str(content)
        cleaned = {"role": role, "content": content}
        for key in ("audio_path", "image_path", "trace"):
            if key in msg:
                cleaned[key] = msg[key]
        out.append(cleaned)
    return out


def _render_history() -> None:
    st.session_state["messages"] = _normalize_messages(st.session_state.get("messages") or [])
    for msg in st.session_state["messages"]:
        role = msg.get("role", "assistant")
        with st.chat_message(role):
            st.markdown(msg.get("content") or "")
            if msg.get("audio_path") and Path(msg["audio_path"]).exists():
                st.audio(msg["audio_path"])
            if msg.get("image_path") and Path(msg["image_path"]).exists():
                st.image(msg["image_path"], width=280)
            if msg.get("trace"):
                with st.expander("Turn trace (tools / dialect / repairs)", expanded=False):
                    st.json(msg["trace"])


def _collect_media() -> tuple[str | None, str | None]:
    st.subheader("Multimodal inputs (R2)")
    c1, c2 = st.columns(2)
    audio_path = None
    image_path = None

    with c1:
        st.markdown("**Voice** — mic or wav upload")
        audio_file = None
        if hasattr(st, "audio_input"):
            audio_file = st.audio_input("Record with microphone")
        uploaded_wav = st.file_uploader("Or upload wav/mp3", type=["wav", "mp3", "m4a", "ogg"], key="wav_up")
        blob = None
        suffix = ".wav"
        if audio_file is not None:
            blob = audio_file.getvalue()
            suffix = ".wav"
        elif uploaded_wav is not None:
            blob = uploaded_wav.getvalue()
            suffix = Path(uploaded_wav.name).suffix or ".wav"
        if blob:
            audio_path = save_bytes(blob, suffix)
            st.session_state["pending_audio"] = audio_path
            st.audio(blob)

    with c2:
        st.markdown("**Vision** — screenshot upload or camera")
        cam = st.camera_input("Capture screenshot (optional)")
        uploaded_img = st.file_uploader(
            "Or upload error screenshot",
            type=["png", "jpg", "jpeg", "webp"],
            key="img_up",
        )
        sample = ROOT / "data" / "samples" / "payment_error_E402.png"
        use_sample = st.checkbox("Use sample payment_error_E402.png", value=False)
        img_bytes = None
        if cam is not None:
            img_bytes = cam.getvalue()
        elif uploaded_img is not None:
            img_bytes = uploaded_img.getvalue()
        elif use_sample and sample.exists():
            image_path = str(sample)
            st.session_state["pending_image"] = image_path
            st.image(image_path, width=280)
        if img_bytes:
            image_path = save_bytes(img_bytes, ".png")
            st.session_state["pending_image"] = image_path
            st.image(img_bytes, width=280)

    if audio_path is None:
        audio_path = st.session_state.get("pending_audio")
    if image_path is None:
        image_path = st.session_state.get("pending_image")
    return audio_path, image_path


def _handle_turn(text: str | None, cfg: dict, audio_path: str | None, image_path: str | None) -> None:
    if not (text or audio_path or image_path):
        st.warning("Provide text, mic/audio, or an image.")
        return

    user_bits = []
    if text:
        user_bits.append(text)
    if audio_path:
        user_bits.append(f"[audio: {Path(audio_path).name}]")
    if image_path:
        user_bits.append(f"[image: {Path(image_path).name}]")
    st.session_state["messages"] = _normalize_messages(st.session_state.get("messages") or [])
    st.session_state["messages"].append(
        {
            "role": "user",
            "content": " ".join(user_bits) or "[multimodal turn]",
            "audio_path": audio_path,
            "image_path": image_path,
        }
    )

    with st.spinner("CareCall turn (hear → see → act → ground → repair → reply)…"):
        payload = run_live_turn(
            text=text,
            audio_path=audio_path,
            image_path=image_path,
            language=cfg["language"],
            dialect_id=cfg["dialect_id"],
            subdialect_id=cfg["subdialect_id"],
            confirm_writes=cfg["confirm_writes"],
            has_prior_visual=bool(st.session_state.get("has_prior_visual")),
        )

    if image_path:
        st.session_state["has_prior_visual"] = True

    reply = payload.get("reply_text") or "(no reply)"
    dmeta = payload.get("dialect") or {}
    dialect_line = (
        f"_{dmeta.get('common_name') or dmeta.get('dialect_id')} / "
        f"{dmeta.get('subdialect_name') or dmeta.get('subdialect_id')}_"
    )
    emotion = payload.get("emotion") or {}
    tools = [c.get("tool") for c in (payload.get("tool_calls") or [])]
    repairs = payload.get("repairs") or []
    summary = (
        f"{reply}\n\n"
        f"{dialect_line} · emotion `{emotion.get('label')}` "
        f"({emotion.get('score')}) · tools `{tools}` · repairs `{len(repairs)}`"
    )
    trace = {
        "transcript": payload.get("transcript"),
        "language": payload.get("language"),
        "code_mixed": payload.get("code_mixed"),
        "dialect": dmeta,
        "vad": payload.get("vad"),
        "asr_confidence": payload.get("asr_confidence"),
        "emotion": emotion,
        "clip": payload.get("clip"),
        "vlm_description": payload.get("vlm_description"),
        "react": payload.get("react"),
        "tool_calls": payload.get("tool_calls"),
        "repairs": repairs,
        "blocked": payload.get("blocked"),
        "screen": payload.get("screen"),
        "tts": payload.get("tts"),
    }
    st.session_state["messages"].append(
        {
            "role": "assistant",
            "content": summary,
            "audio_path": payload.get("tts_path"),
            "trace": trace,
        }
    )
    st.session_state["pending_audio"] = None
    st.rerun()


def main() -> None:
    _init_state()
    st.title("CareCall · Emotion-Aware Helpdesk")
    st.caption(
        "Local Copilot-style multimodal chat — microphone, screenshot, Telugu dialects "
        "(lexicon + phonetics), tools, rails, emotion escalate (R1–R8)."
    )
    cfg = _sidebar()
    audio_path, image_path = _collect_media()
    st.divider()
    _render_history()

    prompt = st.chat_input("Type in English or Telugu (optional if using mic)…")
    send_media = st.button("Send current mic / image (no new text)", use_container_width=False)
    if prompt:
        _handle_turn(prompt, cfg, audio_path, image_path)
    elif send_media:
        _handle_turn(None, cfg, audio_path, image_path)


if __name__ == "__main__":
    main()
