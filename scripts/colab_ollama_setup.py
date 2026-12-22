"""Install / start Ollama on Google Colab (or any Linux host) and pull a model.

Usage from notebook:
    from scripts.colab_ollama_setup import ensure_ollama
    print(ensure_ollama(model='qwen2.5:7b'))
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

import requests


def _in_colab() -> bool:
    return Path("/content").exists()


def _ollama_bin() -> str | None:
    return shutil.which("ollama")


def _api_up(base_url: str, timeout: float = 2.0) -> bool:
    try:
        r = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout)
        return r.status_code == 200
    except Exception:  # noqa: BLE001
        return False


def _install_ollama() -> dict:
    if _ollama_bin():
        return {"ok": True, "step": "install", "skipped": True, "bin": _ollama_bin()}
    cmd = "curl -fsSL https://ollama.com/install.sh | sh"
    proc = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return {
        "ok": proc.returncode == 0 and bool(_ollama_bin()),
        "step": "install",
        "returncode": proc.returncode,
        "stderr_tail": (proc.stderr or "")[-500:],
        "bin": _ollama_bin(),
    }


def _start_serve(base_url: str, log_path: str = "ollama_serve.log") -> dict:
    if _api_up(base_url):
        return {"ok": True, "step": "serve", "skipped": True, "base_url": base_url}
    env = os.environ.copy()
    # Colab GPU path for NVIDIA libs (harmless elsewhere)
    nvidia = "/usr/lib64-nvidia"
    if Path(nvidia).exists():
        env["LD_LIBRARY_PATH"] = f"{nvidia}:{env.get('LD_LIBRARY_PATH', '')}"
    env.setdefault("OLLAMA_HOST", "127.0.0.1:11434")
    with open(log_path, "ab") as log:
        subprocess.Popen(
            ["ollama", "serve"],
            stdout=log,
            stderr=subprocess.STDOUT,
            env=env,
            start_new_session=True,
        )
    for _ in range(30):
        time.sleep(1)
        if _api_up(base_url):
            return {"ok": True, "step": "serve", "base_url": base_url, "log": log_path}
    return {"ok": False, "step": "serve", "error": "API not up", "log": log_path}


def _pull_model(model: str) -> dict:
    proc = subprocess.run(
        ["ollama", "pull", model],
        capture_output=True,
        text=True,
        timeout=1800,
    )
    return {
        "ok": proc.returncode == 0,
        "step": "pull",
        "model": model,
        "returncode": proc.returncode,
        "stderr_tail": (proc.stderr or "")[-400:],
    }


def ensure_ollama(
    *,
    model: str = "qwen2.5:7b",
    base_url: str = "http://127.0.0.1:11434",
    pull: bool = True,
) -> dict:
    """Install binary if needed, start `ollama serve`, optionally pull model."""
    steps = []
    inst = _install_ollama()
    steps.append(inst)
    if not inst.get("ok"):
        return {"ok": False, "in_colab": _in_colab(), "steps": steps}

    serve = _start_serve(base_url)
    steps.append(serve)
    if not serve.get("ok"):
        return {"ok": False, "in_colab": _in_colab(), "steps": steps, "base_url": base_url}

    if pull:
        pulled = _pull_model(model)
        steps.append(pulled)
        if not pulled.get("ok"):
            return {
                "ok": False,
                "in_colab": _in_colab(),
                "steps": steps,
                "base_url": base_url,
                "model": model,
            }

    tags_ok = _api_up(base_url)
    return {
        "ok": tags_ok,
        "in_colab": _in_colab(),
        "base_url": base_url,
        "model": model,
        "steps": steps,
    }


if __name__ == "__main__":
    import json

    print(json.dumps(ensure_ollama(), indent=2))
