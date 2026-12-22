"""Export architecture diagram notes + Mermaid source copy for D6."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def main() -> None:
    mmd = (DOCS / "architecture.mmd").read_text(encoding="utf-8")
    # Standalone mermaid markdown for draw.io / mermaid.live paste
    out_md = DOCS / "architecture_export.md"
    out_md.write_text(
        "# CareCall architecture (D6 source)\n\n"
        "Open in https://mermaid.live or import into draw.io.\n\n"
        "```mermaid\n" + mmd.strip() + "\n```\n",
        encoding="utf-8",
    )
    # Simple HTML preview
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
    print("Manual: open architecture.html or mermaid.live → Export PNG/PDF for LMS ZIP.")


if __name__ == "__main__":
    main()
