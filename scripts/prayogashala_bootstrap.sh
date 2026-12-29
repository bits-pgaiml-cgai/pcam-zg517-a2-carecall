#!/usr/bin/env bash
# CareCall bootstrap for Prayogashala / Ubuntu (venv + deps + smoke tests).
# Usage (from repo root):
#   chmod +x scripts/prayogashala_bootstrap.sh scripts/prayogashala_run.sh
#   ./scripts/prayogashala_bootstrap.sh

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "CareCall Prayogashala bootstrap at $ROOT"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
  echo "Created .venv"
fi

# shellcheck disable=SC1091
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
pip install -U streamlit gTTS reportlab

echo "Running unit tests..."
python -m pytest tests -q

echo ""
echo "Activate later with:  source .venv/bin/activate"
echo "Deactivate with:      deactivate"
echo "Common runs:"
echo "  ./scripts/prayogashala_run.sh eval"
echo "  ./scripts/prayogashala_run.sh ollama-demo"
echo "  ./scripts/prayogashala_run.sh ui"
echo "Done."
