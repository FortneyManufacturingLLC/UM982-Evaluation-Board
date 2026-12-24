#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Export KiCad stroke-font glyphs for carrier-board silkscreen.

Run with KiCad's Python (which provides ``pcbnew``), for example:

    & "$env:LOCALAPPDATA\\Programs\\KiCad\\9.0\\bin\\python.exe" tools/export_carrier_silk_strokes.py

Writes ``models/carrier_silk_strokes.json`` containing a compact glyph map:
each printable ASCII character has its KiCad stroke-font segments at text
size 1.0 mm (coordinates in mm) plus its horizontal advance.  The viewer
asset generator composes real footprint labels (X1..X12, outline markers)
from these glyphs instead of using ad-hoc decorative silkscreen strings.
"""
from __future__ import annotations

import json
import re
import string
import sys
from pathlib import Path

try:
    import pcbnew
except Exception as exc:  # pragma: no cover
    sys.exit("pcbnew is required (run with KiCad's Python): %s" % exc)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "models" / "carrier_silk_strokes.json"
SEG_RE = re.compile(
    r"SHAPE_SEGMENT\( VECTOR2I\( (-?\d+), (-?\d+)\), VECTOR2I\( (-?\d+), (-?\d+)\), (\d+)\)"
)


def make_text(board, text, *, left=True):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pcbnew.VECTOR2I(0, 0))
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
    t.SetTextThickness(pcbnew.FromMM(0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if left else pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    return t


def text_width_mm(board, text):
    bb = make_text(board, text, left=True).GetBoundingBox()
    return bb.GetWidth() / 1e6


def glyph_segments(board, ch):
    t = make_text(board, ch, left=True)
    raw = t.GetEffectiveTextShape(True).Format()
    segs = []
    for m in SEG_RE.finditer(raw):
        x1, y1, x2, y2, _w = (int(v) / 1e6 for v in m.groups())
        segs.append([round(x1, 4), round(y1, 4), round(x2, 4), round(y2, 4)])
    return segs


def main():
    board = pcbnew.BOARD()
    chars = "".join(chr(i) for i in range(32, 127))
    glyphs = {}
    missing = []
    for ch in chars:
        segs = glyph_segments(board, ch)
        w1 = text_width_mm(board, ch)
        w2 = text_width_mm(board, ch + ch)
        advance = round(w2 - w1, 4)
        if advance <= 0:
            # Some punctuation glyphs can be wider than one cell; fall back to
            # a sensible proportional advance derived from the bounding box.
            advance = round(max(0.4, w1 - 0.15), 4)
            if ch == " ":
                advance = 0.7619
            missing.append((ch, advance))
        glyphs[ch] = {
            "advance": advance,
            "segs": segs,
        }
    payload = {
        "generator": "KiCad %s pcbnew stroke font" % pcbnew.GetBuildVersion(),
        "units": "mm",
        "note": "Glyph strokes at text size 1.0 mm; [x1,y1,x2,y2] relative to glyph origin.",
        "glyphs": glyphs,
    }
    OUT.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=True) + "\n",
                   encoding="utf-8", newline="\n")
    total = sum(len(g["segs"]) for g in glyphs.values())
    print("wrote", OUT.relative_to(ROOT), len(glyphs), "glyphs /", total, "segments")
    if missing:
        print("fallback advances:", missing)


if __name__ == "__main__":
    main()
