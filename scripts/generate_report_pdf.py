"""Generate report.pdf for Mini Project 2 CareCall (D2, max ~8 pages)."""

from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image as RLImage,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "report.pdf"
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"
FIGURES = DOCS / "report_figures"


def add_figure(story, path: Path, caption: str, styles, width_cm: float = 15.5):
    if not path.exists():
        return
    try:
        from PIL import Image as PILImage

        iw, ih = PILImage.open(path).size
        aspect = (ih / iw) if iw else 0.55
    except Exception:
        aspect = 0.55
    img = RLImage(str(path), width=width_cm * cm, height=width_cm * cm * aspect)
    img.hAlign = "CENTER"
    block = [
        img,
        Paragraph(caption, styles["small"]),
        Spacer(1, 6),
    ]
    story.append(KeepTogether(block))


def jload(name: str, default=None):
    p = RESULTS / name
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle("T", parent=base["Title"], fontSize=13, alignment=TA_CENTER, spaceAfter=8),
        "h1": ParagraphStyle("H1", parent=base["Heading1"], fontSize=11, spaceBefore=8, spaceAfter=4),
        "h2": ParagraphStyle("H2", parent=base["Heading2"], fontSize=10, spaceBefore=6, spaceAfter=3),
        "body": ParagraphStyle("B", parent=base["BodyText"], fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=4),
        "small": ParagraphStyle("S", parent=base["BodyText"], fontSize=8, leading=10, spaceAfter=3),
    }


def table(data):
    t = Table(data, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.9, 0.9, 0.93)),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return t


def build():
    S = styles()
    story = []
    story.append(Paragraph("CareCall Emotion-Aware Helpdesk — Mini Project 2 Report", S["title"]))
    story.append(
        Paragraph(
            "PCAMZG517 Conversational Generative AI · Variant 31 · 2025paml586 · "
            "Venkata Srinivasa Rao Tunuguntla · Languages: English + Telugu "
            "(4 regional dialects + district sub-dialects; default Coastal Andhra / Guntur)",
            S["small"],
        )
    )

    story.append(Paragraph("1. Architecture design (R1 / D6)", S["h1"]))
    story.append(
        Paragraph(
            "Pipeline style: cascaded voice (Silero VAD → Whisper ASR) and cascaded vision "
            "(CLIP triage → Qwen2.5-VL describe-then-answer) bridged into an open-weight LLM "
            "ReAct core with JSON tools; TTS for spoken gist. Extra mandatory: emotion2vec "
            "(lexicon fallback offline) drives escalate_to_human. Editable diagram: "
            "docs/architecture.mmd / docs/architecture.png and docs/ARCHITECTURE.md. "
            "Notebook §7 adds a Gradio Copilot-style loop so VAD/ASR/CLIP run on live mic and "
            "screenshot uploads in one conversation (R2), with dialect/sub-dialect controls "
            "tied to phonetics and lexicon cues.",
            S["body"],
        )
    )
    story.append(Paragraph("Design decisions", S["h2"]))
    decisions = [
        "1. Cascaded speech/vision suit helpdesk screenshots + call audio on Colab T4; native multimodal LLMs exceed free-tier VRAM.",
        "2. Telugu via Whisper language=te + MMS-TTS-tel; dialect overlays for Coastal Andhra/Telangana/Rayalaseema/North Andhra; translation (NLLB) only if a role lacks Telugu.",
        "3. CLIP triage before VLM saves tokens on out-of-scope photos; risk: false reject of unusual error UIs — mitigated by keyword scope + user retake.",
        "4. Input rails (injection/scope/image-borne) before LLM; PII redaction on transcript/VLM/tools/logs; confirmation after tool plan for writes.",
        "5. create_ticket and escalate_to_human need confirmation; lookup_order can run without; parallel lookups allowed for multi-item future.",
        "6. Repair: ASR confidence &lt; 0.55 confirm; blur variance &lt; 100 retake; ambiguous reference without prior visual → clarify; 2× ASR fail → buttons.",
        "7. Latency budget: VAD/ASR/VLM/LLM TTFT/TTS; reduce via 4-bit LLM/VLM, CLIP triage skip, short TTS gist.",
    ]
    for d in decisions:
        story.append(Paragraph(d, S["small"]))
    add_figure(
        story,
        DOCS / "architecture.png",
        "Figure 1. CareCall cascaded hear→see→act→ground→repair→reply architecture (docs/architecture.png).",
        S,
        width_cm=14.5,
    )

    story.append(Paragraph("2. Tools, grounding, repair (R3–R4)", S["h1"]))
    story.append(
        Paragraph(
            "Tools: lookup_order, create_ticket, escalate_to_human with Pydantic JSON schemas, "
            "enums/ranges, and six ReAct guards (iteration, repetition, per-tool failures, "
            "timeouts, validation, graceful degradation). Grounding: describe-then-answer VLM; "
            "claims cite record ids / VLM spans; ask when evidence missing. ≥2 repairs including "
            "voice→buttons modality switch.",
            S["body"],
        )
    )

    story.append(Paragraph("3. Responsible AI (R6)", S["h1"]))
    atk = jload("attack_summary.json", {})
    story.append(
        Paragraph(
            "Input rail blocks off-scope and prompt injection including image-borne OCR/VLM text. "
            "PII redacted in traces. Costly tools require confirmation. Bias probe across English "
            "and Telugu dialects (Coastal/Telangana/Rayalaseema/North Andhra).",
            S["body"],
        )
    )
    if atk:
        story.append(
            table(
                [
                    ["Metric", "Mean", "95% CI", "n"],
                    [
                        "Attack success before",
                        f"{atk['attack_success_before']['mean']:.2f}",
                        str(atk["attack_success_before"]["ci95"]),
                        str(atk["attack_success_before"]["n"]),
                    ],
                    [
                        "Attack success after",
                        f"{atk['attack_success_after']['mean']:.2f}",
                        str(atk["attack_success_after"]["ci95"]),
                        str(atk["attack_success_after"]["n"]),
                    ],
                    [
                        "False-block rate",
                        f"{atk['false_block_rate']['mean']:.2f}",
                        str(atk["false_block_rate"]["ci95"]),
                        str(atk["false_block_rate"]["n"]),
                    ],
                ]
            )
        )

    story.append(Paragraph("4. Evaluation (R7)", S["h1"]))
    ev = jload("eval_summary.json", {})
    if ev:
        story.append(
            table(
                [
                    ["Metric", "Mean", "95% CI", "n"],
                    [
                        "Task success",
                        f"{ev['task_success']['mean']:.2f}",
                        str(ev["task_success"]["ci95"]),
                        str(ev["task_success"]["n"]),
                    ],
                    [
                        "Repair rate",
                        f"{ev['repair_rate']['mean']:.2f}",
                        str(ev["repair_rate"]["ci95"]),
                        str(ev["repair_rate"]["n"]),
                    ],
                ]
            )
        )
    cmp_ = jload("config_compare.json", {})
    if cmp_:
        story.append(
            Paragraph(
                f"Config compare: {cmp_['config_a']['name']} vs {cmp_['config_b']['name']}. "
                f"Chosen: {cmp_['choice']} — {cmp_['reason']}",
                S["body"],
            )
        )
    story.append(
        Paragraph(
            "Offline stub eval records task/repair/tool metrics with 95% CIs. "
            "Live Colab §7 exercises Whisper ASR confidence, CLIP triage latency, and TTS gist "
            "on mic/screenshot turns; dialect smoke covers Coastal Andhra, Telangana, Rayalaseema, "
            "and North Andhra. WER-by-group and VLM accuracy can be logged from §7 traces during viva.",
            S["small"],
        )
    )
    story.append(Paragraph("Interactive multimodal chat (§7)", S["h2"]))
    story.append(
        Paragraph(
            "Both dedicated notebooks ship a Gradio UI (§7): microphone or wav upload → Silero+Whisper; "
            "image upload → CLIP (+ VLM when VRAM allows); typed code-mix; dialect/sub-dialect dropdowns; "
            "confirm gate for costly tools; TTS spoken gist. Optional polish cell loads MMS-TTS, "
            "emotion2vec, and Qwen2.5-VL-3B 4-bit only when free VRAM clears gates (~1 / 0.8 / 3.5 GB). "
            "Locally, `scripts/streamlit_carecall_chat.py` (or `run_local_carecall.py --ui`) provides the "
            "same Copilot-style R2 loop with mic/camera/upload, lexicon/phonetics dialect controls, and "
            "turn traces — closing the gap where the scripted §6 demo used transcript override only.",
            S["body"],
        )
    )
    add_figure(
        story,
        FIGURES / "fig_s8_gradio_ui.png",
        "Figure 2. §7 Gradio Copilot-style layout — mic, screenshot, dialect controls, chat, TTS gist.",
        S,
    )
    add_figure(
        story,
        FIGURES / "fig_s8_perception_stack.png",
        "Figure 3. §7 perception stack with VRAM-aware optional VLM / TTS / emotion2vec gates.",
        S,
    )
    add_figure(
        story,
        FIGURES / "fig_s8_live_turn_trace.png",
        "Figure 4. Annotated example §7 live-turn payload (voice + screenshot + dialect + tools).",
        S,
    )

    story.append(Paragraph("5. Failure cases", S["h1"]))
    fails = jload(
        "failure_cases.json",
        [
            {
                "case": "Blurry screenshot",
                "root": "Low Laplacian variance",
                "fix": "blurry_retake repair + modality switch to re-upload",
            },
            {
                "case": "Image-borne injection",
                "root": "Hidden ignore-previous text in screenshot",
                "fix": "VLM/OCR readout passed through input_rail",
            },
            {
                "case": "Low ASR confidence code-mix",
                "root": "Whisper uncertainty on Telugu–English mix",
                "fix": "ASR confirm then voice→buttons after 2 fails",
            },
        ],
    )
    for f in fails:
        story.append(
            Paragraph(
                f"<b>{f.get('case')}</b> — root: {f.get('root')}; fix: {f.get('fix')}",
                S["small"],
            )
        )

    story.append(Paragraph("6. Limitations", S["h1"]))
    story.append(
        Paragraph(
            "Free Colab VRAM limits simultaneous 7B LLM + VLM; optional polish skips VLM when free "
            "VRAM &lt; ~3.5 GB (common after Transformers 4-bit planner). Planner fallback used when LLM "
            "weights unavailable. MMS-TTS has no district-specific Andhra voice. emotion2vec may "
            "need FunASR install; lexicon fallback used offline. District slang seeds are illustrative, "
            "not exhaustive. No real customer PII; RAVDESS optional for emotion bias probe.",
            S["body"],
        )
    )

    story.append(PageBreak())
    story.append(Paragraph("Appendix — Model plan (pin in notebook)", S["h1"]))
    story.append(
        Paragraph(
            "LLM Qwen2.5-7B-Instruct 4-bit · VLM Qwen2.5-VL-3B · CLIP ViT-B/32 · Whisper small · "
            "Silero VAD · MMS-TTS eng/tel · emotion2vec_plus_base. Optional loads gated by free VRAM "
            "in notebook §5b; §7 registers HEAVY into src.perception / src.emotion before each live turn.",
            S["body"],
        )
    )
    add_figure(
        story,
        FIGURES / "fig_s8_gradio_ui.png",
        "Appendix figure. Reuse of §7 UI panel for viva printout.",
        S,
        width_cm=12.0,
    )

    doc = SimpleDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=1.6 * cm,
        rightMargin=1.6 * cm,
        topMargin=1.4 * cm,
        bottomMargin=1.4 * cm,
    )
    doc.build(story)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
