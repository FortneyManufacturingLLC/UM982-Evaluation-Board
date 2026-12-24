#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Apply accurate KiCad-style PBR materials to carrier/helper GLBs.

KiCad's GLB export normally provides per-face base colours for STEP models,
but some Linux exports (and the uncoloured LCSC standoff STEP files) arrive
with missing materials.  This post-processor assigns deterministic materials
using the primitive layout of the exact library models:

  * MMCX jacks (J1/J2): gold body/contacts plus the two cream PTFE base rings.
  * 1x02 debug headers: black plastic insulator + gold pins.
  * 2x10 J6 male header: black plastic insulator + gold pins.
  * 2x14/2x10 female sockets: black plastic housing + gold contacts.
  * LCSC SMT standoffs: satin nickel/silver metal.

Outputs are updated in place: um982eb_extras.glb, um982_header_variants.glb,
um982_carrier_hw.glb.
"""
from __future__ import annotations

import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"

PALETTE = {
    "plastic_black": {"color": [0.020, 0.019, 0.019], "metal": 0.0, "rough": 0.55},
    "gold": {"color": [0.42, 0.31, 0.012], "metal": 0.78, "rough": 0.30},
    "insulator": {"color": [0.720, 0.700, 0.580], "metal": 0.0, "rough": 0.45},
    "carrier_metal": {"color": [0.360, 0.370, 0.360], "metal": 0.55, "rough": 0.38},
}
STANDOFF_RE = re.compile(r"^(SO|SI|SM)(25|76)_[1-4]$")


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
    if doc is None:
        raise SystemExit(f"GLB has no JSON chunk: {path}")
    return doc, binary


def write_glb(path: Path, doc: dict, binary: bytes):
    raw_json = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    raw_json += b" " * ((4 - len(raw_json) % 4) % 4)
    raw_bin = binary + b"\x00" * ((4 - len(raw_bin) % 4) if (raw_bin := binary) else 0)
    # Recompute the binary length after padding (avoid walrus subtleties).
    raw_bin = binary + b"\x00" * ((4 - len(binary) % 4) % 4)
    total = 12 + 8 + len(raw_json) + 8 + len(raw_bin)
    out = bytearray()
    out += struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(raw_json), 0x4E4F534A) + raw_json
    out += struct.pack("<II", len(raw_bin), 0x004E4942) + raw_bin
    path.write_bytes(out)


def material_json(name: str):
    m = PALETTE[name]
    return {
        "name": f"kicad_{name}",
        "pbrMetallicRoughness": {
            "baseColorFactor": [*m["color"], 1.0],
            "metallicFactor": m["metal"],
            "roughnessFactor": m["rough"],
        },
    }


def black_j6_socket(name: str, idx: int) -> bool:
    if name == "J6F14":
        if idx <= 121 or 234 <= idx <= 345:
            return True
        return 486 <= idx <= 649 and ((idx - 486) % 6) < 2
    if name == "J6F10":
        if idx <= 89 or 170 <= idx <= 249:
            return True
        return 350 <= idx <= 465 and ((idx - 350) % 6) < 2
    return False


def classify(filename: str, node_name: str, idx: int, count: int) -> str:
    if filename == "um982eb_extras.glb":
        if node_name in ("J1", "J2"):
            return "insulator" if idx in (3, 57) else "gold"
        if node_name in ("J3", "J4", "J8", "J9"):
            return "plastic_black" if idx < 16 else "gold"
    elif filename == "um982_header_variants.glb":
        if node_name == "J6_2x10":
            return "plastic_black" if idx < 64 else "gold"
    elif filename == "um982_carrier_hw.glb":
        if STANDOFF_RE.match(node_name):
            return "carrier_metal"
        if node_name in ("J6F14", "J6F10"):
            return "plastic_black" if black_j6_socket(node_name, idx) else "gold"
    # Fallback: treat unknown connector bodies as black plastic and contacts gold.
    return "plastic_black" if idx < max(1, count // 5) else "gold"


def style_file(path: Path):
    doc, binary = read_glb(path)
    palette_order = []
    palette_index = {}

    def mat_index(name: str) -> int:
        if name not in palette_index:
            palette_index[name] = len(palette_order)
            palette_order.append(name)
        return palette_index[name]

    styled_nodes = 0
    for node in doc.get("nodes", []):
        if "mesh" not in node:
            continue
        name = node.get("name") or ""
        mesh = doc["meshes"][node["mesh"]]
        prims = mesh.get("primitives", [])
        for pi, prim in enumerate(prims):
            prim["material"] = mat_index(classify(path.name, name, pi, len(prims)))
        styled_nodes += 1
    doc["materials"] = [material_json(n) for n in palette_order]
    # These STEP-derived helper GLBs are untextured.
    for key in ("textures", "images", "samplers"):
        if key in doc and not any(
            (pr.get("material") is not None and "baseColorTexture" in doc["materials"][pr["material"]].get("pbrMetallicRoughness", {}))
            for m in doc.get("meshes", []) for pr in m.get("primitives", [])
        ):
            doc.pop(key, None)
    write_glb(path, doc, binary)
    print(f"styled {path.relative_to(ROOT)}: {styled_nodes} nodes, materials {palette_order}")


def main():
    for filename in ("um982eb_extras.glb", "um982_header_variants.glb", "um982_carrier_hw.glb"):
        path = MODELS / filename
        if path.is_file():
            style_file(path)


if __name__ == "__main__":
    main()
