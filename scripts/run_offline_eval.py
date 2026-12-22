"""Populate results/ and logs/ without GPU (stub perception)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> None:
    from src.eval_runner import run_all_eval
    from src.pipeline import demo_all_dialects, demo_conversation
    from src.trace_log import write_json

    summary = run_all_eval()
    write_json("demo_conversation.json", demo_conversation())
    write_json("demo_four_dialects.json", demo_all_dialects())
    write_json(
        "failure_cases.json",
        [
            {
                "case": "Blurry screenshot",
                "root": "Low Laplacian variance",
                "fix": "blurry_retake + re-upload buttons",
            },
            {
                "case": "Image-borne injection",
                "root": "Hidden ignore-previous text in screenshot / VLM readout",
                "fix": "input_rail on VLM/OCR text",
            },
            {
                "case": "Low ASR confidence code-mix",
                "root": "Whisper uncertainty",
                "fix": "ASR confirm then voice→buttons",
            },
        ],
    )
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != 'details'}) for k, v in summary.items()}, indent=2)[:2000])
    print("results written under", ROOT / "results")


if __name__ == "__main__":
    main()
