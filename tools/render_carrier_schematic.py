#!/usr/bin/env python3
"""Render the carrier reference schematic to images/carrier_schematic.png.

Requires kicad-cli (KiCad 8 or 9) and PyMuPDF.  The schematic is exported to a
temporary PDF with kicad-cli, then rasterized to a 2200 px wide PNG with
PyMuPDF so the output is crisp and self-contained for the README.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import pymupdf as fitz
except ImportError:  # older PyMuPDF releases
    import fitz  # type: ignore

ROOT = Path(__file__).resolve().parents[1]
SCHEMATIC = ROOT / "carrier-footprints" / "UM982EB_Carrier.kicad_sch"
DEFAULT_OUT = ROOT / "images" / "carrier_schematic.png"


def find_kicad_cli() -> str:
    env = os.environ.get("KICAD_CLI")
    if env:
        return env
    found = shutil.which("kicad-cli")
    if found:
        return found
    candidates = [
        r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe",
        r"C:\Program Files\KiCad\8.0\bin\kicad-cli.exe",
        "/usr/bin/kicad-cli",
        "/usr/local/bin/kicad-cli",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    raise SystemExit("kicad-cli not found; install KiCad or set KICAD_CLI")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--schematic", type=Path, default=SCHEMATIC)
    ap.add_argument("--output", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--width", type=int, default=2200)
    args = ap.parse_args()

    sch = args.schematic.resolve()
    out = args.output.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    cli = find_kicad_cli()

    with tempfile.TemporaryDirectory(prefix="um982-carrier-sch-") as td:
        pdf = Path(td) / "carrier_schematic.pdf"
        cmd = [cli, "sch", "export", "pdf", "-o", str(pdf), str(sch)]
        print("+", " ".join(cmd), flush=True)
        subprocess.run(cmd, check=True)
        doc = fitz.open(str(pdf))
        try:
            page = doc[0]
            zoom = args.width / page.rect.width
            pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
            pix.save(str(out))
        finally:
            doc.close()
        print(f"wrote {out} {pix.width}x{pix.height} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        sys.exit(f"carrier schematic render failed: {exc}")
