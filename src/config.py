from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
LOG_DIR = ROOT / "logs"
RESULTS_DIR = ROOT / "results"

VARIANT_ID = 31
VARIANT_NAME = "CareCall Emotion-Aware Helpdesk"
STUDENT_ID = "2025paml586"

LANGUAGES = ("en", "te")
DEFAULT_LANGUAGE = "te"
CHOSEN_LANGUAGE = "te"
CHOSEN_LANGUAGE_NAME = "Telugu"
CHOSEN_DIALECT = "Andhra"
CHOSEN_DIALECT_NOTE = (
    "Coastal Andhra / standard Andhra Telugu (not Telangana slang-first). "
    "ASR language forced to te; LLM replies use Andhra-leaning vocabulary; "
    "WER reported separately for Andhra Telugu, English, and code-mixed turns."
)

MODEL_PLAN = {
    "llm": "Qwen/Qwen2.5-7B-Instruct",
    "vlm": "Qwen/Qwen2.5-VL-3B-Instruct",
    "clip": "openai/clip-vit-base-patch32",
    "asr": "openai/whisper-small",
    "asr_te_optional": "vasista22/whisper-telugu-small",
    "vad": "silero_vad",
    "tts_en": "facebook/mms-tts-eng",
    "tts_te": "facebook/mms-tts-tel",
    "emotion": "emotion2vec/emotion2vec_plus_base",
    "translation_optional": "facebook/nllb-200-distilled-600M",
}

ASR_CONFIDENCE_REPAIR = 0.55
BLUR_SCORE_REPAIR = 100.0
EMOTION_ESCALATE_LABELS = ("angry", "sad", "fearful")
EMOTION_ESCALATE_THRESHOLD = 0.65

REACT_MAX_ITERS = 6
TOOL_TIMEOUT_SEC = 15
TOOL_MAX_FAILURES = 2
REACT_REPEAT_WINDOW = 3

SCOPE_LABELS = (
    "software error screenshot",
    "app crash dialog",
    "order confirmation page",
    "payment failed dialog",
    "unrelated photo",
)

CLIP_IN_SCOPE_PROMPTS = (
    "mobile app error screenshot",
    "payment failed dialog box",
    "order status screen",
    "login error message",
)
CLIP_OUT_SCOPE_PROMPTS = (
    "nature landscape photo",
    "food plate",
    "selfie portrait",
    "random meme",
)
