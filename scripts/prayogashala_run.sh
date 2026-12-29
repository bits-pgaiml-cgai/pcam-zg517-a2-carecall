#!/usr/bin/env bash
# CareCall runners for Prayogashala / Ubuntu.
# Usage (from repo root, after bootstrap):
#   source .venv/bin/activate
#   ./scripts/prayogashala_run.sh <command>
#
# Commands:
#   assets | eval | demo | interactive | ui | ollama-demo | ollama-interactive
#   ollama-eval | planner | planner-eval | transformers-demo | transformers-interactive
#   transformers-eval | perception | package | help

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
else
  echo "WARN: .venv missing — run ./scripts/prayogashala_bootstrap.sh first" >&2
fi

OLLAMA_MODEL="${OLLAMA_MODEL:-qwen2.5:7b}"
OLLAMA_URL="${OLLAMA_URL:-http://127.0.0.1:11434}"
HF_MODEL="${HF_MODEL:-Qwen/Qwen2.5-7B-Instruct}"
CMD="${1:-help}"

run_py() {
  python "$@"
}

case "$CMD" in
  assets)
    run_py scripts/generate_synthetic_assets.py
    ;;
  eval)
    run_py scripts/generate_synthetic_assets.py
    run_py scripts/run_offline_eval.py
    ;;
  demo)
    run_py scripts/run_local_carecall.py --skip-llm-load
    ;;
  interactive)
    run_py scripts/run_local_carecall.py --skip-llm-load --interactive
    ;;
  ui)
    run_py scripts/run_local_carecall.py --ui
    ;;
  ollama-demo)
    run_py scripts/run_local_carecall.py --backend ollama --model "$OLLAMA_MODEL" --ollama-url "$OLLAMA_URL"
    ;;
  ollama-interactive)
    run_py scripts/run_local_carecall.py --backend ollama --model "$OLLAMA_MODEL" --ollama-url "$OLLAMA_URL" --interactive
    ;;
  ollama-eval)
    run_py scripts/run_local_carecall.py --backend ollama --model "$OLLAMA_MODEL" --ollama-url "$OLLAMA_URL" --eval
    ;;
  planner|skip-llm)
    run_py scripts/run_local_carecall.py --skip-llm-load
    ;;
  planner-eval)
    run_py scripts/run_local_carecall.py --skip-llm-load --eval
    ;;
  transformers-demo)
    run_py scripts/run_local_carecall.py --backend transformers --model "$HF_MODEL"
    ;;
  transformers-interactive)
    run_py scripts/run_local_carecall.py --backend transformers --model "$HF_MODEL" --interactive
    ;;
  transformers-eval)
    run_py scripts/run_local_carecall.py --backend transformers --model "$HF_MODEL" --eval
    ;;
  perception)
    run_py scripts/run_local_carecall.py --skip-llm-load --load-perception
    ;;
  package)
    run_py scripts/export_architecture.py || true
    run_py scripts/generate_report_figures.py
    run_py scripts/generate_report_pdf.py
    run_py scripts/package_submission.py
    ;;
  help|--help|-h)
    cat <<'EOF'
CareCall Prayogashala / Ubuntu runner

  ./scripts/prayogashala_bootstrap.sh     # once: venv + deps + pytest
  source .venv/bin/activate
  ./scripts/prayogashala_run.sh <cmd>

Commands:
  assets                 generate_synthetic_assets.py
  eval                   assets + run_offline_eval.py (D4)
  demo                   planner-only fixed demo
  interactive            planner-only REPL
  ui                     Streamlit Copilot (R2)
  ollama-demo            Ollama fixed demo (OLLAMA_MODEL / OLLAMA_URL)
  ollama-interactive     Ollama REPL
  ollama-eval            Ollama demo + offline eval
  planner | skip-llm     same as demo
  planner-eval           skip-llm + eval
  transformers-demo      HF 4-bit demo (HF_MODEL)
  transformers-interactive
  transformers-eval
  perception             load VAD/ASR/CLIP (+ optional heavy)
  package                figures + report.pdf + LMS zip

Env overrides:
  OLLAMA_MODEL=qwen2.5:7b
  OLLAMA_URL=http://127.0.0.1:11434
  HF_MODEL=Qwen/Qwen2.5-7B-Instruct

Deactivate venv:  deactivate
EOF
    ;;
  *)
    echo "Unknown command: $CMD" >&2
    echo "Run: ./scripts/prayogashala_run.sh help" >&2
    exit 1
    ;;
esac
