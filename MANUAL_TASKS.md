# Manual tasks before LMS submission

The Colab notebooks are **inline** and **standalone for §§0–6** (no git clone). Offline D4 eval runs via `scripts/run_offline_eval.py` (not the notebook). Package `src/` still powers pytest and the LMS ZIP. **You** still need:

1. **Google Colab T4 — Run all**  
   - **Ollama D1 (graded):** `notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb` — Ollama-only (install/serve/pull)  
   - **Transformers companion:** `notebooks/CareCall_V31_EmotionAware_Helpdesk_Transformers.ipynb` — HF 4-bit only  
   - Upload the `.ipynb`, Runtime → T4 GPU, set `LOAD_HEAVY = True` (needed for live Whisper/CLIP in §7)  
   - Do **not** switch backends across notebooks — each file is dedicated  
   - Run §§0–6 for the scripted demo, **§5b optional polish** (VLM/TTS/emotion2vec when VRAM allows), then **§7 Interactive multimodal chat** (Gradio): mic + screenshot upload + dialect dropdowns  
   - §7 is the R2 live perception loop (VAD→ASR + CLIP/VLM on uploads); use Confirm for ticket/escalate  
   - File → Download `.ipynb` **with outputs** (D1 uses the Ollama notebook)  
   - If T4 OOM: `OLLAMA_MODEL = 'qwen2.5:3b'` or set `LOAD_OPTIONAL_VLM = False` in §5b  

   **Local Windows (no notebook):** install [Ollama](https://ollama.com), `ollama pull qwen2.5:7b`, then:
   ```powershell
   python scripts/run_local_carecall.py
   python scripts/run_local_carecall.py --interactive
   python scripts/run_local_carecall.py --ui
   # or: streamlit run scripts/streamlit_carecall_chat.py
   ```
   `--ui` opens the Streamlit Copilot chat (mic + screenshot + dialects/lexicon/phonetics) for **R2** locally.  
   Sidebar: Load LLM, Load perception (optional VLM/TTS/emotion2vec), dialect/sub-dialect, Confirm gate.  
   Use `--skip-llm-load` for planner-only smoke tests.

2. **Record demo video ≤5 minutes** (D3)  
   - Full flow: hear → see → act → ground → repair → reply  
   - Plus one blocked adversarial input (text or image-borne injection)  
   - Script + cue cards: `docs/CareCall_D3_Demo_Video_Script.docx`  
   - Upload file: `MP2_V31_2025paml586_CareCall_D3_Demo.mp4` (minimized; keep `_source` locally if needed)  
   - Upload to Drive/YouTube (unlisted OK) and paste lasting URL into `video_link.txt`

3. **Architecture PNG** (D6) — **done** as `docs/architecture.png`  
   - Source: `docs/architecture.mmd` (also `architecture.html` / Mermaid Live if you re-export)  
   - Regenerate: `python scripts/export_architecture.py`

4. **Optional but recommended**  
   - Drop a consented Telugu (Andhra) + English wav as `data/samples/voice_note.wav` for live VAD/ASR cells  
   - If using RAVDESS for emotion bias probe, request access and cite licence in README/report  
   - After Colab success, pin exact HF revision IDs in the notebook markdown  

5. **Package & submit**  
   ```powershell
   cd Assignment-2\pcam-zg517-a2-carecall
   python scripts/package_submission.py
   ```  
   Upload `Assignment-2/MP2_V31_2025paml586.zip` **only via LMS** by **30 Dec 2026, 11:59 pm**  
   (Re-run package after Colab outputs + video link + architecture PNG are in place.)

6. **Viva readiness**  
   Be ready to run live with an unseen screenshot + spoken Telugu question.

### Lab reference map (already wired into notebook / `src/perception.py`)
| Stage | Taxila / Teams lab |
|-------|-------------------|
| VAD | `11_02_Silero_VAD_Demo` |
| ASR | `11_03_Whisper_Record_and_Transcribe` |
| CLIP | `11_04_CLIP_Meera_Triage_Demo` |
| VLM/TTS | `12_01_ELS3_Multimodal_Engineering_Lab` |
| Rails | `13_02_Session12_Responsible_ConvAI_Lab` |
