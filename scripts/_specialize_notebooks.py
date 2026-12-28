"""Keep CareCall notebooks backend-dedicated (no cross-backend skip-print cells)."""

from __future__ import annotations

import json
from pathlib import Path

NB_DIR = Path(__file__).resolve().parents[1] / "notebooks"
OLLAMA_NB = NB_DIR / "CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb"
TF_NB = NB_DIR / "CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb"


def src(cell: dict) -> str:
    return "".join(cell.get("source") or [])


def main() -> None:
    o = json.loads(OLLAMA_NB.read_text(encoding="utf-8"))
    t = json.loads(TF_NB.read_text(encoding="utf-8"))
    ob = "\n".join(src(c) for c in o["cells"])
    tb = "\n".join(src(c) for c in t["cells"])

    assert OLLAMA_NB.name.endswith("_Ollama.ipynb")
    assert TF_NB.name.endswith("_Transformers.ipynb")
    assert "## 1. LLM backend — **Ollama** (dedicated)" in ob
    assert "## 1. LLM backend — **Transformers** (dedicated)" in tb
    assert "OLLAMA_MODEL" in ob and "HF_MODEL" not in ob
    assert "HF_MODEL" in tb and "OLLAMA_MODEL" not in tb
    for bad in (
        "Skipped Ollama install",
        "Skipped Ollama serve",
        "Skipped Ollama pull",
        "Transformers load skipped",
        "Ollama generate skipped",
        "Transformers:** not used",
        "Ollama helpers — stubs only",
        "LLM_BACKEND",
    ):
        assert bad not in ob, bad
        assert bad not in tb, bad
    assert "def ollama_generate" in ob
    assert "def transformers_generate" in tb
    assert "def ollama_generate" not in tb
    for bad in ("Offline eval tables", "run_all_eval", "Skipped §7"):
        assert bad not in ob, bad
        assert bad not in tb, bad
    print("verify OK — dedicated notebooks have no cross-backend skip cells")


if __name__ == "__main__":
    main()
