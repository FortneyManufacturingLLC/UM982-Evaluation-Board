#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Export the UM982eb solder-mask/copper/silkscreen layers as a textured GLB overlay.

KiCad's GLB exporter emits the board substrate and 3D component models, but not the
solder-mask openings (exposed copper), silkscreen artwork or drill holes.  This helper
renders the actual KiCad layers of ``kicad/um982eb.kicad_pcb`` and packs them into
``models/um982eb_surface.glb`` as top and bottom textured overlays aligned with the
evaluation-board GLB (x/z board coordinates, top surface at y = 1.6 mm).

The board is KiCad 9 format.  With KiCad 9's ``kicad-cli`` it plots the board directly;
only when a legacy KiCad 8 CLI is the one installed does it make a temporary
KiCad 8-compatible copy (the geometry/text format consumed here is unchanged).

Requirements: kicad-cli (KiCad 8/9; KiCad 9 preferred), PyMuPDF, Pillow, NumPy.

Run from anywhere:
    python tools/export_um982eb_surfaces.py
"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
SRC_BOARD = ROOT / "kicad" / "um982eb.kicad_pcb"
OUT_GLB = MODELS / "um982eb_surface.glb"

BOARD_W, BOARD_H, BOARD_R = 71.08, 45.47, 2.54
# KiCad 9's GLB exporter emits the evaluation-board substrate with its bottom
# at y=0 and top at y=1.51 mm (the nominal 1.6 mm stackup minus mask/copper).
# Keep the textured overlay and plated barrels flush with the actual exported
# geometry so holes and silkscreen don't float or shift in perspective.
BOARD_TOP = 1.51
BOARD_BOTTOM = 0.0
OVERLAY_TOP_Y = BOARD_TOP + 0.004
OVERLAY_BOTTOM_Y = BOARD_BOTTOM - 0.004
TEX_W = 3072
TEX_H = round(TEX_W * BOARD_H / BOARD_W)

# sRGB colours for the composited board surface
COL_BASE = (38, 104, 68)
COL_GOLD = (212, 168, 82)
COL_SILK = (242, 242, 232)


def find_kicad_cli() -> str:
    local = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.environ.get("KICAD_CLI"),
        shutil.which("kicad-cli"),
        os.path.join(local, r"Programs\KiCad\10.0\bin\kicad-cli.exe") if local else None,
        os.path.join(local, r"Programs\KiCad\9.0\bin\kicad-cli.exe") if local else None,
        r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe",
        r"C:\Program Files\KiCad\8.0\bin\kicad-cli.exe",
        "/usr/bin/kicad-cli",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    raise SystemExit("kicad-cli not found (set KICAD_CLI)")


def run(cmd: list[str], **kw):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("command failed:\n  " + " ".join(cmd) + "\n" + res.stdout + res.stderr)
    return res


def cli_major(cli: str) -> int:
    try:
        out = run([cli, "version"]).stdout.strip().splitlines()[0].strip()
    except Exception:
        return 8
    m = re.match(r"(\d+)", out)
    return int(m.group(1)) if m else 8


def write_kicad8_board(path: Path):
    """Write a KiCad 8-readable copy of the KiCad 9 board for legacy kicad-cli 8."""
    s = SRC_BOARD.read_text(encoding="utf-8")
    s = s.replace("(version 20241229)", "(version 20240108)", 1)
    s = s.replace('(generator_version "9.0")', '(generator_version "8.0")', 1)
    # KiCad 9-only setup/footprint tokens (not relevant to layer plotting here).
    s = re.sub(r"\s*\(tenting[^\n]*\)", "", s)
    s = re.sub(r"\s*\(embedded_fonts [^\n]*\)", "", s)
    path.write_text(s, encoding="utf-8", newline="\n")


def whitened_svg(svg_path: Path) -> Path:
    """Make all plotted fills/strokes opaque white for clean alpha-mask rasterizing."""
    s = svg_path.read_text(encoding="utf-8")
    s = re.sub(r"fill:#[0-9A-Fa-f]+", "fill:#ffffff", s)
    s = re.sub(r"fill-opacity:[0-9.]+", "fill-opacity:1.0", s)
    s = re.sub(r"stroke:#[0-9A-Fa-f]+", "stroke:#ffffff", s)
    s = re.sub(r"stroke-opacity:[0-9.]+", "stroke-opacity:1.0", s)
    out = svg_path.with_suffix(".white.svg")
    out.write_text(s, encoding="utf-8")
    return out


def svg_bounds(svg_path: Path):
    s = svg_path.read_text(encoding="utf-8")
    xs, ys = [], []
    for m in re.finditer(r"[ML]\s*(-?[\d.]+)\s+(-?[\d.]+)", s):
        xs.append(float(m.group(1)))
        ys.append(float(m.group(2)))
    return min(xs), min(ys), max(xs), max(ys)


def render_alpha(svg_white: Path, bounds, target_w: int, target_h: int):
    import fitz
    import numpy as np
    from PIL import Image

    ex0, ey0, ex1, ey1 = bounds
    scale = target_w / (ex1 - ex0)
    doc = fitz.open(str(svg_white))
    page = doc[0]
    zoom = scale * 25.4 / 72.0
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=True)
    arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, 3]
    left = round(ex0 * scale)
    top = round(ey0 * scale)
    crop = Image.fromarray(arr, "L").crop((left, top, left + target_w, top + target_h))
    if crop.size != (target_w, target_h):
        crop = crop.resize((target_w, target_h), Image.LANCZOS)
    return np.asarray(crop, dtype=np.float32) / 255.0


def parse_excellon(path: Path, holes: list):
    tool = None
    tools = {}
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m:
            tools["T" + m.group(1)] = float(m.group(2))
            continue
        m = re.match(r"^(T\d+)$", line)
        if m:
            tool = m.group(1)
            continue
        m = re.match(r"^X(-?[\d.]+)Y(-?[\d.]+)$", line)
        if m and tool in tools:
            # Excellon Y is up; board/viewer z increases with KiCad board Y.
            holes.append((float(m.group(1)), -float(m.group(2)), tools[tool]))


def hole_alpha(holes, target_w: int, target_h: int, bounds):
    """Rasterise transparent drill cut-outs directly in board coordinates.

    The rendered SVG page has a small KiCad export margin (``bounds`` starts at
    ~0.3 mm), but ``render_alpha`` crops that margin away so texture pixel (0,0)
    corresponds to board coordinate (0,0).  Drill files are already in board
    coordinates, so they must be scaled directly (not shifted by ``bounds``).
    Supersampling keeps the alpha-tested hole rims smooth at close zoom.
    """
    from PIL import Image, ImageDraw
    import numpy as np

    ex0, ey0, ex1, ey1 = bounds
    scale = target_w / (ex1 - ex0)
    ss = 2
    sw, sh = target_w * ss, target_h * ss
    im = Image.new("L", (sw, sh), 0)
    draw = ImageDraw.Draw(im)
    for x, y, dia in holes:
        bx = x * scale * ss
        by = y * scale * ss
        r = max(1.0, dia / 2.0 * scale * ss)
        draw.ellipse((bx - r, by - r, bx + r, by + r), fill=255)
    im = im.resize((target_w, target_h), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255.0


def composite(silk, mask, holes_mask, w, h):
    """RGB layer art + alpha=0 at real board cutouts (holes are not painted dark)."""
    import numpy as np
    from PIL import Image

    out = np.empty((h, w, 3), dtype=np.float32)
    out[:] = np.array(COL_BASE, dtype=np.float32)
    a = mask[..., None]
    out = out * (1.0 - a) + np.array(COL_GOLD, dtype=np.float32) * a
    a = silk[..., None]
    out = out * (1.0 - a) + np.array(COL_SILK, dtype=np.float32) * a
    alpha = np.clip((1.0 - holes_mask) * 255.0, 0.0, 255.0)
    rgba = np.dstack([np.clip(out, 0, 255), alpha]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def rounded_rect_pts(x0, x1, z0, z1, r, n=10):
    import math
    pts = []
    corners = [(x1 - r, z0 + r, -90, 0), (x1 - r, z1 - r, 0, 90),
               (x0 + r, z1 - r, 90, 180), (x0 + r, z0 + r, 180, 270)]
    for cx, cz, a0, a1 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def face_mesh(points, y, hint_y, uv_fn):
    """Triangulate a convex x/z polygon as a fan facing +Y or -Y."""
    import math
    cx = sum(p[0] for p in points) / len(points)
    cz = sum(p[1] for p in points) / len(points)
    pos, norm, uv = [], [], []
    center = (cx, y, cz)

    def add(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        if ny * hint_y < 0:
            b, c = c, b
            nx, ny, nz = -nx, -ny, -nz
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        for v in (a, b, c):
            pos.extend([v[0] * 0.001, v[1] * 0.001, v[2] * 0.001])
            norm.extend([nx / ln, ny / ln, nz / ln])
            uv.extend(uv_fn(v[0], v[2]))

    for i in range(len(points)):
        x0, z0 = points[i]
        x1, z1 = points[(i + 1) % len(points)]
        add(center, (x0, y, z0), (x1, y, z1))
    return pos, norm, uv


def barrel_mesh(pth_holes):
    """Inward-facing plated copper barrel walls for PTH holes (skip 0.32 mm vias)."""
    import math
    pos, norm = [], []
    for hx, hz, dia in pth_holes:
        if dia <= 0.4:
            continue
        r = max(0.15, dia / 2.0 - 0.012)
        sides = 16
        ring = [(hx + r * math.cos(2 * math.pi * i / sides),
                 hz + r * math.sin(2 * math.pi * i / sides)) for i in range(sides)]
        def add_tri(a, b, c, inward):
            ux, uy, uz = b[0]-a[0], b[1]-a[1], b[2]-a[2]
            vx, vy, vz = c[0]-a[0], c[1]-a[1], c[2]-a[2]
            nx, ny, nz = uy*vz-uz*vy, uz*vx-ux*vz, ux*vy-uy*vx
            if nx*inward[0] + ny*inward[1] + nz*inward[2] < 0:
                b, c = c, b
                nx, ny, nz = -nx, -ny, -nz
            ln = math.sqrt(nx*nx + ny*ny + nz*nz) or 1.0
            for v in (a, b, c):
                pos.extend([v[0] * 0.001, v[1] * 0.001, v[2] * 0.001])
                norm.extend([nx / ln, ny / ln, nz / ln])
        for i in range(sides):
            x0, z0 = ring[i]
            x1, z1 = ring[(i + 1) % sides]
            am = 2 * math.pi * (i + 0.5) / sides
            inward = (-math.cos(am), 0.0, -math.sin(am))
            b0, b1 = (x0, BOARD_BOTTOM + 0.004, z0), (x1, BOARD_BOTTOM + 0.004, z1)
            t0, t1 = (x0, BOARD_TOP, z0), (x1, BOARD_TOP, z1)
            add_tri(b0, b1, t1, inward)
            add_tri(b0, t1, t0, inward)
    return pos, norm


def write_surface_glb(path: Path, top_png: bytes, bottom_png: bytes, barrels=([], [])):
    """Write a GLB with top/bottom textured overlay meshes aligned to um982eb.glb."""
    outline = rounded_rect_pts(0.0, BOARD_W, 0.0, BOARD_H, BOARD_R, n=10)
    def uv_fn(x, z):
        return ((x - 0.0) / BOARD_W, (z - 0.0) / BOARD_H)
    top_pos, top_norm, top_uv = face_mesh(outline, OVERLAY_TOP_Y, 1.0, uv_fn)
    bot_pos, bot_norm, bot_uv = face_mesh(outline, OVERLAY_BOTTOM_Y, -1.0, uv_fn)

    binary = bytearray()
    buffer_views = []
    accessors = []

    def add_accessor(values, comps, type_name, minmax=False):
        arr = struct.pack("<%df" % len(values), *values)
        while len(binary) % 4:
            binary.append(0)
        off = len(binary)
        binary.extend(arr)
        bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(arr), "target": 34962})
        acc = {"bufferView": bv, "componentType": 5126, "count": len(values) // comps, "type": type_name}
        if minmax:
            acc["min"] = [min(values[k::comps]) for k in range(comps)]
            acc["max"] = [max(values[k::comps]) for k in range(comps)]
        ai = len(accessors)
        accessors.append(acc)
        return ai

    def add_image(png_bytes):
        while len(binary) % 4:
            binary.append(0)
        off = len(binary)
        binary.extend(png_bytes)
        bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(png_bytes)})
        return bv

    top_attrs = {
        "POSITION": add_accessor(top_pos, 3, "VEC3", True),
        "NORMAL": add_accessor(top_norm, 3, "VEC3"),
        "TEXCOORD_0": add_accessor(top_uv, 2, "VEC2"),
    }
    bot_attrs = {
        "POSITION": add_accessor(bot_pos, 3, "VEC3", True),
        "NORMAL": add_accessor(bot_norm, 3, "VEC3"),
        "TEXCOORD_0": add_accessor(bot_uv, 2, "VEC2"),
    }
    top_img = add_image(top_png)
    bot_img = add_image(bottom_png)
    barrel_pos, barrel_norm = barrels
    barrel_attrs = None
    if barrel_pos:
        barrel_attrs = {
            "POSITION": add_accessor(barrel_pos, 3, "VEC3", True),
            "NORMAL": add_accessor(barrel_norm, 3, "VEC3"),
        }

    gltf = {
        "asset": {"version": "2.0", "generator": "FortneyMFG UM982eb surface exporter"},
        "scene": 0,
        "scenes": [{"nodes": [0, 1, 2] if barrel_attrs else [0, 1]}],
        "nodes": [
            {"name": "eval_surface_top", "mesh": 0},
            {"name": "eval_surface_bottom", "mesh": 1},
        ] + ([{"name": "eval_barrels", "mesh": 2}] if barrel_attrs else []),
        "meshes": [
            {"name": "eval_surface_top", "primitives": [
                {"attributes": top_attrs, "material": 0, "mode": 4}]},
            {"name": "eval_surface_bottom", "primitives": [
                {"attributes": bot_attrs, "material": 1, "mode": 4}]},
        ] + ([{"name": "eval_barrels", "primitives": [
            {"attributes": barrel_attrs, "material": 2, "mode": 4}]}] if barrel_attrs else []),
        "materials": [
            {"name": "eval_surface_top_mat", "alphaMode": "MASK", "alphaCutoff": 0.5,
             "pbrMetallicRoughness": {
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0], "baseColorTexture": {"index": 0},
                "metallicFactor": 0.05, "roughnessFactor": 0.62}},
            {"name": "eval_surface_bottom_mat", "alphaMode": "MASK", "alphaCutoff": 0.5,
             "pbrMetallicRoughness": {
                "baseColorFactor": [1.0, 1.0, 1.0, 1.0], "baseColorTexture": {"index": 1},
                "metallicFactor": 0.05, "roughnessFactor": 0.62}},
            {"name": "eval_barrel_copper", "pbrMetallicRoughness": {
                "baseColorFactor": [0.68, 0.39, 0.12, 1.0],
                "metallicFactor": 0.85, "roughnessFactor": 0.36}},
        ],
        "textures": [
            {"source": 0, "sampler": 0},
            {"source": 1, "sampler": 0},
        ],
        "samplers": [{"magFilter": 9729, "minFilter": 9729, "wrapS": 33071, "wrapT": 33071}],
        "images": [
            {"name": "um982eb_surface_top", "mimeType": "image/png", "bufferView": top_img},
            {"name": "um982eb_surface_bottom", "mimeType": "image/png", "bufferView": bot_img},
        ],
        "accessors": accessors,
        "bufferViews": buffer_views,
        "buffers": [{"byteLength": len(binary)}],
    }
    while len(binary) % 4:
        binary.append(0)
    gltf["buffers"][0]["byteLength"] = len(binary)
    raw_json = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    raw_json += b" " * ((4 - len(raw_json) % 4) % 4)
    total = 12 + 8 + len(raw_json) + 8 + len(binary)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(raw_json), 0x4E4F534A) + raw_json
    out += struct.pack("<II", len(binary), 0x004E4942) + binary
    path.write_bytes(out)


def main():
    import numpy as np
    from PIL import Image

    cli = find_kicad_cli()
    MODELS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="um982eb-surface-") as td:
        tmp = Path(td)
        if cli_major(cli) >= 9:
            board = SRC_BOARD
        else:
            board = tmp / "um982eb_k8.kicad_pcb"
            write_kicad8_board(board)

        layers = {"fsilk": "F.SilkS", "bsilk": "B.SilkS", "fmask": "F.Mask",
                  "bmask": "B.Mask", "edge": "Edge.Cuts"}
        svgs = {}
        for key, layer in layers.items():
            out = tmp / f"{key}.svg"
            run([cli, "pcb", "export", "svg", "--layers", layer, "--page-size-mode", "2",
                 "--exclude-drawing-sheet", "--output", str(out), str(board)])
            svgs[key] = whitened_svg(out)

        bounds = svg_bounds(svgs["edge"])
        ex0, ey0, ex1, ey1 = bounds
        if abs((ex1 - ex0) - BOARD_W) > 0.05 or abs((ey1 - ey0) - BOARD_H) > 0.05:
            raise SystemExit(f"unexpected edge bounds {bounds} for {BOARD_W} x {BOARD_H} mm board")

        # Drill hits (plated + non-plated) for hole shading.
        drill_dir = tmp / "drill"
        drill_dir.mkdir()
        run([cli, "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute",
             "--excellon-units", "mm", "--excellon-separate-th", "--output", str(drill_dir) + os.sep,
             str(board)])
        holes = []
        pth_holes = []
        for drl in sorted(drill_dir.glob("*.drl")):
            is_npth = "NPTH" in drl.name.upper()
            target = [] if is_npth else pth_holes
            parse_excellon(drl, target)
            holes.extend(target)
        if not holes:
            raise SystemExit("no drill holes found")
        pth_cutouts = [h for h in pth_holes if h[2] > 0.4]

        m_fsilk = render_alpha(svgs["fsilk"], bounds, TEX_W, TEX_H)
        m_fmask = render_alpha(svgs["fmask"], bounds, TEX_W, TEX_H)
        m_bsilk = render_alpha(svgs["bsilk"], bounds, TEX_W, TEX_H)
        m_bmask = render_alpha(svgs["bmask"], bounds, TEX_W, TEX_H)
        # Only the 78 component/mounting drills are actually cut out of the board
        # substrate GLB; vias (0.32 mm) stay untouched in the overlay instead of
        # being painted as black dots.
        cutout_holes = [h for h in holes if h[2] > 0.4]
        m_holes = hole_alpha(cutout_holes, TEX_W, TEX_H, bounds)

        top = composite(m_fsilk, m_fmask, m_holes, TEX_W, TEX_H)
        bottom = composite(m_bsilk, m_bmask, m_holes, TEX_W, TEX_H)
        import io
        top_bytes = io.BytesIO(); top.save(top_bytes, format="PNG", optimize=True)
        bot_bytes = io.BytesIO(); bottom.save(bot_bytes, format="PNG", optimize=True)
        barrels = barrel_mesh(pth_holes)
        write_surface_glb(OUT_GLB, top_bytes.getvalue(), bot_bytes.getvalue(), barrels)
        print("wrote", OUT_GLB.relative_to(ROOT), f"{OUT_GLB.stat().st_size / 1e6:.2f} MB",
              f"({TEX_W}x{TEX_H} RGBA textures, {len(holes)} holes, {len(pth_cutouts)} copper barrels)")


if __name__ == "__main__":
    main()
