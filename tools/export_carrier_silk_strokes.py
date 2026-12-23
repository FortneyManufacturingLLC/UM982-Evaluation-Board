#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Export KiCad stroke-font outlines for the UM982EB carrier board silkscreen.

Run with a Python that can import KiCad's ``pcbnew`` module (KiCad 8 or 9), for example
the KiCad Python on Windows (adjust the version/install path):

    & 'C:\\Program Files\\KiCad\\8.0\\bin\\python.exe' tools/export_carrier_silk_strokes.py

Writes ``models/carrier_silk_strokes.json``.  Coordinates are millimetres in the
shared viewer scene (the same x/z frame as the evaluation-board GLB).  Each
stroke is ``[x1, z1, x2, z2, width]`` in millimetres.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

try:
    import pcbnew
except Exception as exc:  # pragma: no cover
    sys.exit("pcbnew is required (run with KiCad's Python): %s" % exc)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "models" / "carrier_silk_strokes.json"

# Coordinates are x/z in the evaluation-board viewer frame.  The 96 x 66 mm
# carrier is centred on the eval board: x -12.46..83.54, z -10.265..55.735.
LABELS = [
    # Top side
    dict(id="title", text="UM982EB CARRIER", x=35.54, z=-6.05, size=2.85, thick=0.42, layer="F", angle=0),
    dict(id="subtitle", text="96 x 66 mm   REV A   -   EVALUATION BOARD MOUNT", x=35.54, z=-2.45, size=0.88, thick=0.15, layer="F", angle=0),
    dict(id="left_brand", text="FORTNEYMFG", x=-6.45, z=22.735, size=1.55, thick=0.24, layer="F", angle=90),
    dict(id="left_small", text="OPEN HARDWARE", x=-9.45, z=22.735, size=0.72, thick=0.12, layer="F", angle=90),
    dict(id="right_iface", text="J6  2x14 / 2x10  P2.0", x=77.2, z=22.735, size=1.12, thick=0.18, layer="F", angle=90),
    dict(id="right_license", text="CERN-OHL-S-2.0", x=80.8, z=22.735, size=0.78, thick=0.13, layer="F", angle=90),
    dict(id="bottom_left", text="UM982EB CARRIER", x=16.5, z=50.7, size=1.42, thick=0.22, layer="F", angle=0),
    dict(id="bottom_right", text="FORTNEYMFG  /  OPEN HARDWARE", x=57.5, z=50.7, size=0.92, thick=0.15, layer="F", angle=0),
    dict(id="j5_label", text="J5 ANT CLEARANCE", x=-3.25, z=13.48, size=0.62, thick=0.11, layer="F", angle=90),
    dict(id="j7_label", text="J7 ANT CLEARANCE", x=-3.25, z=30.48, size=0.62, thick=0.11, layer="F", angle=90),
    dict(id="j4_label", text="J4", x=14.6, z=0.8, size=0.78, thick=0.13, layer="F", angle=0),
    dict(id="j3_label", text="J3", x=26.4, z=0.8, size=0.78, thick=0.13, layer="F", angle=0),
    dict(id="j9_label", text="J9", x=14.6, z=44.65, size=0.78, thick=0.13, layer="F", angle=0),
    dict(id="j8_label", text="J8", x=26.4, z=44.65, size=0.78, thick=0.13, layer="F", angle=0),
    dict(id="pin1", text="1", x=65.1, z=8.0, size=0.85, thick=0.14, layer="F", angle=0),
    dict(id="fid1", text="FID1", x=-8.2, z=-5.4, size=0.62, thick=0.11, layer="F", angle=0),
    dict(id="fid2", text="FID2", x=79.0, z=-5.4, size=0.62, thick=0.11, layer="F", angle=0),
    dict(id="fid3", text="FID3", x=-8.2, z=50.8, size=0.62, thick=0.11, layer="F", angle=0),
    dict(id="x1", text="X1", x=-1.3, z=2.0, size=0.72, thick=0.12, layer="F", angle=0),
    dict(id="x2", text="X2", x=72.5, z=2.0, size=0.72, thick=0.12, layer="F", angle=0),
    dict(id="x3", text="X3", x=-1.3, z=43.5, size=0.72, thick=0.12, layer="F", angle=0),
    dict(id="x4", text="X4", x=72.5, z=43.5, size=0.72, thick=0.12, layer="F", angle=0),
    # Bottom side (mirrored so it reads correctly from the underside)
    dict(id="b_title", text="UM982EB CARRIER", x=35.54, z=17.8, size=3.1, thick=0.44, layer="B", angle=0),
    dict(id="b_sub", text="BOTTOM  REV A", x=35.54, z=21.8, size=1.0, thick=0.16, layer="B", angle=0),
    dict(id="b_brand", text="FORTNEYMFG", x=35.54, z=26.2, size=1.75, thick=0.26, layer="B", angle=0),
    dict(id="b_license", text="CERN-OHL-S-2.0", x=35.54, z=29.1, size=0.9, thick=0.14, layer="B", angle=0),
    dict(id="b_size", text="96 x 66 mm", x=35.54, z=31.4, size=0.9, thick=0.14, layer="B", angle=0),
    dict(id="b_left", text="J5", x=-5.8, z=13.48, size=0.8, thick=0.13, layer="B", angle=90, mirror=True),
    dict(id="b_left2", text="J7", x=-5.8, z=30.48, size=0.8, thick=0.13, layer="B", angle=90, mirror=True),
    dict(id="b_sn", text="S/N", x=66.0, z=50.6, size=0.82, thick=0.13, layer="B", angle=0, mirror=True),
]


def dump_text(board, item):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(item["text"])
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(item["x"]), pcbnew.FromMM(item["z"])))
    layer = pcbnew.B_SilkS if item["layer"] == "B" else pcbnew.F_SilkS
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(item["size"]), pcbnew.FromMM(item["size"])))
    t.SetTextThickness(pcbnew.FromMM(item["thick"]))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    if item.get("angle"):
        t.SetTextAngleDegrees(item["angle"])
    if (item["layer"] == "B") or item.get("mirror"):
        # Bottom-side board text is stored mirrored in board coordinates so it reads
        # normally when viewed from the underside.
        t.SetMirrored(True)
    shape = t.GetEffectiveTextShape(True)
    raw = shape.Format()
    segs = re.findall(
        r"SHAPE_SEGMENT\( VECTOR2I\( (-?\d+), (-?\d+)\), VECTOR2I\( (-?\d+), (-?\d+)\), (\d+)\)",
        raw,
    )
    out = []
    for x1, y1, x2, y2, width in segs:
        out.append([
            round(int(x1) / 1e6, 4), round(int(y1) / 1e6, 4),
            round(int(x2) / 1e6, 4), round(int(y2) / 1e6, 4),
            round(int(width) / 1e6, 4),
        ])
    return {"id": item["id"], "layer": item["layer"], "segs": out}


def main():
    board = pcbnew.BOARD()
    items = [dump_text(board, label) for label in LABELS]
    payload = {
        "generator": "KiCad %s pcbnew stroke font" % pcbnew.GetBuildVersion(),
        "units": "mm",
        "note": "x/z in the UM982eb viewer coordinate frame; [x1,z1,x2,z2,stroke_width]",
        "strokes": items,
    }
    OUT.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    total = sum(len(s["segs"]) for s in items)
    print("wrote", OUT.relative_to(ROOT), len(items), "labels /", total, "stroke segments")


if __name__ == "__main__":
    main()
