"""Make CareCall notebooks backend-dedicated while preserving outputs."""

from __future__ import annotations

import json
from pathlib import Path

NB_DIR = Path(__file__).resolve().parents[1] / "notebooks"
OLLAMA_NB = NB_DIR / "CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb"
TF_NB = NB_DIR / "CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb"


def src(cell: dict) -> str:
    return "".join(cell.get("source") or [])


def set_src(cell: dict, text: str) -> None:
    lines = text.split("\n")
    cell["source"] = [l + "\n" for l in lines[:-1]] + ([lines[-1] + "\n"] if lines else [""])


def replace_config(cell: dict, backend: str) -> None:
    s = src(cell)
    if "LLM_BACKEND" not in s:
        return
    if backend == "ollama":
        s = s.replace("LLM_BACKEND = 'transformers'", "LLM_BACKEND = 'ollama'")
        # lock comment
        s = s.replace(
            "LLM_BACKEND = 'ollama'          # 'ollama' | 'transformers'",
            "LLM_BACKEND = 'ollama'          # dedicated Ollama notebook (do not switch)",
        )
        if "dedicated Ollama" not in s:
            s = s.replace(
                "LLM_BACKEND = 'ollama'",
                "LLM_BACKEND = 'ollama'          # dedicated Ollama notebook (do not switch)",
                1,
            )
    else:
        s = s.replace("LLM_BACKEND = 'ollama'", "LLM_BACKEND = 'transformers'")
        s = s.replace(
            "LLM_BACKEND = 'transformers'          # 'ollama' | 'transformers'",
            "LLM_BACKEND = 'transformers'  # dedicated Transformers notebook (do not switch)",
        )
        if "dedicated Transformers" not in s and "LLM_BACKEND = 'transformers'" in s:
            s = s.replace(
                "LLM_BACKEND = 'transformers'",
                "LLM_BACKEND = 'transformers'  # dedicated Transformers notebook (do not switch)",
                1,
            )
    set_src(cell, s)


def specialize_ollama(nb: dict) -> list[str]:
    notes = []
    # title
    set_src(
        nb["cells"][0],
        """# CareCall · Emotion-Aware Helpdesk (Variant 31) — Ollama

**PCAMZG517 Mini Project 2** · `2025paml586` · Venkata Srinivasa Rao Tunuguntla  
**LLM backend (this notebook):** Ollama · `qwen2.5:7b` on Colab T4 / local  
**Companion:** `CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb` (HF 4-bit)

Open-weight only. Free Colab **T4** → Run all.

| Stage | This notebook |
|-------|---------------|
| LLM | §1 Ollama install → serve → pull → generate |
| Rails / Tools / Emotion / CLIP / Turn | §§2–6 |
| Offline metrics | §7 when `src/` present |
""",
    )
    notes.append("title")

    for c in nb["cells"]:
        if c.get("cell_type") == "code" and "LLM_BACKEND" in src(c) and "HF_MODEL" in src(c):
            replace_config(c, "ollama")
            notes.append("config")

    # §1 header (must not match title cell "LLM backend (this notebook)")
    for c in nb["cells"]:
        if c.get("cell_type") == "markdown" and src(c).lstrip().startswith("## 1. LLM backend"):
            set_src(
                c,
                """## 1. LLM backend — **Ollama** (dedicated)

Taxila/Teams pattern: install → `ollama serve` → `pull qwen2.5:7b` → `/api/generate`.  
Skip install/serve/pull on a laptop if the Ollama app is already running.

For Hugging Face Transformers 4-bit, use the companion notebook  
`CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb`.""",
            )
            notes.append("s1_md")
            break

    # Replace Transformers section with pointer + safe stubs
    for i, c in enumerate(nb["cells"]):
        s = src(c)
        if c.get("cell_type") == "markdown" and (
            "Transformers path" in s or "Transformers:** not used" in s
        ):
            set_src(
                c,
                """**Transformers:** not used in this notebook.  
Open `CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb` for the HF 4-bit path.""",
            )
            notes.append("tf_md")
            # next code cell becomes stubs
            if i + 1 < len(nb["cells"]) and nb["cells"][i + 1].get("cell_type") == "code":
                set_src(
                    nb["cells"][i + 1],
                    """# Stubs so shared planner helpers import cleanly (LLM is Ollama here)
TF_LLM = None
TF_TOK = None

def transformers_generate(prompt, max_new_tokens=256):
    raise RuntimeError(
        'This is the Ollama notebook. Use CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb for HF.'
    )

print('Ollama-dedicated notebook — Transformers load skipped (see companion notebook).')""",
                )
                notes.append("tf_stub")
            break

    # Ollama smoke: remove else-branch that mentions transformers switch noise
    for c in nb["cells"]:
        if c.get("cell_type") == "code" and "def ollama_generate" in src(c):
            s = src(c)
            s = s.replace(
                "else:\n    print('LLM_BACKEND is', LLM_BACKEND, '— skipping Ollama smoke')",
                "else:\n    print('Unexpected LLM_BACKEND', LLM_BACKEND, '(this notebook expects ollama)')",
            )
            set_src(c, s)
            notes.append("ollama_smoke")
            break
    return notes


def specialize_transformers(nb: dict) -> list[str]:
    notes = []
    set_src(
        nb["cells"][0],
        """# CareCall · Emotion-Aware Helpdesk (Variant 31) — Transformers

**PCAMZG517 Mini Project 2** · `2025paml586` · Venkata Srinivasa Rao Tunuguntla  
**LLM backend (this notebook):** Hugging Face Transformers 4-bit · `Qwen/Qwen2.5-7B-Instruct`  
**Companion:** `CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb` (Ollama)

Open-weight only. Free Colab **T4** → Run all (Ollama install cells are skipped here).

| Stage | This notebook |
|-------|---------------|
| LLM | §1 Transformers 4-bit load + chat-template generate |
| Rails / Tools / Emotion / CLIP / Turn | §§2–6 |
| Offline metrics | §7 when `src/` present |
""",
    )
    notes.append("title")

    for c in nb["cells"]:
        if c.get("cell_type") == "code" and "LLM_BACKEND" in src(c) and "HF_MODEL" in src(c):
            replace_config(c, "transformers")
            notes.append("config")

    for c in nb["cells"]:
        if c.get("cell_type") == "markdown" and src(c).lstrip().startswith("## 1. LLM backend"):
            set_src(
                c,
                """## 1. LLM backend — **Transformers** (dedicated)

Loads `Qwen/Qwen2.5-7B-Instruct` in 4-bit on Colab T4 with chat-template JSON tool calls.  
Ollama install/serve/pull are **not** used in this notebook.

For Ollama (`qwen2.5:7b`), use the companion notebook  
`CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb`.""",
            )
            notes.append("s1_md")
            break

    # Replace Ollama install/serve/pull with short dedicated skips
    for c in nb["cells"]:
        s = src(c)
        head = s.strip()
        if head.startswith("# COLAB ONLY · install") or head.startswith("# Ollama install — skipped"):
            set_src(
                c,
                """# Ollama install — skipped (Transformers-dedicated notebook)
print('Skipped Ollama install — this notebook uses Hugging Face Transformers.')""",
            )
            notes.append("skip_install")
        elif head.startswith("# COLAB ONLY · serve") or head.startswith("# Ollama serve — skipped"):
            set_src(
                c,
                """# Ollama serve — skipped (Transformers-dedicated notebook)
print('Skipped Ollama serve — this notebook uses Hugging Face Transformers.')""",
            )
            notes.append("skip_serve")
        elif head.startswith("# COLAB ONLY · pull") or head.startswith("# Ollama pull — skipped"):
            set_src(
                c,
                """# Ollama pull — skipped (Transformers-dedicated notebook)
print('Skipped Ollama pull — this notebook uses Hugging Face Transformers.')""",
            )
            notes.append("skip_pull")

    # Replace ollama generate cell with thin stubs + pointer
    for c in nb["cells"]:
        s = src(c)
        if c.get("cell_type") == "code" and (
            "def ollama_generate" in s or "Ollama helpers — stubs only" in s
        ):
            set_src(
                c,
                """# Ollama helpers — stubs only (LLM is Transformers in this notebook)
import requests

def ollama_ready(base=OLLAMA_BASE_URL):
    return False, {'skipped': True, 'reason': 'transformers-dedicated notebook'}

def ollama_generate(prompt, model=OLLAMA_MODEL, base=OLLAMA_BASE_URL, num_predict=256, timeout=None):
    raise RuntimeError(
        'This is the Transformers notebook. Use CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb for Ollama.'
    )

print('Transformers-dedicated notebook — Ollama generate skipped.')
print('Next cell loads HF model:', HF_MODEL)""",
            )
            notes.append("ollama_stub")
            break

    for c in nb["cells"]:
        if c.get("cell_type") == "markdown" and (
            "Transformers path" in src(c) or "Transformers:** not used" in src(c)
        ):
            set_src(
                c,
                """**Transformers path (required in this notebook)** — load 4-bit Qwen2.5-Instruct, smoke JSON tool call.""",
            )
            notes.append("tf_md")
            break

    # Ensure TF load cell does not soft-skip
    for c in nb["cells"]:
        if c.get("cell_type") == "code" and ("def transformers_generate" in src(c) or "Load HF LLM" in src(c)):
            s = src(c)
            if "if LLM_BACKEND == 'transformers':" in s:
                s = s.replace(
                    "else:\n    print('Skipped transformers load (LLM_BACKEND != transformers)')",
                    "else:\n    raise RuntimeError('This notebook requires LLM_BACKEND=transformers')",
                )
                if "Load HF LLM (Transformers notebook" not in s:
                    s = s.replace(
                        "# Load HF LLM if LLM_BACKEND == 'transformers'",
                        "# Load HF LLM (Transformers notebook — required path)",
                    )
                    if s.lstrip().startswith("if LLM_BACKEND"):
                        s = "# Load HF LLM (Transformers notebook — required path)\n" + s
            set_src(c, s)
            notes.append("tf_load")
            break
    return notes


def main() -> None:
    o = json.loads(OLLAMA_NB.read_text(encoding="utf-8"))
    t = json.loads(TF_NB.read_text(encoding="utf-8"))
    n1 = specialize_ollama(o)
    n2 = specialize_transformers(t)
    OLLAMA_NB.write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding="utf-8")
    TF_NB.write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ollama patches", n1)
    print("transformers patches", n2)
    # quick verify
    ot = src(o["cells"][0])
    tt = src(t["cells"][0])
    ob = "\n".join(src(c) for c in o["cells"])
    tb = "\n".join(src(c) for c in t["cells"])
    assert ot.lstrip().startswith("# CareCall") and "Ollama" in ot
    assert tt.lstrip().startswith("# CareCall") and "Transformers" in tt
    assert "## 1. LLM backend — **Ollama** (dedicated)" in ob
    assert "## 1. LLM backend — **Transformers** (dedicated)" in tb
    assert "LLM_BACKEND = 'ollama'" in ob and "not used in this notebook" in ob
    assert "LLM_BACKEND = 'transformers'" in tb
    assert "Skipped Ollama install" in tb
    assert "Ollama **or** Transformers" not in ob and "Ollama **or** Transformers" not in tb
    assert "apply_chat_template" in tb or "transformers_generate" in tb
    print("verify OK")


if __name__ == "__main__":
    main()
