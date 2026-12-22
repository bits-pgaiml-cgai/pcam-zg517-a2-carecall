from unittest.mock import MagicMock, patch

from src import config as care_cfg
from src import llm_core
from src.llm_core import llm_status, load_llm, set_llm_backend


def setup_function():
    llm_core._ACTIVE_BACKEND = None
    llm_core._LLM = None
    llm_core._TOKENIZER = None
    care_cfg.LLM_BACKEND = "ollama"


def test_set_llm_backend_rejects_unknown():
    assert set_llm_backend("groq")["ok"] is False


def test_set_llm_backend_ok():
    out = set_llm_backend("ollama")
    assert out == {"ok": True, "backend": "ollama"}
    out2 = set_llm_backend("transformers")
    assert out2["backend"] == "transformers"


def test_config_default_is_ollama():
    # Fresh module default is ollama; setup_function restores after other tests mutate it.
    assert care_cfg.LLM_BACKEND == "ollama"


def test_colab_ollama_setup_api_helper():
    from scripts.colab_ollama_setup import _api_up

    assert _api_up("http://127.0.0.1:9", timeout=0.2) is False


def test_ollama_load_success():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {"models": [{"name": "qwen2.5:7b"}]}
    with patch("src.llm_core.requests.get", return_value=mock_resp) as get:
        out = load_llm(backend="ollama", ollama_model="qwen2.5:7b")
    get.assert_called_once()
    assert out["ok"] is True
    assert out["backend"] == "ollama"
    assert llm_status()["loaded"] is True
    assert llm_status()["backend"] == "ollama"


def test_ollama_load_missing_model():
    mock_resp = MagicMock()
    mock_resp.raise_for_status = MagicMock()
    mock_resp.json.return_value = {"models": [{"name": "llama3.2:3b"}]}
    with patch("src.llm_core.requests.get", return_value=mock_resp):
        out = load_llm(backend="ollama", ollama_model="qwen2.5:7b")
    assert out["ok"] is False
    assert "not found" in out["error"]
    assert llm_status()["loaded"] is False


def test_ollama_unreachable_falls_back():
    with patch("src.llm_core.requests.get", side_effect=ConnectionError("down")):
        out = load_llm(backend="ollama")
    assert out["ok"] is False
    assert out["fallback"] == "planner"


def test_parse_tool_calls_from_ollama_style_text():
    text = 'Thought.\n{"thought":"check","tool":"lookup_order","args":{"order_id":"ORD-1001"}}\nSTOP'
    calls = llm_core._parse_tool_calls(text)
    assert calls[0]["tool"] == "lookup_order"
    assert calls[0]["args"]["order_id"] == "ORD-1001"
