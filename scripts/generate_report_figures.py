"""Create docs/report_figures PNGs used by report.pdf (§8 screenshots + pipeline panels)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "report_figures"


def _panel(ax, title: str, rows: list[tuple[str, str]], accent="#1f4e79"):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 9.6, 9.6, boxstyle="round,pad=0.05", facecolor="#f7f9fc", edgecolor=accent, linewidth=1.5))
    ax.text(0.5, 9.3, title, fontsize=11, fontweight="bold", color=accent, va="top")
    y = 8.4
    for label, value in rows:
        ax.text(0.5, y, label, fontsize=8, color="#333333", fontweight="bold", va="top")
        ax.text(0.5, y - 0.45, value, fontsize=7.5, color="#444444", va="top", wrap=True)
        y -= 1.35


def fig_gradio_ui():
    fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=140)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 9)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 16, 9, facecolor="#eef2f7", edgecolor="#1f4e79", linewidth=1.2))
    ax.text(0.4, 8.4, "CareCall §8 — Interactive multimodal chat (Gradio)", fontsize=12, fontweight="bold", color="#1f4e79")
    ax.text(0.4, 7.7, "Mic / wav · screenshot · dialect / sub-dialect · confirm · TTS gist", fontsize=8, color="#555555")

    boxes = [
        (0.4, 4.2, 4.6, 3.0, "Microphone\n+ audio upload", "#dbeafe"),
        (5.4, 4.2, 4.6, 3.0, "Screenshot\nupload + CLIP/VLM", "#e0f2fe"),
        (10.4, 4.2, 5.2, 3.0, "Dialect dropdowns\nCoastal · TG · Rayalaseema · NA", "#ecfdf5"),
        (0.4, 0.5, 7.4, 3.2, "Chat transcript\nhear → see → act → ground → repair → reply", "#fff7ed"),
        (8.2, 0.5, 7.4, 3.2, "Spoken gist (MMS-TTS / gTTS)\n+ confirm gate for ticket / escalate", "#fef3c7"),
    ]
    for x, y, w, h, label, color in boxes:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", facecolor=color, edgecolor="#64748b", linewidth=1))
        ax.text(x + 0.25, y + h - 0.35, label, fontsize=8, va="top", color="#1e293b")
    fig.tight_layout()
    path = OUT / "fig_s8_gradio_ui.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_perception_stack():
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.4), dpi=140)
    _panel(
        axes[0],
        "Voice path",
        [
            ("Silero VAD", "speech timestamps @ 16 kHz"),
            ("Whisper small", "language=te / en; confidence repair < 0.55"),
            ("emotion2vec", "escalate angry/sad/fearful ≥ 0.65"),
        ],
    )
    _panel(
        axes[1],
        "Vision path",
        [
            ("CLIP triage", "in-scope error UI vs out-of-scope photo"),
            ("Blur gate", "Laplacian variance < 100 → retake"),
            ("Qwen2.5-VL-3B", "describe-then-answer when VRAM allows"),
        ],
        accent="#0f766e",
    )
    _panel(
        axes[2],
        "VRAM-aware polish",
        [
            ("Gate TTS", "load MMS-TTS if free ≥ ~1 GB"),
            ("Gate VLM", "4-bit VL-3B if free ≥ ~3.5 GB"),
            ("Gate emotion", "emotion2vec if free ≥ ~0.8 GB"),
        ],
        accent="#9a3412",
    )
    fig.suptitle("§8 perception stack (optional heavy when VRAM allows)", fontsize=11, fontweight="bold", y=1.02)
    fig.tight_layout()
    path = OUT / "fig_s8_perception_stack.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def fig_live_turn_trace():
    fig, ax = plt.subplots(figsize=(8.2, 4.2), dpi=140)
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.add_patch(FancyBboxPatch((0.2, 0.2), 9.6, 9.6, boxstyle="round,pad=0.06", facecolor="#f8fafc", edgecolor="#334155", linewidth=1.2))
    ax.text(0.5, 9.3, "Example §8 live turn payload (mic + screenshot)", fontsize=11, fontweight="bold", color="#0f172a")
    lines = [
        "transcript: payment fail ayindi ORD-88421 — chala kopam (TE+EN code-mix)",
        "dialect: coastal_andhra / guntur (lexicon + phonetic cues)",
        "vad: speech=True · asr_confidence: 0.71",
        "emotion: angry 0.82 (emotion2vec or lexicon fallback)",
        "clip: in_scope=True · label=payment failed dialog",
        "vlm: Step1 visible Payment failed E-402 · ORD-88421",
        "tools: lookup_order → create_ticket (confirm)",
        "repairs: [] · blocked: False",
        "reply + TTS gist: ticket created / spoken MMS-TTS clip",
    ]
    y = 8.4
    for line in lines:
        ax.text(0.55, y, line, fontsize=8, color="#1e293b", va="top")
        y -= 0.85
    fig.tight_layout()
    path = OUT / "fig_s8_live_turn_trace.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    paths = [fig_gradio_ui(), fig_perception_stack(), fig_live_turn_trace()]
    arch = ROOT / "docs" / "architecture.png"
    if arch.exists():
        paths.append(arch)
    for p in paths:
        print("wrote", p)


if __name__ == "__main__":
    main()
