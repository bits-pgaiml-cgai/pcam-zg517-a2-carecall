param(
    [string]$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

Set-Location $Root
Write-Host "CareCall bootstrap at $Root"

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\pip.exe install -r requirements.txt
& .\.venv\Scripts\pip.exe install -e .

Write-Host "Running unit tests..."
& .\.venv\Scripts\python.exe -m pytest tests -q
Write-Host ""
Write-Host "Local Copilot UI (R2 mic + image + dialects):"
Write-Host "  .\.venv\Scripts\python.exe scripts\run_local_carecall.py --ui"
Write-Host "  .\.venv\Scripts\python.exe -m streamlit run scripts\streamlit_carecall_chat.py"
Write-Host "Done. Open notebooks/CareCall_V31_EmotionAware_Helpdesk_Ollama.ipynb in Colab for graded multimodal run."
