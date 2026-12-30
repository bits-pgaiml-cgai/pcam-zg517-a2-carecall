"""CareCall local Copilot-style chat (Streamlit) — simple Ask-anything UI.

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


st.set_page_config(page_title="CareCall", layout="centered", initial_sidebar_state="collapsed")


def _init_state() -> None:
    ss = st.session_state
    ss.setdefault("messages", [])
    ss.setdefault("has_prior_visual", False)
    ss.setdefault("pending_image", None)
    ss.setdefault("pending_audio", None)
    ss.setdefault("last_upload_id", None)


def _normalize_messages(messages: list) -> list[dict]:
    out: list[dict] = []
    for msg in messages or []:
        if not isinstance(msg, dict):
            continue
        role = str(msg.get("role") or "assistant")
        if role not in {"user", "assistant", "system"}:
            role = "assistant"
        content = msg.get("content")
        cleaned = {
            "role": role,
            "content": "" if content is None else str(content),
        }
        for key in ("audio_path", "image_path", "trace"):
            if key in msg:
                cleaned[key] = msg[key]
        out.append(cleaned)
    return out


def _sidebar() -> dict:
    with st.sidebar:
        st.caption("CareCall · local")
        backend = st.selectbox("LLM", ["ollama", "transformers", "planner"], index=0)
        model = st.text_input(
            "Model",
            value="qwen2.5:7b" if backend != "transformers" else "Qwen/Qwen2.5-7B-Instruct",
        )
        ollama_url = st.text_input("Ollama URL", value="http://127.0.0.1:11434")
        if st.button("Load LLM", use_container_width=True):
            st.session_state["llm_info"] = ensure_llm(backend, model, ollama_url)
            st.success("LLM load attempted")
        if st.button("Load perception", use_container_width=True):
            st.session_state["perception_status"] = load_optional_perception()
            st.json(st.session_state["perception_status"])

        language = st.selectbox(
            "Language",
            ["en+te", "auto", "te", "en"],
            index=0,
            help="en+te = English + Telugu together (code-mix)",
        )
        dialect_id = st.selectbox(
            "Dialect",
            list(DIALECT_CHOICES.keys()),
            format_func=lambda k: DIALECT_CHOICES[k],
        )
        subdialect_id = st.selectbox(
            "Sub-dialect",
            list(SUBDIALECT_CHOICES.keys()),
            format_func=lambda k: SUBDIALECT_CHOICES[k],
        )
        confirm_writes = st.checkbox("Confirm ticket / escalate", value=False)

        with st.expander("Rubric R1–R8"):
            for rid, text in RUBRIC_LOCAL:
                st.markdown(f"**{rid}** — {text}")

        if st.button("Clear chat", use_container_width=True):
            st.session_state["messages"] = []
            st.session_state["has_prior_visual"] = False
            st.session_state["pending_image"] = None
            st.session_state["pending_audio"] = None
            st.session_state["last_upload_id"] = None
            st.rerun()

    return {
        "language": language,
        "dialect_id": dialect_id,
        "subdialect_id": subdialect_id,
        "confirm_writes": confirm_writes,
    }


def _render_history() -> None:
    st.session_state["messages"] = _normalize_messages(st.session_state.get("messages") or [])
    for msg in st.session_state["messages"]:
        with st.chat_message(msg.get("role", "assistant")):
            st.markdown(msg.get("content") or "")
            if msg.get("audio_path") and Path(msg["audio_path"]).exists():
                st.audio(msg["audio_path"])
            if msg.get("image_path") and Path(msg["image_path"]).exists():
                st.image(msg["image_path"], width=240)
            if msg.get("trace"):
                with st.expander("Details", expanded=False):
                    st.json(msg["trace"])


def _handle_turn(text: str | None, cfg: dict, audio_path: str | None, image_path: str | None) -> None:
    if not (text or audio_path or image_path):
        st.warning("Ask anything — or use + / mic.")
        return

    bits = []
    if text:
        bits.append(text)
    if audio_path:
        bits.append("[voice]")
    if image_path:
        bits.append("[screenshot]")

    st.session_state["messages"] = _normalize_messages(st.session_state.get("messages") or [])
    st.session_state["messages"].append(
        {
            "role": "user",
            "content": " ".join(bits) or "[message]",
            "audio_path": audio_path,
            "image_path": image_path,
        }
    )

    with st.spinner("Thinking…"):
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
    emotion = payload.get("emotion") or {}
    tools = [c.get("tool") for c in (payload.get("tool_calls") or [])]
    summary = (
        f"{reply}\n\n"
        f"_{dmeta.get('common_name') or dmeta.get('dialect_id')} / "
        f"{dmeta.get('subdialect_name') or dmeta.get('subdialect_id')}_ · "
        f"emotion `{emotion.get('label')}` · tools `{tools}`"
    )
    st.session_state["messages"].append(
        {
            "role": "assistant",
            "content": summary,
            "audio_path": payload.get("tts_path"),
            "trace": {
                "transcript": payload.get("transcript"),
                "emotion": emotion,
                "clip": payload.get("clip"),
                "tool_calls": payload.get("tool_calls"),
                "repairs": payload.get("repairs"),
                "blocked": payload.get("blocked"),
                "screen": payload.get("screen"),
            },
        }
    )
    st.session_state["pending_audio"] = None
    st.rerun()


def main() -> None:
    _init_state()
    cfg = _sidebar()

    st.markdown("### CareCall")
    st.caption("Ask in English, Telugu, or both — mic + screenshot + text can go in the same turn.")
    _render_history()

    # ChatGPT-style composer: + attach · Ask anything · mic (all combinable)
    c_plus, c_mic = st.columns(2)
    with c_plus:
        uploaded = st.file_uploader(
            "+ Attach screenshot or audio",
            type=["png", "jpg", "jpeg", "webp", "wav", "mp3", "m4a", "ogg"],
            key="composer_plus",
        )
        if uploaded is not None:
            uid = f"{uploaded.name}:{uploaded.size}"
            if st.session_state.get("last_upload_id") != uid:
                st.session_state["last_upload_id"] = uid
                suffix = Path(uploaded.name).suffix.lower() or ".png"
                path = save_bytes(uploaded.getvalue(), suffix)
                if suffix in {".wav", ".mp3", ".m4a", ".ogg"}:
                    st.session_state["pending_audio"] = path
                else:
                    st.session_state["pending_image"] = path
    with c_mic:
        if hasattr(st, "audio_input"):
            audio_file = st.audio_input("Mic", key="composer_mic")
            if audio_file is not None:
                st.session_state["pending_audio"] = save_bytes(audio_file.getvalue(), ".wav")

    pending_bits = []
    if st.session_state.get("pending_image"):
        pending_bits.append("screenshot ready")
    if st.session_state.get("pending_audio"):
        pending_bits.append("voice ready")
    if pending_bits:
        st.info(" · ".join(pending_bits) + " — type below and send to combine")

    prompt = st.chat_input("Ask anything (English + తెలుగు)…")
    audio_path = st.session_state.get("pending_audio")
    image_path = st.session_state.get("pending_image")
    if prompt is not None:
        _handle_turn(prompt.strip() or None, cfg, audio_path, image_path)
        st.session_state["pending_image"] = None
        st.session_state["pending_audio"] = None
    elif st.button("Send mic / image only", use_container_width=True):
        _handle_turn(None, cfg, audio_path, image_path)
        st.session_state["pending_image"] = None
        st.session_state["pending_audio"] = None


if __name__ == "__main__":
    main()
