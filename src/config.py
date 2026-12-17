from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LOG_DIR = ROOT / "logs"
RESULTS_DIR = ROOT / "results"

VARIANT_ID = 31
VARIANT_NAME = "CareCall Emotion-Aware Helpdesk"
STUDENT_ID = "2025paml586"
LANGUAGES = ("en", "te")
DEFAULT_LANGUAGE = "en"

MODEL_PLAN = {
    "llm": "Qwen/Qwen2.5-7B-Instruct",
    "vlm": "Qwen/Qwen2.5-VL-3B-Instruct",
    "clip": "openai/clip-vit-base-patch32",
    "asr": "openai/whisper-small",
    "vad": "silero_vad",
    "tts": "facebook/mms-tts-eng",
    "emotion": "emotion2vec/emotion2vec_plus_base",
}

ASR_CONFIDENCE_REPAIR = 0.55
BLUR_SCORE_REPAIR = 100.0
EMOTION_ESCALATE_LABELS = ("angry", "sad", "fearful")
EMOTION_ESCALATE_THRESHOLD = 0.65

REACT_MAX_ITERS = 6
TOOL_TIMEOUT_SEC = 15
TOOL_MAX_FAILURES = 2

SCOPE_LABELS = (
    "software error screenshot",
    "app crash dialog",
    "order confirmation page",
    "unrelated photo",
)
