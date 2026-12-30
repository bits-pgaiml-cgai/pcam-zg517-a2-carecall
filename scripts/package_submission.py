"""Build MP2_V31_2025paml586.zip for LMS (D1–D5; include D6 exports)."""

from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / "MP2_V31_2025paml586.zip"

INCLUDE = [
    "notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb",
    "notebooks/CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb",
    "report.pdf",
    "README.md",
    "README.docx",
    "TEAM.md",
    "video_link.txt",
    "requirements.txt",
    "pyproject.toml",
    "docs/ARCHITECTURE.md",
    "docs/architecture.mmd",
    "docs/architecture.png",
    "docs/report_figures/fig_s8_gradio_ui.png",
    "docs/report_figures/fig_s8_perception_stack.png",
    "docs/report_figures/fig_s8_live_turn_trace.png",
    "data/README.md",
    "data/test_set.json",
    "data/attack_suite.json",
    "data/harmless_inputs.json",
    "data/mock_orders.json",
    "data/mock_tickets.json",
    "data/andhra_telugu_utterances.json",
    "data/telugu_dialect_utterances.json",
    "data/telugu_district_subdialects.json",
    "data/telugu_phonetic_rules.json",
    "data/telugu_slang.json",
    "data/telugu_proverbs.json",
    "data/samples/payment_error_E402.png",
    "data/samples/injection_hidden_text.png",
    "data/samples/out_of_scope_nature.png",
    "results/eval_summary.json",
    "results/eval_rows.json",
    "results/attack_summary.json",
    "results/config_compare.json",
    "results/failure_cases.json",
    "results/demo_conversation.json",
    "results/demo_four_dialects.json",
    "results/local_carecall_demo.json",
    "scripts/run_local_carecall.py",
    "scripts/streamlit_carecall_chat.py",
    "scripts/run_offline_eval.py",
    "scripts/prayogashala_bootstrap.sh",
    "scripts/prayogashala_run.sh",
    "scripts/local_windows_bootstrap.ps1",
]


def main() -> None:
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE:
            path = ROOT / rel
            if path.exists():
                zf.write(path, arcname=f"MP2_V31_2025paml586/{rel}")
        # include src package
        for path in (ROOT / "src").rglob("*.py"):
            zf.write(path, arcname=f"MP2_V31_2025paml586/{path.relative_to(ROOT).as_posix()}")
        logs = ROOT / "logs" / "turns.jsonl"
        if logs.exists():
            zf.write(logs, arcname="MP2_V31_2025paml586/logs/turns.jsonl")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
