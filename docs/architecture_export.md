# CareCall architecture (D6 source)

Open in https://mermaid.live or import into draw.io.

```mermaid
flowchart TB
  subgraph INPUT
    MIC[Mic / call audio]
    IMG[Error screenshot]
  end

  subgraph GUARD_IN[Input rails]
    SCOPE[Scope + injection check]
    PII_IN[PII redact transcript]
  end

  subgraph HEAR[Hear cascaded]
    VAD[Silero VAD]
    ASR[Whisper ASR en/te]
    EMO[emotion2vec SER]
  end

  subgraph SEE[See cascaded]
    CLIP[CLIP ViT-B/32 triage]
    VLM[Qwen2.5-VL describe-then-answer]
  end

  subgraph CORE[Act LLM ReAct]
    LLM[Open-weight LLM JSON tools]
    VAL[Pydantic validation]
    T1[lookup_order]
    T2[create_ticket]
    T3[escalate_to_human]
  end

  subgraph GROUND[Ground + repair]
    EV[Evidence bbox / span / record]
    REP[Repair loops]
  end

  subgraph OUT[Reply]
    PII_OUT[PII redact]
    CONF[Confirm costly actions]
    TTS[TTS gist]
    SCR[Screen details]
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
  VAL --> T1
  VAL --> T2
  VAL --> T3
  T1 --> EV
  T2 --> EV
  T3 --> EV
  EV --> PII_OUT
  LLM --> REP
  REP --> ASR
  REP --> CLIP
  PII_OUT --> CONF --> TTS
  PII_OUT --> SCR
```
