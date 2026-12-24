#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Export KiCad STEP-backed connector/standoff overlays to compact GLBs.

Requires ``kicad-cli`` (KiCad 8 or newer) and the standard KiCad 3D model
libraries plus the repository's ``carrier-footprints/3d`` STEP standoffs.

Outputs (relative to the repository root):
  models/um982eb_extras.glb         J1/J2 MMCX PPS jacks + J3/J4/J8/J9 debug headers
  models/um982_header_variants.glb  2x10 centre male header overlay (J6_2x10)
  models/um982_carrier_hw.glb       LCSC SMT standoffs + 2x14/2x10 female sockets
                                    (LCSC C56596886/C56596882 male, C22436146/C22373861 female,
                                     C5301796/C5301786 SMTSOM SMT standoffs)

The script writes temporary KiCad 8-format boards, calls ``kicad-cli pcb export
glb``, then keeps only the named footprint nodes and packs the binary buffers
into small standalone GLBs.
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
_LOCAL = os.environ.get("LOCALAPPDATA", "")
_STD3D_CANDIDATES = [
    os.environ.get("KICAD9_3DMODEL_DIR"),
    os.environ.get("KICAD8_3DMODEL_DIR"),
    os.path.join(_LOCAL, r"Programs\KiCad\10.0\share\kicad\3dmodels") if _LOCAL else None,
    os.path.join(_LOCAL, r"Programs\KiCad\9.0\share\kicad\3dmodels") if _LOCAL else None,
    r"C:\Program Files\KiCad\9.0\share\kicad\3dmodels",
    r"C:\Program Files\KiCad\8.0\share\kicad\3dmodels",
    "/usr/share/kicad/3dmodels",
]
STD3D = next((Path(p) for p in _STD3D_CANDIDATES if p and Path(p).is_dir()),
             Path(r"C:\Program Files\KiCad\9.0\share\kicad\3dmodels"))
STD_MODELS = {
    "mmcx": STD3D / "Connector_Coaxial.3dshapes" / "MMCX_Molex_73415-1471_Vertical.step",
    "header_1x02": STD3D / "Connector_PinHeader_2.54mm.3dshapes" / "PinHeader_1x02_P2.54mm_Vertical.step",
    "header_2x10": STD3D / "Connector_PinHeader_2.00mm.3dshapes" / "PinHeader_2x10_P2.00mm_Vertical.step",
    "socket_2x14": STD3D / "Connector_PinSocket_2.00mm.3dshapes" / "PinSocket_2x14_P2.00mm_Vertical.step",
    "socket_2x10": STD3D / "Connector_PinSocket_2.00mm.3dshapes" / "PinSocket_2x10_P2.00mm_Vertical.step",
}

CX, CZ = 35.54, 22.735
CARRIER_LEFT, CARRIER_TOP = CX - 48.0, CZ - 33.0  # -12.46, -10.265
OUTER = [(3.32, 5.61), (67.79, 5.61), (3.32, 39.88), (67.79, 39.88)]
INNER = [(10.06, 4.70), (56.02, 4.72), (10.17, 40.78), (56.04, 40.80)]
MEDIUM = [(10.06, 8.73), (56.00, 8.75), (10.17, 36.78), (56.06, 36.74)]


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


def model_path(path: Path) -> str:
    if not path.is_file():
        raise SystemExit(f"3D model not found: {path}")
    return path.as_posix()


def footprint_text(ref: str, model: str, x: float, y: float, layer: str = "F.Cu", rot: float = 0.0,
                   offset=(0.0, 0.0, 0.0), pad_xy=None, scale=(1.0, 1.0, 1.0)) -> str:
    pads = ""
    if pad_xy:
        px, py = pad_xy
        pads = (
            f'    (pad "" np_thru_hole circle (at {px} {py}) (size 0.4 0.4) (drill 0.4) '
            f'(layers "*.Cu" "*.Mask") (uuid "{uuid.uuid4()}"))\n'
        )
    at = f"{x:.3f} {y:.3f}" + (f" {rot:g}" if rot else "")
    return f'''  (footprint "Helper:{ref}" (version 20240108) (generator "fortney_helper")
    (layer "{layer}")
    (uuid "{uuid.uuid4()}")
    (at {at})
    (attr exclude_from_pos_files exclude_from_bom)
    (property "Reference" "{ref}" (at 0 0 0) (layer "F.Fab") (hide yes) (uuid "{uuid.uuid4()}") (effects (font (size 1 1) (thickness 0.15))))
    (property "Value" "{ref}" (at 0 2 0) (layer "F.Fab") (hide yes) (uuid "{uuid.uuid4()}") (effects (font (size 1 1) (thickness 0.15))))
{pads}    (model "{model}" (offset (xyz {offset[0]:.3f} {offset[1]:.3f} {offset[2]:.3f})) (scale (xyz {scale[0]:.6f} {scale[1]:.6f} {scale[2]:.6f})) (rotate (xyz 0 0 0)))
  )'''


def board_text(footprints: list[str], outline: tuple[float, float, float, float]) -> str:
    x0, y0, x1, y1 = outline
    rect = (
        f'  (gr_rect (start {x0:.3f} {y0:.3f}) (end {x1:.3f} {y1:.3f}) '
        f'(stroke (width 0.05) (type default)) (fill none) (layer "Edge.Cuts") '
        f'(uuid "{uuid.uuid4()}"))'
    )
    return (
        '(kicad_pcb (version 20240108) (generator "fortney_helper")\n'
        '  (general (thickness 1.6))\n'
        '  (paper "A4")\n'
        '  (layers\n'
        '    (0 "F.Cu" signal)\n'
        '    (31 "B.Cu" signal)\n'
        '    (36 "B.SilkS" user "B.Silkscreen")\n'
        '    (37 "F.SilkS" user "F.Silkscreen")\n'
        '    (38 "B.Mask" user)\n'
        '    (39 "F.Mask" user)\n'
        '    (44 "Edge.Cuts" user)\n'
        '  )\n'
        '  (setup (pad_to_mask_clearance 0.05))\n'
        '  (net 0 "")\n'
        + "\n".join(footprints) + "\n" + rect + "\n)\n"
    )


def read_glb(path: Path) -> tuple[dict, bytes]:
    data = path.read_bytes()
    magic, version, total = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67 or version != 2:
        raise ValueError("not GLB 2.0")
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
        raise ValueError("GLB has no JSON chunk")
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
    path.write_bytes(bytes(out))


def prune_glb(src: Path, dst: Path, keep: dict[str, str] | None = None,
              root_translation=None):
    """Keep selected top-level nodes (reference names) and repack a minimal GLB."""
    keep = keep or {}
    doc, binary = read_glb(src)
    # Locate the scene root that has named children.
    roots = (doc.get("scenes") or [{}])[doc.get("scene", 0)].get("nodes", [0])
    root_idx = roots[0]
    root = doc["nodes"][root_idx]

    # Index top-level children by node name.
    named_children = {}
    for ci in root.get("children", []):
        nm = doc["nodes"][ci].get("name")
        if nm:
            named_children[nm] = ci
    wanted = [nm for nm in keep if nm in named_children]
    missing = [nm for nm in keep if nm not in named_children]
    if missing:
        raise ValueError(f"GLB is missing nodes: {missing}")

    # Copy node subtrees and referenced meshes/materials/accessors/bufferViews.
    new_nodes = [{}]  # placeholder root at index 0
    node_map = {}

    def copy_node(idx: int) -> int:
        if idx in node_map:
            return node_map[idx]
        src_node = doc["nodes"][idx]
        out_node = copy.deepcopy(src_node)
        out_node.pop("children", None)
        new_idx = len(new_nodes)
        new_nodes.append(out_node)
        node_map[idx] = new_idx
        if src_node.get("children"):
            out_node["children"] = [copy_node(c) for c in src_node["children"]]
        return new_idx

    # Rebuild mesh/material/accessor/bufferView arrays from the selected nodes.
    out_meshes, out_materials, out_accessors, out_bv = [], [], [], []
    mesh_map, mat_map, acc_map, bv_map = {}, {}, {}, {}
    new_bin = bytearray()

    def copy_bv(old_bv: int) -> int:
        if old_bv in bv_map:
            return bv_map[old_bv]
        src = doc["bufferViews"][old_bv]
        off = src.get("byteOffset", 0)
        length = src["byteLength"]
        while len(new_bin) % 4:
            new_bin.append(0)
        new_off = len(new_bin)
        new_bin.extend(binary[off:off + length])
        new = {k: copy.deepcopy(v) for k, v in src.items() if k not in ("buffer", "byteOffset", "byteLength")}
        new.update({"buffer": 0, "byteOffset": new_off, "byteLength": length})
        idx = len(out_bv)
        out_bv.append(new)
        bv_map[old_bv] = idx
        return idx

    def copy_acc(old_acc: int) -> int:
        if old_acc in acc_map:
            return acc_map[old_acc]
        src = copy.deepcopy(doc["accessors"][old_acc])
        if "bufferView" in src:
            src["bufferView"] = copy_bv(src["bufferView"])
        if "sparse" in src:
            sp = src["sparse"]
            sp["indices"]["bufferView"] = copy_bv(sp["indices"]["bufferView"])
            sp["values"]["bufferView"] = copy_bv(sp["values"]["bufferView"])
        idx = len(out_accessors)
        out_accessors.append(src)
        acc_map[old_acc] = idx
        return idx

    def copy_mat(old_mat: int) -> int:
        if old_mat in mat_map:
            return mat_map[old_mat]
        mat = copy.deepcopy(doc["materials"][old_mat])
        idx = len(out_materials)
        out_materials.append(mat)
        mat_map[old_mat] = idx
        return idx

    def copy_mesh(old_mesh: int) -> int:
        if old_mesh in mesh_map:
            return mesh_map[old_mesh]
        src = copy.deepcopy(doc["meshes"][old_mesh])
        for prim in src.get("primitives", []):
            attrs = prim.get("attributes", {})
            for k in list(attrs):
                attrs[k] = copy_acc(attrs[k])
            if "indices" in prim:
                prim["indices"] = copy_acc(prim["indices"])
            if "material" in prim:
                prim["material"] = copy_mat(prim["material"])
        idx = len(out_meshes)
        out_meshes.append(src)
        mesh_map[old_mesh] = idx
        return idx

    root_children = []
    for old_name in wanted:
        new_name = keep.get(old_name)
        if new_name is None:
            continue
        # Clone the node subtree; rename only the top-level node.
        new_idx = copy_node(named_children[old_name])
        if new_name:
            new_nodes[new_idx]["name"] = new_name
        root_children.append(new_idx)

    # Remap mesh references after copy_node (walk new nodes).
    for n in new_nodes[1:]:
        if "mesh" in n:
            n["mesh"] = copy_mesh(n["mesh"])

    new_root = {"name": "FortneyStepNodes", "children": root_children}
    if root_translation is not None:
        new_root["translation"] = [float(v) for v in root_translation]
    new_nodes[0] = new_root
    out = {
        "asset": {"version": "2.0", "generator": "FortneyMFG KiCad STEP GLB extractor"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": new_nodes,
        "meshes": out_meshes,
        "materials": out_materials,
        "accessors": out_accessors,
        "bufferViews": out_bv,
        "buffers": [{"byteLength": len(new_bin)}],
    }
    write_glb(dst, out, bytes(new_bin))
    print("wrote", dst.name, f"{dst.stat().st_size / 1e6:.2f} MB", len(root_children), "nodes")


def export_board(cli: str, work: Path, name: str, text: str) -> Path:
    kicad_pcb = work / f"{name}.kicad_pcb"
    kicad_pcb.write_text(text, encoding="utf-8", newline="\n")
    glb = work / f"{name}.glb"
    cmd = [cli, "pcb", "export", "glb", "--subst-models", "--force", "--no-dnp", "-o", str(glb), str(kicad_pcb)]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not glb.exists():
        raise SystemExit(f"kicad-cli failed for {name}:\n{res.stdout}\n{res.stderr}")
    if "Could not add 3D model" in res.stdout or "File not found" in res.stdout:
        print(res.stdout, file=sys.stderr)
        raise SystemExit(f"missing 3D model while exporting {name}")
    return glb


def main():
    MODELS.mkdir(exist_ok=True)
    cli = find_kicad_cli()
    paths = {k: model_path(v) for k, v in STD_MODELS.items()}
    standoff = {
        # LCSC C5301786 SMTSOM340BTR (M3x5.56xL4+1.53; 4.0 mm above board + 1.53 mm peg)
        # and LCSC C5301796 SMTSOM365BTR (M3x5.56xL6.5+1.53; 6.5 mm above board + 1.53 mm peg).
        # The +1.53 mm locating peg goes into the 4.22 mm NPTH hole in the carrier.
        # Direct-solder 4.0 mm lift clears the 2.79 mm-tall bottom-side BT1 battery holder.
        # Female socket stack: 4.3 mm LCSC socket + 2.0 mm male header insulation = 6.3 mm;
        # the 6.5 mm SMTSOM365BTR gives ~0.2 mm clearance.
        "4p0": model_path(ROOT / "carrier-footprints" / "3d" / "smt_standoff_smtsom340btr.step"),
        "7p6": model_path(ROOT / "carrier-footprints" / "3d" / "smt_standoff_smtsom365btr.step"),
    }
    with tempfile.TemporaryDirectory(prefix="um982-step-glb-") as td:
        work = Path(td)

        # 1) Evaluation-board optional connectors: PPS MMCX jacks + debug headers.
        # The board's bottom-side J3/J4/J8/J9 footprints have their two 2.54 mm
        # pads side by side along X (J3: 22.43/24.97, J4: 16.07/18.61, etc.).
        # KiCad's PinHeader_1x02 model origin is pad 1, so anchor each header at
        # pad 1 and rotate it -90 deg on B.Cu to put pad 2 at +2.54 mm X.
        fps = [
            footprint_text("J1", paths["mmcx"], 62.0, 4.99),
            footprint_text("J2", paths["mmcx"], 62.0, 40.51),
            footprint_text("J3", paths["header_1x02"], 22.43, 2.44, "B.Cu", -90.0),
            footprint_text("J4", paths["header_1x02"], 16.07, 2.44, "B.Cu", -90.0),
            footprint_text("J8", paths["header_1x02"], 22.43, 43.06, "B.Cu", -90.0),
            footprint_text("J9", paths["header_1x02"], 16.07, 43.06, "B.Cu", -90.0),
        ]
        src = export_board(cli, work, "eval_extras", board_text(fps, (0.0, 0.0, 71.08, 45.47)))
        prune_glb(src, MODELS / "um982eb_extras.glb",
                  keep={k: k for k in ("J1", "J2", "J3", "J4", "J8", "J9")})

        # 2) 2x10 centre male-header overlay for J6 (same board frame as eval GLB).
        fps = [footprint_text("J6_2x10_REF", paths["header_2x10"], 69.0, 13.7, "B.Cu", 180.0)]
        src = export_board(cli, work, "header_2x10", board_text(fps, (0.0, 0.0, 71.08, 45.47)))
        prune_glb(src, MODELS / "um982_header_variants.glb",
                  keep={"J6_2x10_REF": "J6_2x10"})

        # 3) Carrier hardware: real STEP standoffs and 2x14/2x10 female sockets.
        def carrier_local(wx, wz):
            return wx - CARRIER_LEFT, wz - CARRIER_TOP

        fps = []
        for tag, pts in (("SO", OUTER), ("SI", INNER), ("SM", MEDIUM)):
            for hkey, hs in (("40", "4p0"), ("76", "7p6")):
                for i, (wx, wz) in enumerate(pts, 1):
                    lx, ly = carrier_local(wx, wz)
                    fps.append(footprint_text(f"{tag}{hkey}_{i}", standoff[hs], lx, ly))
        # J6 female header models use model origin at the first row of the array.
        # KiCad's standard PinSocket STEP model is ~5.6 mm tall; the selected LCSC
        # HC-PM200 4.3H sockets are 4.3 mm tall, so scale the stand-in model in Z.
        socket_scale = (1.0, 1.0, 4.3 / 5.6)
        for ref, model, wz in (("J6F14", paths["socket_2x14"], 9.7),
                               ("J6F10", paths["socket_2x10"], 13.7)):
            lx, ly = carrier_local(69.0, wz)
            fps.append(footprint_text(ref, model, lx, ly, scale=socket_scale))
        src = export_board(cli, work, "carrier_hw", board_text(fps, (0.0, 0.0, 96.0, 66.0)))
        keep = {}
        for tag in ("SO", "SI", "SM"):
            for hkey in ("40", "76"):
                for i in range(1, 5):
                    nm = f"{tag}{hkey}_{i}"
                    keep[nm] = nm
        keep.update({"J6F14": "J6F14", "J6F10": "J6F10"})
        prune_glb(src, MODELS / "um982_carrier_hw.glb", keep=keep,
                  root_translation=(CARRIER_LEFT / 1000.0, -0.0016, CARRIER_TOP / 1000.0))


if __name__ == "__main__":
    main()
