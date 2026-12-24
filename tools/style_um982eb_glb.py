#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Give the KiCad GLB export proper component / board materials.

KiCad 9's ``pcb export glb`` can leave footprint 3D models with missing
materials and gives the substrate a mismatched green.  This post-processor
assigns practical PBR colours by reference designator using
``manufacturing/placement.csv``: black IC/header plastic, ceramic MLCCs,
dark resistors/inductors, LEDs, gold coaxial/test parts, silver modules and
a dark solder-mask green substrate matched to the textured surface overlay.

Real KiCad connector material groups (black plastic / cream PTFE / gold) are
preserved for J5/J6/J7 and U1 instead of being flattened to one colour.

Usage: python tools/style_um982eb_glb.py [--glb models/um982eb.glb]
"""
from __future__ import annotations

import argparse
import csv
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GLB = ROOT / "models" / "um982eb.glb"
PLACEMENT = ROOT / "manufacturing" / "placement.csv"

# linear-RGB material palette for the shared WebGL/glTF PBR shader
PALETTE = {
    "plastic_black": dict(color=[0.020, 0.019, 0.019], metal=0.0, rough=0.55),
    "plastic_dark": dict(color=[0.020, 0.019, 0.019], metal=0.0, rough=0.55),
    "resistor": dict(color=[0.032, 0.032, 0.036], metal=0.08, rough=0.45),
    "ceramic": dict(color=[0.34, 0.20, 0.10], metal=0.0, rough=0.55),
    "ceramic_light": dict(color=[0.42, 0.34, 0.22], metal=0.0, rough=0.55),
    "inductor": dict(color=[0.12, 0.11, 0.10], metal=0.25, rough=0.45),
    "led_white": dict(color=[0.62, 0.62, 0.56], metal=0.0, rough=0.35),
    "holder": dict(color=[0.22, 0.23, 0.25], metal=0.55, rough=0.40),
    "gold": dict(color=[0.46, 0.34, 0.010], metal=0.78, rough=0.30),
    "insulator": dict(color=[0.720, 0.700, 0.580], metal=0.0, rough=0.45),
    "silver": dict(color=[0.55, 0.57, 0.60], metal=0.85, rough=0.32),
}
BOARD_MASK = dict(color=[0.022, 0.075, 0.047], metal=0.0, rough=0.78)
LIGHT_NEUTRAL = 0.30


def read_glb(path: Path):
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2:
        raise SystemExit(f"not GLB 2.0: {path}")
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


def write_glb(path: Path, doc: dict, binary: bytes):
    raw_json = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    raw_json += b" " * ((4 - len(raw_json) % 4) % 4)
    raw_bin = binary + b"\x00" * ((4 - len(binary) % 4) % 4)
    total = 12 + 8 + len(raw_json) + 8 + len(raw_bin)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(raw_json), 0x4E4F534A) + raw_json
    out += struct.pack("<II", len(raw_bin), 0x004E4942) + raw_bin
    path.write_bytes(out)


def load_placement():
    lookup = {}
    if PLACEMENT.is_file():
        with PLACEMENT.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                lookup[row.get("Reference", "")] = row.get("Footprint", "")
    return lookup


def pick_material(ref: str, footprint: str) -> str:
    if ref.startswith("J"):
        if ref in ("J1", "J2", "J5", "J7"):
            return "gold"
        return "plastic_black"
    if ref.startswith("R"):
        return "resistor"
    if ref.startswith("C"):
        return "ceramic"
    if ref.startswith("L"):
        return "inductor"
    if ref.startswith("D") or ref.startswith("LED"):
        return "led_white" if "LED" in (footprint or "").upper() else "plastic_dark"
    if ref.startswith("FC"):
        return "ceramic_light"
    if ref.startswith("BT"):
        return "holder"
    if ref.startswith("TP"):
        return "gold"
    return "plastic_dark"


def material_json(m: dict):
    return {
        "pbrMetallicRoughness": {
            "baseColorFactor": [float(m["color"][0]), float(m["color"][1]), float(m["color"][2]), 1.0],
            "metallicFactor": float(m["metal"]),
            "roughnessFactor": float(m["rough"]),
        },
        "doubleSided": True,
    }


def main():
    ap = argparse.ArgumentParser(description="Apply component colour materials to the UM982eb GLB")
    ap.add_argument("--glb", default=str(DEFAULT_GLB))
    args = ap.parse_args()
    path = Path(args.glb)
    doc, binary = read_glb(path)
    mats = doc.setdefault("materials", [])
    src_colors = [m.get("pbrMetallicRoughness", {}).get("baseColorFactor", [0.8, 0.8, 0.8, 1.0])[:3] for m in mats]

    palette_index = {}
    for i, mat in enumerate(mats):
        nm = mat.get("name") or ""
        if nm.startswith("um982_") and nm[len("um982_"):] in PALETTE:
            palette_index[nm[len("um982_"):]] = i

    # Keep KiCad's per-material U1 model materials, but make them read as black plastic + silver metal.
    for i, mat in enumerate(mats):
        if (mat.get("name") or "").startswith("um982_"):
            continue
        pbr = mat.setdefault("pbrMetallicRoughness", {})
        base = pbr.get("baseColorFactor", [0, 0, 0, 1])
        if i == 3 or (base[1] > 0.1 and base[0] < 0.15 and base[2] < 0.2):
            # board substrate material
            pbr["baseColorFactor"] = [*BOARD_MASK["color"], 1.0]
            pbr["metallicFactor"] = BOARD_MASK["metal"]
            pbr["roughnessFactor"] = BOARD_MASK["rough"]
            mat.pop("alphaMode", None)
            continue
        if i == 2:
            pbr["baseColorFactor"] = [*PALETTE["silver"]["color"], 1.0]
            pbr["metallicFactor"] = PALETTE["silver"]["metal"]
            pbr["roughnessFactor"] = PALETTE["silver"]["rough"]
        elif i in (0, 1):
            pbr["baseColorFactor"] = [*PALETTE["plastic_black"]["color"], 1.0]
            pbr["metallicFactor"] = PALETTE["plastic_black"]["metal"]
            pbr["roughnessFactor"] = PALETTE["plastic_black"]["rough"]
        mat["doubleSided"] = True

    for name, m in PALETTE.items():
        payload = {"name": "um982_" + name, **material_json(m)}
        if name in palette_index and palette_index[name] < len(mats):
            mats[palette_index[name]] = payload
        else:
            palette_index[name] = len(mats)
            mats.append(payload)

    lookup = load_placement()
    assigned = 0

    def visit(idx: int, inherited_name: str = ""):
        nonlocal assigned
        node = doc["nodes"][idx]
        name = node.get("name") or inherited_name
        if "mesh" in node and name:
            mesh = doc["meshes"][node["mesh"]]
            prims = mesh.get("primitives", [])
            used = {p.get("material") for p in prims}
            # Leave the board substrate mesh and U1's dedicated materials alone.
            if 3 in used or name == "U1" or name.startswith("=>"):
                pass
            elif name in ("J5", "J6", "J7"):
                # Preserve real KiCad connector material groups: black plastic,
                # cream PTFE insulator and gold contacts.
                for p in prims:
                    oi = p.get("material")
                    rgb = src_colors[oi] if isinstance(oi, int) and 0 <= oi < len(src_colors) else [0.8, 0.5, 0.2]
                    mx, mn = max(rgb), min(rgb)
                    if mx < 0.15:
                        mat_name = "plastic_black"
                    elif mn > 0.45 and (mx - mn) < 0.30:
                        mat_name = "insulator"
                    else:
                        mat_name = "gold"
                    p["material"] = palette_index[mat_name]
                assigned += 1
            else:
                mat_name = pick_material(name, lookup.get(name, ""))
                mi = palette_index[mat_name]
                for p in prims:
                    p["material"] = mi
                assigned += 1
        for ch in node.get("children", []):
            visit(ch, name)

    scene = doc["scenes"][doc.get("scene", 0)]
    for root_idx in scene.get("nodes", []):
        visit(root_idx)

    write_glb(path, doc, binary)
    print(f"styled {path.relative_to(ROOT)}: {assigned} component nodes coloured, {len(doc['materials'])} materials")


if __name__ == "__main__":
    main()
