"""Export architecture diagram notes + Mermaid source copy for D6."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def main() -> None:
    mmd = (DOCS / "architecture.mmd").read_text(encoding="utf-8")
    out_md = DOCS / "architecture_export.md"
    out_md.write_text(
        "# CareCall architecture (D6 source)\n\n"
        "Open in https://mermaid.live or import into draw.io.\n\n"
        "```mermaid\n" + mmd.strip() + "\n```\n",
        encoding="utf-8",
    )
    html = DOCS / "architecture.html"
    html.write_text(
        "<!doctype html><html><body><h1>CareCall D6</h1>"
        "<pre class='mermaid'>\n"
        + mmd
        + "\n</pre>"
        "<script type='module'>import mermaid from "
        "'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';"
        "mermaid.initialize({startOnLoad:true});</script></body></html>",
        encoding="utf-8",
    )
    print("wrote", out_md)
    print("wrote", html)

    png = DOCS / "architecture.png"
    try:
        mmdc = shutil.which("mmdc")
        if mmdc:
            cmd = [mmdc, "-i", str(DOCS / "architecture.mmd"), "-o", str(png), "-b", "white", "-s", "2"]
        else:
            cmd = [
                "npx",
                "--yes",
                "@mermaid-js/mermaid-cli@11",
                "-i",
                str(DOCS / "architecture.mmd"),
                "-o",
                str(png),
                "-b",
                "white",
                "-s",
                "2",
            ]
        subprocess.run(cmd, check=True, cwd=ROOT)
        print("wrote", png)
    except Exception as e:
        print("PNG export skipped:", e)
        print("PNG export skipped. Open docs/architecture.mmd on mermaid.live → Export PNG for LMS.")


if __name__ == "__main__":
    main()
