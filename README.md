# pcam-zg517-a2-carecall

**BITS Pilani WILP · PGAIML · PCAMZG517 Conversational Generative AI**  
**Mini Project 2 · Variant 31 · Individual**  
**Domain:** CareCall — Emotion-Aware Helpdesk  

**Author:** Venkata Srinivasa Rao Tunuguntla (`venkat-tunuguntla`)  
**Student ID:** `2025paml586`  
**GitHub:** [bits-pgaiml-cgai/pcam-zg517-a2-carecall](https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall)

Evaluator orientation (identity, folder map, where to find architecture / report / results / notebooks): [`README.docx`](README.docx). Regenerate with `python scripts/generate_readme_docx.py`.

CareCall is a multimodal helpdesk chatbot. The customer can **speak (mic)**, **type English and/or Telugu**, and **share an error screenshot in the same turn**. The bot hears (VAD → ASR with EN/TE auto-detect), sees (CLIP triage → VLM), reasons with an open-weight LLM in a ReAct tool loop, grounds every claim in evidence, repairs low-confidence inputs, applies responsible-AI rails, and replies by voice (TTS) plus on-screen detail. A speech-emotion model (e.g. emotion2vec) drives escalation when distress is high.

**Chosen language:** Telugu + English together (code-mixed supported in text and speech).

**Telugu dialects supported** (Wikipedia / Krishnamurti four-way split), plus **district-level sub-dialects**:

| Region | Dialect | Id | Example district sub-dialects |
|--------|---------|-----|-------------------------------|
| Central | Coastal Andhra (default) | `coastal_andhra` | Guntur, Krishna, Godavari |
| Northern | Telangana | `telangana` | Hyderabad, Warangal, Karimnagar, Khammam, … |
| Southern | Rayalaseema | `rayalaseema` | Kurnool, Kadapa, Chittoor, Anantapur, Nellore* |
| Eastern | North Andhra / Kalingandhra | `north_andhra` | Visakhapatnam, Vizianagaram, Srikakulam |

\*Nellore–Prakasam are geographically coastal but often grouped with the Southern dialect area (LDC Appen).

Full district map: `src/subdialects.py` and `data/telugu_district_subdialects.json`.  
Select via `dialect_id` / `subdialect_id` / `district`, or detect from cues. Canned replies use the **parent** dialect overlay; LLM style prompt includes the district sub-dialect. ASR `te` + TTS `facebook/mms-tts-tel`. WER / bias probes can slice by dialect and sub-dialect.

**Phonetics + slang/proverbs**

| Module | What it encodes |
|--------|-----------------|
| `src/phonetics.py` | Sound/morpho shifts (e.g. Telangana చె→జె, vowel drop, less aspiration; Coastal కళ్ళు vs TG కన్లు vs Seema కండ్లు; Godavari సెప్పేను; Hyderabad Urdu contact) |
| `src/lexicon.py` | District slang/particles (ఆయ్/అండి, కబ్జా, బాయి, …) + a few regional proverbs for optional screen colour |

Detection scores combine district names, phonetic patterns, and slang hits. Style prompts feed the LLM; customer TTS stays clear and polite.

## Variant

| Item | Value |
|------|--------|
| Variant # | 31 |
| Name | CareCall Emotion-Aware Helpdesk |
| User / inputs | Customer; voice call + error screenshot |
| Languages | **English + Telugu** (code-mixed supported) |
| Telugu dialects | All **four** main dialects: Coastal Andhra (Central, default), Telangana (Northern), Rayalaseema (Southern), North Andhra / Kalingandhra (Eastern) |
| Suggested tools | `lookup_order(order_id)`, `create_ticket(issue)`, `escalate_to_human(reason)` |
| Extra mandatory | Speech-emotion model driving escalation |
| Optional dataset | RAVDESS (emotion probe / bias check) |
| Compute | Free Google Colab (T4) or CPU laptop; 4-bit quantised models OK |

## Mandatory open-weight stack (planned)

| Role | Planned model (pin in notebook) |
|------|----------------------------------|
| LLM | Ollama `qwen2.5:7b` on Colab T4 (default); optional HF Qwen2.5-7B 4-bit |
| VLM | Qwen2.5-VL-3B-Instruct |
| Image–text | CLIP ViT-B/32 |
| ASR | Whisper small with `language=te` (Andhra eval set); optional `vasista22/whisper-telugu-small` |
| VAD | Silero VAD |
| TTS | `facebook/mms-tts-tel` (Andhra Telugu gist) + `facebook/mms-tts-eng` |
| Emotion | emotion2vec (or equivalent open-weight SER) |

Exact names and versions are pinned in the Colab notebook and reported in D2.

## Six conversation behaviours

1. **Hear** — VAD → ASR → transcript logged with confidence  
2. **See** — CLIP triage → VLM describe-then-answer over screenshot  
3. **Act** — ≥3 schema-valid tools; ≥1 multi-step ReAct task; emotion-driven escalate  
4. **Ground** — claims cite bbox / transcript span / order record  
5. **Repair** — ≥2 paths (e.g. low ASR → confirm; blurry screenshot → retake guidance)  
6. **Reply** — short spoken gist (TTS) + screen details (marked image / steps / table)

## Lab lineage (wired into notebook + `src/`)

Perception and rails follow Taxila / Teams lab patterns; **Colab LLM default is Ollama** on T4:

| Stage | Lab reference | CareCall module |
|-------|---------------|-----------------|
| VAD | `11_02_Silero_VAD_Demo` | `src/perception.py` → `run_vad` / Silero |
| ASR | `11_03_Whisper_Record_and_Transcribe` | Whisper `te` / `en` |
| CLIP | `11_04_CLIP_Meera_Triage_Demo` | CLIP screenshot triage |
| VLM / TTS | `12_01_ELS3_Multimodal_Engineering_Lab` | Qwen2.5-VL + MMS-TTS |
| Rails | `13_02_Session12_Responsible_ConvAI_Lab` | `src/guardrails.py` (regex + optional Presidio) |
| LLM | **Ollama** (`qwen2.5:7b`) on Colab; optional Transformers 4-bit | notebook §4 (Taxila inline) + `src/llm_core.py` |

Offline path uses stubs so CPU eval and pytest run without GPU weights. Colab §4 mirrors Taxila/Teams Ollama cells; set `LOAD_HEAVY = True` for perception. §5b loads MMS-TTS / emotion2vec / Qwen2.5-VL only when free VRAM clears gates; §7 Gradio registers those weights for live **text + mic + screenshot** turns (English + Telugu together). Regenerate report figures with `python scripts/generate_report_figures.py` then `python scripts/generate_report_pdf.py`.

## Colab notebooks (dedicated backends)

Two standalone notebooks live under `notebooks/`. **Do not flip backends inside one file** — each notebook is dedicated. Both are inline (no git clone required on Colab), cover the full CareCall turn, Telugu dialects/sub-dialects, and a Gradio Copilot-style live chat.

| File | Role | LLM | Graded D1? |
|------|------|-----|------------|
| [`notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb`](notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb) | **Primary / LMS D1** | Ollama `qwen2.5:7b` (install → serve → pull → generate) | **Yes** |
| [`notebooks/CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb`](notebooks/CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb) | Companion | HF `Qwen/Qwen2.5-7B-Instruct` 4-bit (`bitsandbytes`) | Companion / viva |

### Shared section map (§0–§8)

| Section | Contents |
|---------|----------|
| **§0** | Setup, student/variant ids, `LOAD_HEAVY` switch |
| **§1** | LLM only — Ollama **or** Transformers (notebook-specific) |
| **§2** | Rails (injection / scope / image-borne) + PII redaction |
| **§3** | Tools + ReAct planner (`lookup_order`, `create_ticket`, `escalate_to_human`) |
| **§4** | Emotion lexicon + escalate gate (angry/sad/fearful) |
| **§5** | Perception — Silero VAD, Whisper ASR, CLIP triage |
| **§5b** | Optional polish — MMS-TTS / emotion2vec / Qwen2.5-VL when free VRAM allows |
| **§6** | Full scripted CareCall turn (hear → see → rails → act → reply) |
| **§7** | **Ask-anything Gradio** — text + mic + image in one turn; EN+Telugu code-mix; dialect/confirm (R2 / R5) |
| **§8** | Rubric reinforcement checklist (R1–R8) |

Offline D4 eval is **not** inside the notebooks — use `python scripts/run_offline_eval.py` locally.

### How they differ

| | Ollama notebook | Transformers notebook |
|--|-----------------|------------------------|
| LLM process | Separate `ollama serve` + pull | In-process HF 4-bit weights |
| Typical VRAM for LLM | Outside notebook GPU budget | Shares T4 with perception |
| §5b VLM headroom | Usually more free VRAM for VL-3B | May skip VLM if free &lt; ~3.5 GB |
| CLIP path | Prefer `sentence-transformers` CLIP | Transformers CLIPModel/Processor fallback OK |
| Submit as D1 | **Yes** (download `.ipynb` with outputs) | Optional companion evidence |

### Colab run (both)

1. Runtime → **T4 GPU**  
2. Set `LOAD_HEAVY = True` in §0  
3. Run all through §6, then **§5b** (optional loads), then **§7** Gradio (Ask anything + mic + screenshot; EN+TE)  
4. File → Download `.ipynb` **with outputs** (Ollama file = LMS D1)

Ollama §1 (Taxila-style):

```bash
!apt-get -qq install -y zstd pciutils
!curl -fsSL https://ollama.com/install.sh | sh
# subprocess.Popen(["ollama", "serve"], ...); time.sleep(5)
!ollama pull qwen2.5:7b
```

Transformers §1 loads `Qwen/Qwen2.5-7B-Instruct` with 4-bit quantisation. Helper `scripts/colab_ollama_setup.py` remains for non-notebook Ollama setup.

## Where to run

| Environment | How |
|-------------|-----|
| **Google Colab (graded D1)** | Upload **Ollama** notebook → T4 → `LOAD_HEAVY = True` → Run all → §7 live chat → download with outputs |
| **Google Colab (companion)** | Same for **Transformers** notebook |
| **Local Windows (dev)** | `powershell -ExecutionPolicy Bypass -File scripts\local_windows_bootstrap.ps1` |

```bash
git clone https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall.git
cd pcam-zg517-a2-carecall
```

## Repo map

| Path | Purpose |
|------|---------|
| `notebooks/` | See **Colab notebooks** above — Ollama (D1) + Transformers companion; both §0–§8 with Gradio §7. |
| `docs/ARCHITECTURE.md` | Architecture design + Mermaid source (D6) |
| `src/` | Pipeline modules, tools, guardrails, emotion |
| `data/` | Mock orders/tickets + sample inputs (no real PII) |
| `tests/` | Unit tests for schemas, rails, tools |
| `results/` | Eval tables, attack suite, latency |
| `logs/` | PII-redacted JSON turn traces (D4) |
| `scripts/` | Windows + **Prayogashala Ubuntu** bootstrap/run scripts, Streamlit UI, packaging |
| `src/live_chat.py` | Shared live-turn helpers (dialects, lexicon, phonetics, optional perception) |

## Deliverables (LMS ZIP)

Submit `MP2_V31_2025paml586.zip` containing D1–D5; keep D6 editable source in `docs/`.

## Local execution (all combinations)

### Python venv (create · activate · deactivate)

Always work inside a virtual environment from the **repo root**.

**Windows (PowerShell)**

```powershell
cd Assignment-2\pcam-zg517-a2-carecall

# Create (once)
python -m venv .venv

# Activate
.\.venv\Scripts\Activate.ps1
# If execution policy blocks activation:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

# Install deps (once per venv)
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
pip install -U streamlit gTTS reportlab

# Deactivate when finished
deactivate
```

One-shot Windows bootstrap (creates `.venv` if missing, installs, runs pytest):

```powershell
powershell -ExecutionPolicy Bypass -File scripts\local_windows_bootstrap.ps1
```

**Ubuntu / Prayogashala (bash)**

```bash
cd pcam-zg517-a2-carecall   # or your clone path on the lab VM

# Create (once)
python3 -m venv .venv

# Activate
source .venv/bin/activate

# Install deps (once per venv)
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
pip install -U streamlit gTTS reportlab

# Deactivate when finished
deactivate
```

One-shot Prayogashala bootstrap:

```bash
chmod +x scripts/prayogashala_bootstrap.sh scripts/prayogashala_run.sh
./scripts/prayogashala_bootstrap.sh
source .venv/bin/activate
```

| Action | Windows PowerShell | Ubuntu / Prayogashala |
|--------|--------------------|------------------------|
| Create | `python -m venv .venv` | `python3 -m venv .venv` |
| Activate | `.\.venv\Scripts\Activate.ps1` | `source .venv/bin/activate` |
| Deactivate | `deactivate` | `deactivate` |
| Python inside venv | `python` / `.\.venv\Scripts\python.exe` | `python` / `.venv/bin/python` |

After activate, all `python scripts/...` commands below use the venv interpreter.

### Prayogashala Ubuntu helper scripts

| Script | Purpose |
|--------|---------|
| `scripts/prayogashala_bootstrap.sh` | Create `.venv`, install requirements, `pytest` |
| `scripts/prayogashala_run.sh` | Shortcuts for eval / Ollama / Transformers / Streamlit / package |

```bash
source .venv/bin/activate
./scripts/prayogashala_run.sh help

./scripts/prayogashala_run.sh eval                 # assets + D4 offline eval
./scripts/prayogashala_run.sh ollama-demo          # needs ollama serve + pull
./scripts/prayogashala_run.sh ollama-interactive
./scripts/prayogashala_run.sh ollama-eval
./scripts/prayogashala_run.sh planner              # --skip-llm-load
./scripts/prayogashala_run.sh planner-eval
./scripts/prayogashala_run.sh transformers-demo    # needs CUDA + bitsandbytes
./scripts/prayogashala_run.sh transformers-interactive
./scripts/prayogashala_run.sh transformers-eval
./scripts/prayogashala_run.sh ui                   # Streamlit R2 chat
./scripts/prayogashala_run.sh perception
./scripts/prayogashala_run.sh package              # figures + report.pdf + zip

# Env overrides
OLLAMA_MODEL=qwen2.5:3b OLLAMA_URL=http://127.0.0.1:11434 ./scripts/prayogashala_run.sh ollama-interactive
HF_MODEL=Qwen/Qwen2.5-7B-Instruct ./scripts/prayogashala_run.sh transformers-demo

deactivate
```

### 0. Synthetic assets + offline D4 eval (no GPU / no LLM required)

```powershell
# Windows (venv activated)
python scripts/generate_synthetic_assets.py
python scripts/run_offline_eval.py
```

```bash
# Ubuntu / Prayogashala (venv activated)
python scripts/generate_synthetic_assets.py
python scripts/run_offline_eval.py
# or: ./scripts/prayogashala_run.sh eval
```

Writes `results/eval_summary.json`, `attack_summary.json`, `config_compare.json`, demo dialect JSON, and appends `logs/turns.jsonl`.

### 1. Ollama backend (live ReAct planning)

Prereq: [Ollama](https://ollama.com) installed, then:

```powershell
ollama pull qwen2.5:7b
# ensure serve is up (Ollama app or: ollama serve)
```

```powershell
# Fixed demo turns (distress → confirm escalate → injection block → ASR repair)
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b

# Interactive text REPL (CONFIRM: … for ticket/escalate; /dialect /subdialect /lang /ui)
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --interactive

# Custom Ollama base URL (default http://127.0.0.1:11434)
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --ollama-url http://127.0.0.1:11434

# Smaller / alternate tag if T4/local VRAM or RAM is tight
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:3b --interactive

# Demo turns, then offline eval tables in the same process
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --eval
```

### 2. Planner-only (Ollama down / too slow / no LLM)

```powershell
python scripts/run_local_carecall.py --skip-llm-load
python scripts/run_local_carecall.py --backend planner
python scripts/run_local_carecall.py --skip-llm-load --interactive
python scripts/run_local_carecall.py --skip-llm-load --eval
```

Deterministic tool planner; still exercises rails, dialects, repairs. Demo JSON → `results/local_carecall_demo.json`.

### 3. Transformers / HF 4-bit backend

```powershell
pip install -U transformers accelerate bitsandbytes torch
```

```powershell
# Fixed demo turns
python scripts/run_local_carecall.py --backend transformers --model Qwen/Qwen2.5-7B-Instruct

# Interactive REPL
python scripts/run_local_carecall.py --backend transformers --model Qwen/Qwen2.5-7B-Instruct --interactive

# Demo turns + offline eval tables afterward
python scripts/run_local_carecall.py --backend transformers --model Qwen/Qwen2.5-7B-Instruct --eval
```

Needs a CUDA GPU for comfortable 7B 4-bit; CPU will be very slow.

### 4. Streamlit Copilot UI (local R2 — mic + image + dialects)

```powershell
pip install -U streamlit gTTS

python scripts/run_local_carecall.py --ui
# equivalent:
streamlit run scripts/streamlit_carecall_chat.py

# With Ollama already running, open the UI then use sidebar "Load LLM"
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --ui
```

UI: microphone / wav upload, screenshot / camera, chat history, dialect + sub-dialect, confirm gate, TTS gist, turn traces (lexicon/phonetics). Sidebar can load optional VLM/TTS/emotion2vec when VRAM allows.

### 5. Dialects, media paths, optional perception (CLI)

```powershell
# Prefer Coastal Andhra / Guntur on interactive turns
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --interactive --dialect coastal_andhra --subdialect guntur --language te

# Telangana / Hyderabad
python scripts/run_local_carecall.py --skip-llm-load --interactive --dialect telangana --subdialect hyderabad

# Attach sample screenshot / wav (interactive)
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --interactive --image data/samples/payment_error_E402.png
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --interactive --audio path\to\voice_note.wav

# Best-effort load VAD/ASR/CLIP + optional VLM/TTS/emotion2vec before demo
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b --load-perception
python scripts/run_local_carecall.py --skip-llm-load --load-perception --interactive
```

Interactive REPL commands: `CONFIRM: …`, `/dialect <id>`, `/subdialect <id>`, `/lang te|en|auto`, `/ui`.

### 6. Flag cheat-sheet (`run_local_carecall.py`)

| Flag | Meaning |
|------|---------|
| `--backend ollama\|transformers\|planner` | LLM path (default `ollama`) |
| `--model` | Ollama tag or HF model id |
| `--ollama-url` | Ollama HTTP base (default `http://127.0.0.1:11434`) |
| `--interactive` | Text REPL instead of fixed demo |
| `--ui` | Launch Streamlit Copilot chat |
| `--eval` | Also run `src.eval_runner.run_all_eval` after demo/REPL |
| `--skip-llm-load` | Do not contact Ollama/HF (planner tools) |
| `--dialect` / `--subdialect` / `--language` | Preference for interactive turns |
| `--audio` / `--image` | Optional media paths for interactive |
| `--load-perception` | Load VAD/ASR/CLIP + optional heavy extras |

### 7. Packaging + report (after eval)

```powershell
python scripts/export_architecture.py
pip install reportlab
python scripts/generate_report_figures.py
python scripts/generate_report_pdf.py
python scripts/generate_readme_docx.py
python scripts/package_submission.py
python -m pytest tests -q
```

LMS ZIP lands next to the repo as `MP2_V31_2025paml586.zip` (includes `README.docx`).

## Licence / ethics

No real customer PII. Use synthetic screenshots, consented recordings, or public datasets (cite licences). Faces, names, phones, and account numbers are redacted in logs and screenshots.
