from pathlib import Path

from src.dialects import DEFAULT_DIALECT_ID, TELUGU_DIALECTS, get_dialect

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

# Four main Telugu dialects (Central / Northern / Southern / Eastern).
# Default reply preference for this student: Coastal Andhra (Central).
CHOSEN_DIALECT_ID = DEFAULT_DIALECT_ID
CHOSEN_DIALECT = get_dialect(CHOSEN_DIALECT_ID).common_name
SUPPORTED_TELUU_DIALECTS = tuple(TELUGU_DIALECTS.keys())
CHOSEN_DIALECT_NOTE = (
    "Supports all four main Telugu regional dialects: "
    "Central (Coastal Andhra), Northern (Telangana), Southern (Rayalaseema), "
    "Eastern (North Andhra / Kalingandhra). "
    f"Default reply dialect: {CHOSEN_DIALECT}. "
    "ASR language te; WER reported by dialect group, English, and code-mixed turns."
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
