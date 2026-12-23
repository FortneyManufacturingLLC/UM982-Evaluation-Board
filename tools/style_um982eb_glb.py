#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Give the KiCad GLB export proper component / board materials.

KiCad 9's ``pcb export glb`` leaves most footprint 3D models without materials
(rendering white in glTF viewers) and gives the substrate a mismatched green.
This post-processor assigns practical PBR colours by reference designator using
``manufacturing/placement.csv``: black IC/header plastic, ceramic tan MLCCs,
dark resistors/inductors, white LEDs, gold coaxial/test parts, silver modules
and a solder-mask green substrate matching the textured surface overlay.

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
    "plastic_black": dict(color=[0.012, 0.012, 0.014], metal=0.02, rough=0.50),
    "plastic_dark": dict(color=[0.020, 0.020, 0.024], metal=0.03, rough=0.50),
    "resistor": dict(color=[0.032, 0.032, 0.036], metal=0.08, rough=0.45),
    "ceramic": dict(color=[0.34, 0.20, 0.10], metal=0.0, rough=0.55),
    "ceramic_light": dict(color=[0.42, 0.34, 0.22], metal=0.0, rough=0.55),
    "inductor": dict(color=[0.12, 0.11, 0.10], metal=0.25, rough=0.45),
    "led_white": dict(color=[0.62, 0.62, 0.56], metal=0.0, rough=0.35),
    "holder": dict(color=[0.22, 0.23, 0.25], metal=0.55, rough=0.40),
    "gold": dict(color=[0.68, 0.42, 0.14], metal=0.85, rough=0.32),
    "silver": dict(color=[0.55, 0.57, 0.60], metal=0.85, rough=0.32),
}
BOARD_MASK = dict(color=[0.0196, 0.1377, 0.0595], metal=0.0, rough=0.78)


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
    raw_json = json.dumps(doc, separators=(",", ":")).encode("utf-8")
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

    # Keep KiCad's per-material U1 model materials, but make them read as black plastic + silver metal.
    for i, mat in enumerate(mats):
        pbr = mat.setdefault("pbrMetallicRoughness", {})
        if i == 3 or (pbr.get("baseColorFactor", [0, 0, 0])[1] > 0.1 and pbr.get("baseColorFactor", [0, 0, 0])[0] < 0.15 and pbr.get("baseColorFactor", [0, 0, 0])[2] < 0.2):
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

    palette_index = {}
    for name, m in PALETTE.items():
        palette_index[name] = len(mats)
        doc["materials"].append({"name": "um982_" + name, **material_json(m)})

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
