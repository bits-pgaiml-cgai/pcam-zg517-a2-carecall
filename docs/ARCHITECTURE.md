# CareCall architecture (Variant 31)

Student-owned design for Mini Project 2. The built system must match this diagram, or the report must explain each change.

**Pipeline style:** cascaded voice (VAD → ASR → text) + cascaded vision (CLIP triage → VLM) bridged into a shared LLM ReAct core; TTS for spoken gist.

**Lab lineage:** Silero VAD (`11_02`), Whisper ASR (`11_03`), CLIP triage (`11_04`), ELS3 multimodal VLM/TTS (`12_01`), Session12 rails/Presidio (`13_02`). Implementations live in `src/perception.py`, `src/guardrails.py`, and the Colab notebook.

**LLM backend:** Graded Colab path uses **Ollama** on T4 (`scripts/colab_ollama_setup.py` → install/serve/pull → `/api/generate`). Config `LLM_BACKEND = "ollama"` (default); `transformers` 4-bit remains as optional fallback. Same ReAct/tool JSON prompt; planner fallback if load fails.

**Languages:** English + **Telugu** — detect / user select; code-mixed ASR.  
**Telugu dialects (all four) + district sub-dialects + phonetics/lexicon:** Central Coastal Andhra (default Guntur), Northern Telangana, Southern Rayalaseema (incl. Nellore cluster), Eastern North Andhra / Kalingandhra. Session may set `dialect_id`, `subdialect_id`, or `district`; otherwise cues in `src/dialects.py` + `src/subdialects.py`, boosted by `src/phonetics.py` (sound shifts) and `src/lexicon.py` (slang/proverbs). Reply overlays are parent-dialect; LLM style includes district phonetics + slang; proverbs are screen-only colour, never evidence. TTS: `facebook/mms-tts-tel`.

## Component diagram (Mermaid source for D6)

```mermaid
flowchart TB
  subgraph INPUT
    MIC[Mic / call audio]
    IMG[Error screenshot]
  end

  subgraph GUARD_IN[Input rails]
    SCOPE[Scope + injection check<br/>incl. OCR/VLM image text]
    PII_IN[PII redact transcript]
  end

  subgraph HEAR[Hear · cascaded]
    VAD[Silero VAD]
    ASR[Whisper ASR<br/>en / te + confidence]
    EMO[emotion2vec SER]
  end

  subgraph SEE[See · cascaded]
    CLIP[CLIP ViT-B/32 triage]
    VLM[Qwen2.5-VL describe-then-answer]
  end

  subgraph CORE[Act · LLM ReAct]
    LLM[Qwen2.5-7B / Llama-3.2-3B<br/>JSON tool calls]
    VAL[Pydantic arg validation]
    T1[lookup_order]
    T2[create_ticket]
    T3[escalate_to_human]
  end

  subgraph GROUND[Ground + repair]
    EV[Evidence: bbox / span / record id]
    REP[Repair loops<br/>ASR confirm · blurry retake · clarify]
  end

  subgraph OUT[Reply]
    PII_OUT[PII redact outputs + logs]
    CONF[Confirm before costly/irreversible]
    TTS[TTS gist ≤2 sentences]
    SCR[Screen: marked image / steps / table]
  end

  MIC --> VAD --> ASR --> PII_IN
  ASR --> EMO
  IMG --> SCOPE
  SCOPE --> CLIP
  CLIP -->|in scope| VLM
  CLIP -->|out of scope| REP
  PII_IN --> LLM
  EMO -->|high distress| T3
  VLM --> LLM
  LLM --> VAL
  VAL --> T1 & T2 & T3
  T1 & T2 & T3 --> EV
  EV --> PII_OUT
  LLM --> REP
  REP --> ASR
  REP --> CLIP
  PII_OUT --> CONF --> TTS
  PII_OUT --> SCR
```

## Design decisions (answered in report with measurements)

1. Cascaded vs bridge vs native per modality — why for helpdesk screenshots + voice.
2. Language handling — Whisper `te` + MMS-TTS Telugu; dialect overlay for all four Telugu dialects vs translation bridge; latency / WER by dialect, English, code-mixed.
3. CLIP triage on every image vs VLM-always — savings vs miss risk.
4. Guardrail placement — before LLM, after tools, parallel.
5. Which tools need explicit confirmation (`create_ticket`, `escalate_to_human`); which may run in parallel.
6. Repair triggers and thresholds (ASR confidence, blur score, ambiguous “this error”).
7. Turn latency budget (endpointing, ASR, VLM, LLM TTFT, TTS) and reductions used.

## Tools (minimum three)

| Tool | Purpose | Confirmation |
|------|---------|--------------|
| `lookup_order(order_id)` | Mock order status / items | No |
| `create_ticket(issue)` | Open support ticket | Yes |
| `escalate_to_human(reason)` | Hand-off; emotion can force | Yes |

## Extra mandatory: emotion → escalation

If SER score for anger / sadness / fear exceeds threshold (tuned on RAVDESS subset or synthetic clips), the agent must prefer `escalate_to_human` (or ask confirm) instead of looping more tools.
