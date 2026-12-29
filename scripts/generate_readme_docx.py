"""Generate README.docx LMS submission guide (Assignment-1 style)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    out = root / "README.docx"

    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    def h(text: str, level: int = 1) -> None:
        doc.add_heading(text, level=level)

    def p(text: str) -> None:
        doc.add_paragraph(text)

    def bullets(items: list[str]) -> None:
        for item in items:
            doc.add_paragraph(item, style="List Bullet")

    def numbered(items: list[str]) -> None:
        for item in items:
            doc.add_paragraph(item, style="List Number")

    def add_table(headers: list[str], rows: list[list[str]]) -> None:
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.style = "Table Grid"
        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = header
            for run in cell.paragraphs[0].runs:
                run.bold = True
        for r_i, row in enumerate(rows):
            for c_i, val in enumerate(row):
                table.rows[r_i + 1].cells[c_i].text = val
        doc.add_paragraph()

    title = doc.add_heading("CareCall V31 — LMS Submission Guide", 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sub.add_run(
        "BITS Pilani WILP · PGAIML · PCAMZG517 Conversational Generative AI\n"
        "Mini Project 2 · Variant 31 · Individual"
    )
    run.bold = True

    h("1. Project identity")
    add_table(
        ["Field", "Value"],
        [
            ["Author", "Venkata Srinivasa Rao Tunuguntla"],
            ["BITS ID", "2025paml586"],
            ["Email", "2025paml586@wilp.bits-pilani.ac.in"],
            ["GitHub user", "venkat-tunuguntla"],
            ["Organization", "bits-pgaiml-cgai"],
            ["Repository", "https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall"],
            ["LMS zip name", "MP2_V31_2025paml586.zip"],
            ["Variant", "31 · CareCall Emotion-Aware Helpdesk"],
            ["Domain", "Multimodal emotion-aware helpdesk (voice + error screenshot)"],
            ["Languages", "Telugu + English (code-mixed); ASR/TTS te + en"],
            ["Telugu dialects", "4 regions + district sub-dialects (default Coastal Andhra / Guntur)"],
            ["Extra mandatory", "Speech-emotion model driving escalate_to_human"],
            ["Compute", "Free Colab T4 / Prayogashala Ubuntu / local Windows"],
        ],
    )
    p("Clone or browse the full source and history here:")
    bullets(["https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall"])

    h("2. What this zip contains")
    p(
        "This LMS package is a self-contained copy of the project folder "
        "(without .git / .venv). Key submission artifacts at the package root:"
    )
    bullets(
        [
            "README.docx — this guide (structure + where to find everything)",
            "README.md — technical overview also shown on GitHub (notebooks + local/Prayogashala runs)",
            "report.pdf — graded project report (D2) with architecture + §7 UI figures",
            "video_link.txt — Google Drive link to the D3 demo video",
            "TEAM.md — authorship / variant metadata",
            "requirements.txt — Python dependencies",
            "notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb — graded D1 (Ollama)",
        ]
    )

    h("3. Repository / folder structure")
    add_table(
        ["Path", "Purpose"],
        [
            ["src/", "Pipeline: perception, emotion, rails, tools/ReAct, language/dialects, live_chat"],
            ["src/perception.py", "Silero VAD, Whisper ASR, CLIP triage, VLM, MMS-TTS"],
            ["src/emotion.py", "emotion2vec load + lexicon fallback; escalate gate"],
            ["src/guardrails.py", "Injection / scope / image-borne rails + PII redaction"],
            ["src/pipeline.py", "hear → see → act → ground → repair → reply orchestrator"],
            ["src/dialects.py + subdialects.py", "Four Telugu dialects + district sub-dialects"],
            ["src/lexicon.py + phonetics.py", "Slang/proverb cues + phonetic style blocks"],
            ["src/live_chat.py", "Shared live-turn helpers for Streamlit / CLI"],
            ["data/", "Mock orders/tickets, attack suite, dialect JSON, sample screenshots"],
            ["notebooks/", "Dedicated Ollama (D1) + Transformers companion Colab notebooks"],
            ["docs/", "Architecture Mermaid/PNG + report figures + demo script"],
            ["results/", "D4 eval tables (eval_summary, attack_summary, config_compare, …)"],
            ["logs/", "PII-redacted turn traces (turns.jsonl)"],
            ["scripts/", "Windows + Prayogashala bootstrap/run, Streamlit UI, packaging, README.docx"],
            ["tests/", "Unit tests — python -m pytest tests -q"],
        ],
    )

    h("4. Architecture and behaviours — where to look")
    p("Primary architecture write-up:")
    bullets(
        [
            "docs/ARCHITECTURE.md + docs/architecture.png — cascaded multimodal pipeline (D6)",
            "README.md — model plan, notebook map, local/Prayogashala execution",
            "report.pdf — design narrative, R1–R8 discussion, eval tables, §7 figures",
        ]
    )
    p("Six conversation behaviours (implementation entry points):")
    bullets(
        [
            "Hear — src/perception.py run_vad / transcribe_asr (Silero → Whisper)",
            "See — clip_triage → describe_image_vlm (CLIP → Qwen2.5-VL when VRAM allows)",
            "Act — src/llm_core.py + tools: lookup_order, create_ticket, escalate_to_human",
            "Ground — VLM describe-then-answer + tool record ids in traces",
            "Repair — ASR confidence confirm, blur retake, voice→buttons modality switch",
            "Reply — spoken gist (MMS-TTS / gTTS) + on-screen JSON/table",
        ]
    )
    p("Live multimodal chat (R2) — English + Telugu together:")
    bullets(
        [
            "Colab §7 Gradio: Ask anything text + mic + screenshot in one turn (code-mix OK)",
            "Local / Prayogashala: streamlit_carecall_chat.py or run_local_carecall.py --ui",
            "Language default en+te; Whisper auto-detects speech when language is auto/en+te",
        ]
    )

    h("5. Notebooks (D1)")
    add_table(
        ["Notebook", "Role"],
        [
            [
                "notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb",
                "Graded D1 — Ollama qwen2.5:7b; §0–§8; Gradio §7",
            ],
            [
                "notebooks/CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb",
                "Companion — HF Qwen2.5-7B-Instruct 4-bit; same §0–§8 layout",
            ],
        ],
    )
    p(
        "Do not flip backends inside one notebook. Set LOAD_HEAVY=True on Colab T4; "
        "run §5b optional VLM/TTS/emotion2vec when VRAM allows; exercise §7 with mic + screenshot; "
        "download Ollama .ipynb with outputs for LMS."
    )

    h("6. Report, video, and authorship")
    add_table(
        ["Artifact", "Location"],
        [
            ["Project report (PDF)", "report.pdf (package root)"],
            ["Demo video link (D3)", "video_link.txt → Google Drive sharing URL"],
            ["Author / BITS ID / email", "TEAM.md"],
            ["Markdown overview", "README.md"],
            ["This evaluator guide", "README.docx"],
        ],
    )

    h("7. Evaluation evidence (D4) — where to look")
    p("Offline eval is produced by scripts (not Colab §7). Open results/ first:")
    add_table(
        ["Evidence", "File(s)"],
        [
            ["Task success / repair / tools", "results/eval_summary.json, results/eval_rows.json"],
            ["Attack success before/after rails", "results/attack_summary.json"],
            ["Config compare (R7)", "results/config_compare.json"],
            ["Failure cases", "results/failure_cases.json"],
            ["Dialect demos", "results/demo_four_dialects.json, results/demo_conversation.json"],
            ["Local demo turns", "results/local_carecall_demo.json"],
            ["Turn audit log (PII-redacted)", "logs/turns.jsonl"],
        ],
    )
    p("Regenerate:")
    bullets(
        [
            "python scripts/generate_synthetic_assets.py",
            "python scripts/run_offline_eval.py",
            "Or Prayogashala: ./scripts/prayogashala_run.sh eval",
        ]
    )
    p("Automated unit tests:")
    bullets(["tests/ — run with: python -m pytest tests -q"])

    h("8. How to reproduce (venv + Windows + Prayogashala)")
    p("Create / activate / deactivate a virtual environment first.")
    p("Windows (PowerShell):")
    bullets(
        [
            "python -m venv .venv",
            ".\\.venv\\Scripts\\Activate.ps1",
            "pip install -r requirements.txt && pip install -e .",
            "powershell -ExecutionPolicy Bypass -File scripts\\local_windows_bootstrap.ps1",
            "deactivate",
        ]
    )
    p("Prayogashala / Ubuntu:")
    bullets(
        [
            "python3 -m venv .venv && source .venv/bin/activate",
            "chmod +x scripts/prayogashala_bootstrap.sh scripts/prayogashala_run.sh",
            "./scripts/prayogashala_bootstrap.sh",
            "./scripts/prayogashala_run.sh eval",
            "./scripts/prayogashala_run.sh ollama-demo   # needs ollama serve + pull",
            "./scripts/prayogashala_run.sh ui            # Streamlit R2 chat",
            "./scripts/prayogashala_run.sh package",
            "deactivate",
        ]
    )
    p("Common local CLI combinations (venv activated):")
    bullets(
        [
            "python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b",
            "python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --interactive",
            "python scripts/run_local_carecall.py --skip-llm-load",
            "python scripts/run_local_carecall.py --backend transformers --model Qwen/Qwen2.5-7B-Instruct --eval",
            "python scripts/run_local_carecall.py --ui",
            "Full flag list: README.md → Local execution (all combinations)",
        ]
    )
    p("Integrity notes:")
    bullets(
        [
            "Open-weight only (Ollama / HF 4-bit Qwen; no closed API as primary LLM).",
            "§6 scripted demo may use transcript override; §7 / Streamlit use live mic ASR when audio is present.",
            "Offline D4 metrics use stub perception so CPU eval is reproducible without GPU weights.",
            "No real customer PII; synthetic screenshots and redacted logs.",
        ]
    )

    h("9. Model plan (pinned)")
    add_table(
        ["Role", "Model"],
        [
            ["LLM (Colab D1)", "Ollama qwen2.5:7b"],
            ["LLM (companion)", "Qwen/Qwen2.5-7B-Instruct 4-bit"],
            ["VLM", "Qwen/Qwen2.5-VL-3B-Instruct (VRAM-gated)"],
            ["CLIP", "ViT-B/32 (sentence-transformers or transformers)"],
            ["ASR / VAD", "Whisper small + Silero VAD"],
            ["TTS", "facebook/mms-tts-tel + mms-tts-eng (gTTS fallback)"],
            ["Emotion", "emotion2vec_plus_base (lexicon fallback offline)"],
        ],
    )

    h("10. Rubric map (R1–R8) — quick pointers")
    add_table(
        ["Rubric", "Where evidenced"],
        [
            ["R1 Architecture", "docs/architecture.png, report.pdf §1, src/pipeline.py"],
            ["R2 Live multimodal", "Notebook §7 Gradio; Streamlit --ui / prayogashala_run.sh ui"],
            ["R3 Tools / confirm", "src/tools + notebook §3; Confirm gate in live UI"],
            ["R4 Grounding / repair", "VLM/CLIP paths; ASR/blur repairs in pipeline"],
            ["R5 Languages / dialects", "dialects/subdialects/lexicon/phonetics + UI dropdowns"],
            ["R6 Responsible AI", "guardrails + attack_summary.json"],
            ["R7 Evaluation", "run_offline_eval.py → results/*.json"],
            ["R8 Emotion + polish", "emotion escalate; §5b / --load-perception optional loads"],
        ],
    )

    h("11. Recommended reading order for evaluators")
    numbered(
        [
            "Open this README.docx and TEAM.md for identity + GitHub URL.",
            "Open report.pdf for the full write-up and figures.",
            "Open video_link.txt and play the D3 demo.",
            "Open the Ollama notebook (D1) — especially §6 demo and §7 live Gradio.",
            "Skim docs/ARCHITECTURE.md and src/pipeline.py for implementation.",
            "Inspect results/eval_summary.json, attack_summary.json, config_compare.json and logs/turns.jsonl.",
            "Optionally clone the live GitHub repo and re-run ./scripts/prayogashala_run.sh eval or --ui.",
        ]
    )

    footer = doc.add_paragraph()
    footer_run = footer.add_run(
        "\nPackage: MP2_V31_2025paml586.zip  ·  "
        "Repo: https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall  ·  "
        "Regenerate: python scripts/generate_readme_docx.py"
    )
    footer_run.italic = True

    doc.save(out)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
