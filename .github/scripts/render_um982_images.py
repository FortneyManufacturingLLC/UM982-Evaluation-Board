#!/usr/bin/env python3
"""Render UM982eb carrier-board example images.

Run with a Python that can import KiCad's `pcbnew` module (system python3 with
KiCad installed, or KiCad's bundled Python on Windows) and with `kicad-cli`
available on PATH (or via the KICAD_CLI environment variable).

Writes:
  images/carrier_footprint_3d.png       female-header carrier footprint, bare
  images/carrier_mounted_3d.png         eval board mounted on that carrier
  images/carrier_direct_solder_3d.png   direct-solder carrier footprint, bare
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import pcbnew
except Exception as exc:  # pragma: no cover
    sys.exit("pcbnew is required (run with KiCad's Python or system Python with KiCad installed): %s" % exc)

ROOT = Path(__file__).resolve().parents[2]
IMAGES_DIR = Path(os.environ.get("IMAGES_DIR", str(ROOT / "images"))).resolve()
IMAGES_DIR.mkdir(parents=True, exist_ok=True)
KICAD_CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or "kicad-cli"
EVAL_STEP = (ROOT / "reports" / "um982eb_3d.step").resolve().as_posix()
CARRIER_PRETTY = ROOT / "carrier-footprints" / "UM982EB_Carrier.pretty"
CARRIER_3D = ROOT / "carrier-footprints" / "3d"


def mm(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True)


def make_demo_project(tmp: Path, mode: str, mounted: bool):
    """Build a 96 x 66 mm demo carrier PCB using one of the carrier footprints."""
    proj = tmp / f"project_{mode}_{'mounted' if mounted else 'bare'}"
    proj.mkdir(parents=True, exist_ok=True)
    shutil.copytree(CARRIER_3D, proj / "3d")
    lib = proj / "demo.pretty"
    lib.mkdir()
    (lib / "MountHole.kicad_mod").write_text(
        '''(footprint "MountHole" (version 20241229) (generator "demo") (layer "F.Cu")
  (attr exclude_from_pos_files exclude_from_bom)
  (pad "" np_thru_hole circle (at 0 0) (size 3.2 3.2) (drill 3.2) (layers "*.Cu" "*.Mask"))
  (fp_circle (center 0 0) (end 2.1 0) (stroke (width 0.15) (type solid)) (fill none) (layer "F.SilkS"))
)
''',
        encoding="utf-8",
    )
    zoff = 6.5 if mode == "female" else 2.5
    (lib / "EvalModel.kicad_mod").write_text(
        f'''(footprint "EvalModel" (version 20241229) (generator "demo") (layer "F.Cu")
  (attr exclude_from_pos_files exclude_from_bom)
  (pad "" np_thru_hole circle (at 0 0) (size 0.2 0.2) (drill 0.2) (layers "*.Cu" "*.Mask") (solder_mask_margin 0))
  (model "{EVAL_STEP}"
    (offset (xyz -35.54 22.735 {zoff}))
    (scale (xyz 1 1 1))
    (rotate (xyz 0 0 0))
  )
)
''',
        encoding="utf-8",
    )

    W, H, R = 96.0, 66.0, 4.0
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)

    def add_line(p1, p2, layer=pcbnew.Edge_Cuts, w=0.15):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(mm(*p1)); s.SetEnd(mm(*p2)); s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w))
        board.Add(s)

    def arc_pts(cx, cy, a0, a1, n=16):
        return [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + R * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    pts = []
    pts += arc_pts(W - R, R, -90, 0)
    pts += arc_pts(W - R, H - R, 0, 90)
    pts += arc_pts(R, H - R, 90, 180)
    pts += arc_pts(R, R, 180, 270)
    for i in range(len(pts)):
        add_line(pts[i], pts[(i + 1) % len(pts)])

    def load_fp(lib_path, name):
        fp = pcbnew.FootprintLoad(str(lib_path), name)
        if fp is None:
            raise RuntimeError("cannot load footprint " + name)
        return fp

    fpname = "UM982EB-CAR-F2x14-S-H-H-DBGN" if mode == "female" else "UM982EB-CAR-H2x14-S-H-H-DBGN"
    fp = load_fp(CARRIER_PRETTY, fpname)
    board.Add(fp)
    fp.SetPosition(mm(48.0, 33.0))
    try:
        fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    except Exception:
        pass
    for (x, y) in [(6, 6), (90, 6), (6, 60), (90, 60)]:
        mh = load_fp(lib, "MountHole"); board.Add(mh); mh.SetPosition(mm(x, y))

    def text(txt, x, y, size=1.6, layer=pcbnew.F_SilkS, thick=0.25):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(txt); t.SetPosition(mm(x, y)); t.SetLayer(layer)
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
        t.SetTextThickness(pcbnew.FromMM(thick))
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
        board.Add(t)

    if mode == "female":
        ident = "UM982EB-CAR-F2x14-S-H-H-DBGN"
        sub = "71.08 x 45.47 mm  |  LCSC C5301796 SMT standoffs + C22436146 2x14 female"
    else:
        ident = "UM982EB-CAR-H2x14-S-H-H-DBGN"
        sub = "71.08 x 45.47 mm  |  LCSC C5301786 SMT standoffs + direct-solder J6 + 6.5 mm J5/J7 antenna holes"
    text(ident, 48.0, 4.6, size=1.5, thick=0.25)
    text(sub, 48.0, 62.5, size=1.05, thick=0.16)
    if mounted:
        em = load_fp(lib, "EvalModel"); board.Add(em); em.SetPosition(mm(48.0, 33.0))
    out = proj / "carrier_demo.kicad_pcb"
    pcbnew.SaveBoard(str(out), board)
    return out


def render(board_path: Path, out_png: Path):
    run([
        KICAD_CLI, "pcb", "render",
        "--width", "2200", "--height", "1400",
        "--side", "top", "--quality", "high", "--background", "opaque",
        "--floor", "--perspective", "--rotate", "-51,0,-24", "--zoom", "0.84",
        "-o", str(out_png), str(board_path),
    ])


def main():
    with tempfile.TemporaryDirectory(prefix="um982-carrier-") as td:
        tmp = Path(td)
        jobs = [
            ("female", False, "carrier_footprint_3d.png"),
            ("female", True, "carrier_mounted_3d.png"),
            ("solder", False, "carrier_direct_solder_3d.png"),
        ]
        for mode, mounted, name in jobs:
            board_path = make_demo_project(tmp, mode, mounted)
            render(board_path, IMAGES_DIR / name)
    print("Rendered carrier examples into", IMAGES_DIR)


if __name__ == "__main__":
    main()
