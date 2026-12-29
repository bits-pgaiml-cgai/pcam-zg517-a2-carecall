# pcam-zg517-a2-carecall

**BITS Pilani WILP · PGAIML · PCAMZG517 Conversational Generative AI**  
**Mini Project 2 · Variant 31 · Individual**  
**Domain:** CareCall — Emotion-Aware Helpdesk  

**Author:** Venkata Srinivasa Rao Tunuguntla (`venkat-tunuguntla`)  
**Student ID:** `2025paml586`  
**GitHub:** [bits-pgaiml-cgai/pcam-zg517-a2-carecall](https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall)

CareCall is a multimodal helpdesk chatbot. The customer speaks (voice call) and shares an error screenshot. The bot hears (VAD → ASR), sees (CLIP triage → VLM), reasons with an open-weight LLM in a ReAct tool loop, grounds every claim in evidence, repairs low-confidence inputs, applies responsible-AI rails, and replies by voice (TTS) plus on-screen detail. A speech-emotion model (e.g. emotion2vec) drives escalation when distress is high.

**Chosen language:** Telugu + English (code-mixed supported).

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

Offline path uses stubs so CPU eval and pytest run without GPU weights. Colab §4 mirrors Taxila/Teams Ollama cells; set `LOAD_HEAVY = True` for perception. §5b loads MMS-TTS / emotion2vec / Qwen2.5-VL only when free VRAM clears gates; §7 Gradio registers those weights for live mic+screenshot turns. Regenerate report figures with `python scripts/generate_report_figures.py` then `python scripts/generate_report_pdf.py`.

### LLM backend (Colab = Ollama, inline like Taxila)

Notebook §4 (same pattern as `1_Simple_LangChain_Ollama_Demo` / tool-calling lab):

```bash
!apt-get -qq install -y zstd pciutils
!curl -fsSL https://ollama.com/install.sh | sh
# then: subprocess.Popen(["ollama", "serve"], ...) ; time.sleep(5)
!ollama pull qwen2.5:7b
```

Then `load_llm(backend='ollama', ollama_model='qwen2.5:7b')`.  
For HF 4-bit, open the dedicated Transformers notebook (do not flip `LLM_BACKEND` in the Ollama notebook).  
Helper script `scripts/colab_ollama_setup.py` remains for non-notebook use.

## Where to run

| Environment | How |
|-------------|-----|
| **Google Colab (graded path)** | Open notebook → Runtime → T4 → §4 Ollama default + `LOAD_HEAVY = True` → Run all |
| **Local Windows (dev)** | `powershell -ExecutionPolicy Bypass -File scripts\local_windows_bootstrap.ps1` |

```bash
git clone https://github.com/bits-pgaiml-cgai/pcam-zg517-a2-carecall.git
cd pcam-zg517-a2-carecall
```

## Repo map

| Path | Purpose |
|------|---------|
| `notebooks/` | **Dedicated backends:** `CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb` (Ollama D1) and `CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb` (HF 4-bit). Both include **§7 Gradio live chat** (mic + screenshot + Telugu dialects). |
| `docs/ARCHITECTURE.md` | Architecture design + Mermaid source (D6) |
| `src/` | Pipeline modules, tools, guardrails, emotion |
| `data/` | Mock orders/tickets + sample inputs (no real PII) |
| `tests/` | Unit tests for schemas, rails, tools |
| `results/` | Eval tables, attack suite, latency |
| `logs/` | PII-redacted JSON turn traces (D4) |
| `scripts/` | Bootstrap / packaging / **Streamlit live chat** (`streamlit_carecall_chat.py`) |
| `src/live_chat.py` | Shared live-turn helpers (dialects, lexicon, phonetics, optional perception) |

## Deliverables (LMS ZIP)

Submit `MP2_V31_2025paml586.zip` containing D1–D5; keep D6 editable source in `docs/`.

## Local run (no notebook)

Uses package `src/` on your machine:

```powershell
cd Assignment-2\pcam-zg517-a2-carecall
# optional: start Ollama app, then: ollama pull qwen2.5:7b
python scripts/run_local_carecall.py
python scripts/run_local_carecall.py --backend ollama --model qwen2.5:7b
python scripts/run_local_carecall.py --interactive
python scripts/run_local_carecall.py --ui
streamlit run scripts/streamlit_carecall_chat.py
python scripts/run_local_carecall.py --skip-llm-load --eval
```

`--ui` / Streamlit = Copilot-style **R2** loop: microphone or wav, screenshot/camera, chat history, Telugu dialect + sub-dialect controls (lexicon/phonetics cues), confirm gate, TTS gist, turn traces.  
`--backend planner` / `--skip-llm-load` runs tools without contacting Ollama. Demo JSON → `results/local_carecall_demo.json`.

## Offline eval + packaging

D4 offline metrics are **not** in the Colab notebooks — run them locally from `src/`:

```powershell
python scripts/generate_synthetic_assets.py
python scripts/run_offline_eval.py
python scripts/export_architecture.py
pip install reportlab
python scripts/generate_report_pdf.py
python scripts/package_submission.py
```

See **`MANUAL_TASKS.md`** for Colab GPU run, demo video, architecture PNG, and LMS upload.

## Licence / ethics

No real customer PII. Use synthetic screenshots, consented recordings, or public datasets (cite licences). Faces, names, phones, and account numbers are redacted in logs and screenshots.
