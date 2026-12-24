#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Verify UM982eb surface/hole/barrel layer registration.

Checks that the alpha-tested drill cut-outs in ``um982eb_surface.glb`` are
centred on the actual holes in the KiCad-exported evaluation-board GLB, and
that the copper barrel walls and top/bottom overlay planes sit at the exported
substrate heights.  Run after ``export_um982eb_surfaces.py``.
"""
from __future__ import annotations

import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
BOARD_W, BOARD_H = 71.08, 45.47


def load_glb(path: Path):
    data = path.read_bytes()
    magic, _ver, _total = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise SystemExit(f"not GLB: {path}")
    off = 12
    doc, binary = None, b""
    while off < len(data):
        length, ctype = struct.unpack_from("<II", data, off)
        off += 8
        chunk = data[off:off + length]
        off += length
        if ctype == 0x4E4F534A:
            doc = json.loads(chunk.decode("utf-8"))
        elif ctype == 0x004E4942:
            binary = chunk
    return doc, binary


def node_positions(doc, binary, node_idx: int):
    """Return world-space positions (metres) for all primitives under a node."""
    nodes = doc["nodes"]
    out = []

    def mat_from_node(n):
        t = n.get("translation", [0, 0, 0])
        s = n.get("scale", [1, 1, 1])
        q = n.get("rotation", [0, 0, 0, 1])
        x, y, z, w = q
        xx, yy, zz, xy, xz, yz, wx, wy, wz = x * x, y * y, z * z, x * y, x * z, y * z, w * x, w * y, w * z
        return np.array([
            [(1 - 2 * (yy + zz)) * s[0], 2 * (xy + wz) * s[0], 2 * (xz - wy) * s[0], 0],
            [2 * (xy - wz) * s[1], (1 - 2 * (xx + zz)) * s[1], 2 * (yz + wx) * s[1], 0],
            [2 * (xz + wy) * s[2], 2 * (yz - wx) * s[2], (1 - 2 * (xx + yy)) * s[2], 0],
            [t[0], t[1], t[2], 1],
        ])

    def walk(idx, parent):
        n = nodes[idx]
        m = parent @ mat_from_node(n)
        if "mesh" in n:
            for pr in doc["meshes"][n["mesh"]].get("primitives", []):
                if "POSITION" not in pr.get("attributes", {}):
                    continue
                acc = doc["accessors"][pr["attributes"]["POSITION"]]
                bv = doc["bufferViews"][acc["bufferView"]]
                off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
                pos = np.frombuffer(binary, dtype=np.float32, count=acc["count"] * 3, offset=off).reshape(-1, 3).astype(np.float64)
                w = pos @ m[:3, :3].T + m[3, :3]
                out.append(w)
        for ch in n.get("children", []):
            walk(ch, m)

    walk(node_idx, np.eye(4))
    return np.vstack(out) if out else np.empty((0, 3))


def find_named_node(doc, name: str):
    for i, n in enumerate(doc["nodes"]):
        if n.get("name") == name:
            return i
    return None


def main():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(("OK   " if cond else "FAIL ") + msg)
        if not cond:
            ok = False

    board_doc, board_bin = load_glb(MODELS / "um982eb.glb")
    surface_doc, surface_bin = load_glb(MODELS / "um982eb_surface.glb")

    # Find the evaluation-board substrate mesh by its overall board-sized
    # outer surface, independent of material ordering.
    board_mesh_idx = None
    board_material = None
    for n in board_doc["nodes"]:
        if "mesh" not in n:
            continue
        for pr in board_doc["meshes"][n["mesh"]].get("primitives", []):
            acc = board_doc["accessors"][pr["attributes"]["POSITION"]]
            bv = board_doc["bufferViews"][acc["bufferView"]]
            off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
            pos = np.frombuffer(board_bin, dtype=np.float32, count=acc["count"] * 3, offset=off).reshape(-1, 3) * 1000.0
            dx = float(pos[:, 0].max() - pos[:, 0].min())
            dz = float(pos[:, 2].max() - pos[:, 2].min())
            if abs(dx - BOARD_W) < 0.02 and abs(dz - BOARD_H) < 0.02:
                board_mesh_idx = n["mesh"]
                board_material = pr.get("material")
                break
        if board_mesh_idx is not None:
            break
    check(board_mesh_idx is not None, "locate evaluation-board substrate mesh")
    if board_mesh_idx is None:
        return 1

    # 50-vertex ring primitives are the 78 component/mounting drill walls.
    hole_centers = []
    max_y = 0.0
    min_y = 1e9
    for pr in board_doc["meshes"][board_mesh_idx]["primitives"]:
        if board_material is not None and pr.get("material") != board_material:
            continue
        acc = board_doc["accessors"][pr["attributes"]["POSITION"]]
        bv = board_doc["bufferViews"][acc["bufferView"]]
        off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
        pos = np.frombuffer(board_bin, dtype=np.float32, count=acc["count"] * 3, offset=off).reshape(-1, 3) * 1000.0
        if len(pos) == 50:
            mn, mx = pos.min(0), pos.max(0)
            hole_centers.append(((mn[0] + mx[0]) / 2.0, (mn[2] + mx[2]) / 2.0, (mx[0] - mn[0]) / 2.0))
        max_y = max(max_y, float(pos[:, 1].max()))
        min_y = min(min_y, float(pos[:, 1].min()))
    hole_centers = np.array(hole_centers).reshape(-1, 3)
    check(len(hole_centers) == 78, f"board GLB contains {len(hole_centers)} drill rings (expected 78)")
    board_top, board_bottom = max_y, min_y
    check(abs(board_top - 1.51) < 0.02 and abs(board_bottom) < 0.02,
          f"board substrate y range = {board_bottom:.3f}..{board_top:.3f} mm")

    # Overlay image extraction and layer heights.
    top_img = bottom_img = None
    for img in surface_doc.get("images", []):
        bv = surface_doc["bufferViews"][img["bufferView"]]
        off = bv.get("byteOffset", 0)
        arr = np.asarray(Image.open(io.BytesIO(surface_bin[off:off + bv["byteLength"]])).convert("RGBA"))
        if img.get("name", "").endswith("top"):
            top_img = arr
        elif img.get("name", "").endswith("bottom"):
            bottom_img = arr
    check(top_img is not None and bottom_img is not None, "extract top/bottom overlay textures")

    for name, expected_y, tol in (("eval_surface_top", board_top + 0.004, 0.012),
                                  ("eval_surface_bottom", board_bottom - 0.004, 0.012)):
        idx = find_named_node(surface_doc, name)
        check(idx is not None, f"locate {name} node")
        if idx is not None:
            pts = node_positions(surface_doc, surface_bin, idx)
            plane_y = float(pts[:, 1].mean() * 1000.0)
            check(abs(plane_y - expected_y) < tol,
                  f"{name} plane y = {plane_y:.4f} mm (expected {expected_y:.4f} mm)")

    # Alpha cut-out registration against actual board hole centers.
    for label, img in (("top", top_img), ("bottom", bottom_img)):
        if img is None:
            continue
        h, w = img.shape[:2]
        mask = (img[:, :, 3] < 128).astype(np.float64)
        errs = []
        area_ratios = []
        sx, sy = w / BOARD_W, h / BOARD_H
        for hx, hz, r in hole_centers:
            rm = r + 0.45
            x0, x1 = max(0, int((hx - rm) * sx)), min(w, int((hx + rm) * sx) + 2)
            y0, y1 = max(0, int((hz - rm) * sy)), min(h, int((hz + rm) * sy) + 2)
            patch = mask[y0:y1, x0:x1]
            yy, xx = np.mgrid[y0:y1, x0:x1]
            area = patch.sum()
            if area < 4:
                errs.append(9.0)
                continue
            cx = (patch * xx).sum() / area
            cy = (patch * yy).sum() / area
            errs.append(float(np.hypot(cx / sx - hx, cy / sy - hz)))
            area_ratios.append(area / (np.pi * (r * sx) * (r * sy)))
        max_err = max(errs) if errs else 9.0
        mean_err = float(np.mean(errs)) if errs else 9.0
        check(max_err < 0.06, f"{label} overlay drill cut-outs: max centre error {max_err:.3f} mm, mean {mean_err:.3f} mm")
        if area_ratios:
            ar = np.array(area_ratios)
            check(0.82 <= ar.min() and ar.max() <= 1.18,
                  f"{label} overlay hole areas {ar.min():.2f}..{ar.max():.2f} × nominal")

    # Copper barrels: each barrel must be concentric with a board hole and span the board thickness.
    barrel_idx = find_named_node(surface_doc, "eval_barrels")
    check(barrel_idx is not None, "locate eval_barrels node")
    if barrel_idx is not None:
        pts = node_positions(surface_doc, surface_bin, barrel_idx) * 1000.0
        tri = pts.reshape(-1, 3, 3)
        centers = tri[:, :, [0, 2]].mean(axis=1)
        # Assign each triangle to its nearest board hole; each barrel has 32 triangles.
        dist = np.linalg.norm(centers[:, None, :] - hole_centers[None, :, :2], axis=2)
        nearest = dist.argmin(axis=1)
        assigned = []
        worst = 0.0
        for hi in range(len(hole_centers)):
            sel = tri[nearest == hi]
            if len(sel) == 0:
                continue
            p = sel.reshape(-1, 3)
            cx = (p[:, 0].min() + p[:, 0].max()) / 2.0
            cz = (p[:, 2].min() + p[:, 2].max()) / 2.0
            err = float(np.hypot(cx - hole_centers[hi, 0], cz - hole_centers[hi, 1]))
            worst = max(worst, err)
            assigned.append((hi, p[:, 1].min(), p[:, 1].max()))
        check(len(assigned) == 74, f"eval_barrels contains {len(assigned)} plated barrels (expected 74)")
        check(worst < 0.02, f"copper barrel centres align with board holes (max error {worst:.4f} mm)")
        tops = [a[2] for a in assigned]
        bots = [a[1] for a in assigned]
        check(abs(max(tops) - board_top) < 0.03 and abs(min(bots) - board_bottom) < 0.03,
              f"copper barrels span y = {min(bots):.3f}..{max(tops):.3f} mm (board {board_bottom:.3f}..{board_top:.3f})")

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
