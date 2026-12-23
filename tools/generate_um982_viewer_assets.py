#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (c) 2026 Fortney Manufacturing LLC
"""Generate UM982 viewer carrier GLBs, configurable carrier footprints and viewer.json.

Outputs (relative to repository root):
  models/um982_carrier.glb          carrier demo PCB, silk, holes/standoffs, interfaces
  models/um982_header_variants.glb  2x10 centre male header overlay for J6
  models/carrier_outputs.json       prebuilt .kicad_mod texts for every configurator combo
  viewer.json                       central hardware-viewer manifest for the UM982 viewer

Run with system Python + numpy/pygltflib only for the central builder afterwards.
"""
from __future__ import annotations

import json
import math
import os
import struct
import uuid
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)

# ---------------- colors (linear RGB)
PCB_GREEN = (0.070, 0.205, 0.120)
PCB_EDGE = (0.035, 0.095, 0.060)
SILK = (0.84, 0.84, 0.80)
GOLD = (0.80, 0.58, 0.19)
SILVER = (0.62, 0.64, 0.66)
SILVER_DARK = (0.33, 0.35, 0.37)
DARK = (0.018, 0.019, 0.022)
BLACK = (0.020, 0.022, 0.026)


class Scene:
    """Tiny triangle-soup GLB scene builder (coordinates supplied in mm, exported in m)."""

    def __init__(self):
        self.nodes = OrderedDict()

    def node(self, name):
        return self.nodes.setdefault(name, OrderedDict())

    @staticmethod
    def _normal(a, b, c):
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        n = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        return n

    def tri(self, node, rgb, a, b, c, hint):
        n = self._normal(a, b, c)
        if n[0] * hint[0] + n[1] * hint[1] + n[2] * hint[2] < 0:
            b, c = c, b
            n = self._normal(a, b, c)
        l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2) or 1.0
        n = (n[0] / l, n[1] / l, n[2] / l)
        rec = self.node(node).setdefault(tuple(rgb), [[], []])
        rec[0].extend(a + b + c)
        rec[1].extend(n + n + n)

    def quad(self, node, rgb, a, b, c, d, hint):
        n = self._normal(a, b, c)
        if n[0] * hint[0] + n[1] * hint[1] + n[2] * hint[2] < 0:
            b, d = d, b
        self.tri(node, rgb, a, b, c, hint)
        self.tri(node, rgb, a, c, d, hint)

    def box(self, node, rgb, x0, x1, y0, y1, z0, z1):
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0
        if z0 > z1: z0, z1 = z1, z0
        faces = [
            ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], (-1, 0, 0)),
            ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
            ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], (0, 1, 0)),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], (0, 0, -1)),
            ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
        ]
        for pts, hint in faces:
            self.quad(node, rgb, pts[0], pts[1], pts[2], pts[3], hint)

    def cylinder(self, node, rgb, cx, cz, y0, y1, r, sides=24, caps=True):
        if y0 > y1: y0, y1 = y1, y0
        angles = [2 * math.pi * i / sides for i in range(sides)]
        ring = [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in angles]
        for i in range(sides):
            x0, z0 = ring[i]; x1, z1 = ring[(i + 1) % sides]
            am = 2 * math.pi * (i + 0.5) / sides
            hint = (math.cos(am), 0, math.sin(am))
            self.quad(node, rgb, (x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0), hint)
        if caps:
            for yy, sgn in ((y1, 1), (y0, -1)):
                for i in range(sides):
                    x0, z0 = ring[i]; x1, z1 = ring[(i + 1) % sides]
                    self.tri(node, rgb, (cx, yy, cz), (x0, yy, z0), (x1, yy, z1), (0, sgn, 0))

    def slab(self, node, rgb, p0, p1, width, y0, y1):
        x0, z0 = p0; x1, z1 = p1
        dx, dz = x1 - x0, z1 - z0
        length = math.hypot(dx, dz)
        if length < 1e-9:
            return
        px, pz = -dz / length * width / 2, dx / length * width / 2
        top = [(x0 + px, y1, z0 + pz), (x1 + px, y1, z1 + pz), (x1 - px, y1, z1 - pz), (x0 - px, y1, z0 - pz)]
        bot = [(x0 + px, y0, z0 + pz), (x1 + px, y0, z1 + pz), (x1 - px, y0, z1 - pz), (x0 - px, y0, z0 - pz)]
        self.quad(node, rgb, top[0], top[1], top[2], top[3], (0, 1, 0))
        self.quad(node, rgb, bot[0], bot[1], bot[2], bot[3], (0, -1, 0))
        nx, nz = -dz / length, dx / length
        self.quad(node, rgb, top[0], top[1], bot[1], bot[0], (nx, 0, nz))
        self.quad(node, rgb, top[3], top[2], bot[2], bot[3], (-nx, 0, -nz))
        self.quad(node, rgb, top[0], top[3], bot[3], bot[0], (-dx / length, 0, -dz / length))
        self.quad(node, rgb, top[1], top[2], bot[2], bot[1], (dx / length, 0, dz / length))

    def write(self, path):
        mats = []; mat_index = {}

        def mat_for(rgb):
            key = tuple(round(float(x), 4) for x in rgb)
            if key in mat_index:
                return mat_index[key]
            r, g, b = rgb
            metal = 0.78 if (r > 0.45 and g > 0.30 and b < 0.35) or (r > 0.5 and abs(r - g) < 0.1 and b > 0.5) else 0.05
            rough = 0.32 if metal > 0.5 else 0.66
            mats.append({"name": f"mat_{len(mats)}", "pbrMetallicRoughness": {
                "baseColorFactor": [float(r), float(g), float(b), 1.0],
                "metallicFactor": metal, "roughnessFactor": rough}})
            mat_index[key] = len(mats) - 1
            return mat_index[key]

        binary = bytearray(); bufferViews = []; accessors = []; meshes = []
        nodes = [{"name": "UM982Scene", "children": []}]

        def add_vec3(values, with_min=False):
            arr = struct.pack("<%df" % len(values), *values)
            while len(binary) % 4:
                binary.append(0)
            off = len(binary); binary.extend(arr)
            bv = len(bufferViews)
            bufferViews.append({"buffer": 0, "byteOffset": off, "byteLength": len(arr), "target": 34962})
            acc = {"bufferView": bv, "componentType": 5126, "count": len(values) // 3, "type": "VEC3"}
            if with_min:
                acc["min"] = [min(values[k::3]) for k in range(3)]
                acc["max"] = [max(values[k::3]) for k in range(3)]
            ai = len(accessors); accessors.append(acc); return ai

        for name, colors in self.nodes.items():
            prims = []
            for rgb, (pos, norm) in colors.items():
                if not pos:
                    continue
                # scene coordinates are mm; GLB is metres
                pos_m = [v * 0.001 for v in pos]
                pa = add_vec3(pos_m, True); na = add_vec3(norm, False)
                prims.append({"attributes": {"POSITION": pa, "NORMAL": na}, "material": mat_for(rgb), "mode": 4})
            if prims:
                mi = len(meshes); meshes.append({"name": name, "primitives": prims})
                nodes.append({"name": name, "mesh": mi}); nodes[0]["children"].append(len(nodes) - 1)
        gltf = {"asset": {"version": "2.0", "generator": "FortneyMFG um982 viewer asset generator"},
                "scene": 0, "scenes": [{"nodes": [0]}], "nodes": nodes, "meshes": meshes,
                "materials": mats, "accessors": accessors, "bufferViews": bufferViews,
                "buffers": [{"byteLength": len(binary)}]}
        js = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(js) % 4:
            js += b" "
        while len(binary) % 4:
            binary.append(0)
        total = 12 + 8 + len(js) + 8 + len(binary)
        out = bytearray()
        out += struct.pack("<III", 0x46546C67, 2, total)
        out += struct.pack("<II", len(js), 0x4E4F534A) + js
        out += struct.pack("<II", len(binary), 0x004E4942) + bytes(binary)
        Path(path).write_bytes(out)
        print("wrote", Path(path).name, f"{len(out) / 1e6:.2f} MB", len(meshes), "meshes")


# ---------------- coordinates (world frame matching um982eb.glb: mm -> m on export)
CX, CZ = 35.54, 22.735


def w(x, y):
    return (CX + x, CZ + y)


outer = [w(-32.22, -17.125), w(32.25, -17.125), w(-32.22, 17.145), w(32.25, 17.145)]
inner = [w(-25.48, -18.035), w(20.48, -18.015), w(-25.37, 18.045), w(20.5, 18.065)]
medium = [w(-25.48, -14.005), w(20.46, -13.985), w(-25.37, 14.045), w(20.52, 14.005)]
holes = {"outer": (outer, 3.4), "inner": (inner, 2.5), "medium": (medium, 2.0)}
J6_x = (CX + 31.46, CX + 33.46)  # 67.0, 69.0 mm
J6_z = [CZ + (-13.035 + 2.0 * k) for k in range(14)]  # 9.7 .. 35.7 mm
J6_rows_2x10 = list(range(2, 12))

FONT = {
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    '9': ["01110", "10001", "10001", "01111", "00001", "10001", "01110"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '2': ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
    '.': ["00000", "00000", "00000", "00000", "00000", "00000", "00100"],
    '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    'x': ["00000", "00000", "10001", "01010", "00100", "01010", "10001"],
    'm': ["00000", "00000", "11010", "10101", "10101", "10101", "10001"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def silk_text(scene, node, text, x, z, pixel=0.28, y0=0.028, y1=0.056, color=SILK):
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch, FONT.get(ch.upper(), FONT[' ']))
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == '1':
                    gx = x + (ci * 6 + c) * pixel; gz = z + r * pixel
                    scene.box(node, color, gx, gx + pixel * 0.88, y0, y1, gz, gz + pixel * 0.88)


def rounded_rect_pts(x0, x1, z0, z1, r, n=8):
    pts = []
    corners = [(x1 - r, z0 + r, -90, 0), (x1 - r, z1 - r, 0, 90),
               (x0 + r, z1 - r, 90, 180), (x0 + r, z0 + r, 180, 270)]
    for cx, cz, a0, a1 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def silk_outline(scene, node, x0, x1, z0, z1, r, w=0.32, y0=0.026, y1=0.052, color=SILK):
    pts = rounded_rect_pts(x0, x1, z0, z1, r, 8)
    for i in range(len(pts)):
        scene.slab(node, color, pts[i], pts[(i + 1) % len(pts)], w, y0, y1)


# ---------------- carrier scene
scene = Scene()
scene.box('carrier_pcb', PCB_GREEN, CX - 48, CX + 48, -1.6, 0.0, CZ - 33, CZ + 33)
scene.box('carrier_pcb', PCB_EDGE, CX - 48, CX + 48, -1.72, -1.6, CZ - 33, CZ + 33)
silk_outline(scene, 'carrier_pcb', CX - 36.7, CX + 36.7, CZ - 23.9, CZ + 23.9, 3.6, 0.32)
# J6 interface silk outline
for a, b in [((65.6, 8.4), (70.4, 8.4)), ((65.6, 36.9), (70.4, 36.9)),
             ((65.6, 8.4), (65.6, 36.9)), ((70.4, 8.4), (70.4, 36.9))]:
    scene.slab('carrier_pcb', SILK, a, b, 0.28, 0.026, 0.05)
silk_text(scene, 'carrier_pcb', 'UM982EB CARRIER', CX - 12.4, CZ - 30.4, 0.34, 0.028, 0.06)
silk_text(scene, 'carrier_pcb', '71.08 x 45.47 mm', CX - 12.2, CZ + 26.4, 0.30, 0.028, 0.06)
silk_text(scene, 'carrier_pcb', 'X1   X2   X3   X4', CX - 31.5, CZ - 26.4, 0.22, 0.028, 0.054)

for group, (pts, drill) in holes.items():
    for hx, hz in pts:
        scene.cylinder(f'holes_{group}', DARK, hx, hz, 0.021, 0.045, drill / 2.0 + 0.06, sides=32)
    for tag, H in (('2p5', 2.5), ('7p6', 7.6)):
        node = f'standoff_{group}_{tag}'
        pad_r = drill / 2.0 + 1.05
        body_r = max(0.9, drill / 2.0 - 0.15)
        for hx, hz in pts:
            scene.cylinder(node, GOLD, hx, hz, 0.020, 0.070, pad_r, sides=32)
            scene.cylinder(node, SILVER, hx, hz, 0.070, H, body_r, sides=6)
            scene.cylinder(node, SILVER_DARK, hx, hz, H - 0.04, H + 0.015, body_r * 0.55, sides=20)
            scene.cylinder(node, DARK, hx, hz, H + 0.012, H + 0.020, body_r * 0.32, sides=20)

for name, rows in (('iface_holes_2x14', list(range(14))), ('iface_holes_2x10', J6_rows_2x10)):
    for r in rows:
        z = J6_z[r]
        for x in J6_x:
            scene.cylinder(name, GOLD, x, z, 0.021, 0.060, 0.92, sides=24)
            scene.cylinder(name, DARK, x, z, 0.060, 0.072, 0.48, sides=24)

for tag, rows in (('2x14', list(range(14))), ('2x10', J6_rows_2x10)):
    node = f'iface_female_{tag}'
    zmin = J6_z[rows[0]] - 1.10; zmax = J6_z[rows[-1]] + 1.10
    scene.box(node, BLACK, 65.7, 70.3, 0.0, 4.45, zmin, zmax)
    scene.box(node, BLACK, 66.15, 69.85, 4.45, 4.75, zmin + 0.35, zmax - 0.35)
    for r in rows:
        z = J6_z[r]
        for x in J6_x:
            scene.box(node, GOLD, x - 0.28, x + 0.28, 4.751, 4.785, z - 0.28, z + 0.28)
    z0 = J6_z[rows[0]]
    scene.box(node, SILK, 66.0, 66.45, 4.751, 4.79, z0 - 0.22, z0 + 0.22)

scene.write(MODELS / 'um982_carrier.glb')

# ---------------- 2x10 male header overlay in eval-board coordinates
hv = Scene()
rows = J6_rows_2x10
zmin = J6_z[rows[0]] - 1.0; zmax = J6_z[rows[-1]] + 1.0
hv.box('J6_2x10', BLACK, 66.0, 70.0, -2.05, -0.05, zmin, zmax)
for r in rows:
    z = J6_z[r]
    for x in J6_x:
        hv.box('J6_2x10', GOLD, x - 0.25, x + 0.25, -6.05, 2.75, z - 0.25, z + 0.25)
hv.write(MODELS / 'um982_header_variants.glb')

# ============================================================ footprint generation
NS = uuid.UUID("a1d0e4c2-2c6f-5c5d-9f7d-2c8d4f3f6b11")


def uid(key):
    return str(uuid.uuid5(NS, key))


def fp_line(x1, y1, x2, y2, layer, width, key):
    return (f'  (fp_line (start {x1:.3f} {y1:.3f}) (end {x2:.3f} {y2:.3f})\n'
            f'    (stroke (width {width:.3f}) (type solid)) (layer "{layer}") (uuid "{uid(key)}"))')


def fp_arc(x1, y1, xm, ym, x2, y2, layer, width, key):
    return (f'  (fp_arc (start {x1:.3f} {y1:.3f}) (mid {xm:.3f} {ym:.3f}) (end {x2:.3f} {y2:.3f})\n'
            f'    (stroke (width {width:.3f}) (type solid)) (layer "{layer}") (uuid "{uid(key)}"))')


def fp_text(text, x, y, layer, size, thick, key):
    return (f'  (fp_text user "{text}" (at {x:.3f} {y:.3f} 0)\n'
            f'    (layer "{layer}") (uuid "{uid(key)}")\n'
            f'    (effects (font (size {size:.2f} {size:.2f}) (thickness {thick:.3f}))))')


def pad_npth(x, y, drill, key):
    return (f'  (pad "" np_thru_hole circle (at {x:.3f} {y:.3f}) (size {drill:.3f} {drill:.3f}) '
            f'(drill {drill:.3f}) (layers "*.Cu" "*.Mask") (uuid "{uid(key)}"))')


def pad_pth(num, x, y, size, drill, shape, key):
    return (f'  (pad "{num}" thru_hole {shape} (at {x:.3f} {y:.3f}) (size {size:.3f} {size:.3f}) '
            f'(drill {drill:.3f}) (layers "*.Cu" "*.Mask") (uuid "{uid(key)}"))')


def model(model_path, x, y, key=None):
    return (f'  (model "{model_path}"\n'
            f'    (offset (xyz {x:.3f} {-y:.3f} 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))')


OUTLINE = [
    ("line", -33, -22.735, 33, -22.735),
    ("arc", 33, -22.735, 34.796, -21.991, 35.54, -20.195),
    ("line", 35.54, -20.195, 35.54, 20.195),
    ("arc", 35.54, 20.195, 34.796, 21.991, 33, 22.735),
    ("line", 33, 22.735, -33, 22.735),
    ("arc", -33, 22.735, -34.796, 21.991, -35.54, 20.195),
    ("line", -35.54, 20.195, -35.54, -20.195),
    ("arc", -35.54, -20.195, -34.796, -21.991, -33, -22.735),
]


def footprint_text(interface: str, outer_mode: str, inner_mode: str, medium_mode: str) -> tuple[str, list[str]]:
    is_female = interface.startswith("female")
    pins = 14 if interface.endswith("2x14") else 10
    rows = list(range(14)) if pins == 14 else J6_rows_2x10
    lift = 7.6 if is_female else 2.5
    stand_tag = "7p6mm" if is_female else "2p5mm"
    fname = f"UM982EB_Carrier_{interface}_{outer_mode}_{inner_mode}_{medium_mode}"
    lines = [
        f'(footprint "{fname}"',
        '  (version 20240108)',
        '  (generator "um982eb_carrier_gen")',
        '  (generator_version "1.0")',
        '  (layer "F.Cu")',
        f'  (descr "UM982eb carrier mount: {interface.replace("_", " ")}; holes outer={outer_mode}, inner={inner_mode}, medium={medium_mode}; eval-board outline 71.08 x 45.47 mm. Origin = eval-board centre. Copy carrier-footprints/3d into your project 3d/ folder.")',
        '  (tags "UM982eb carrier mounting footprint configured")',
        '  (attr exclude_from_pos_files exclude_from_bom)',
        f'  (property "Reference" "REF**" (at 0 -25.235 0) (layer "F.Fab") (hide yes) (uuid "{uid(fname + "ref")}") (effects (font (size 1 1) (thickness 0.15))))',
        f'  (property "Value" "{fname}" (at 0 25.235 0) (layer "F.Fab") (uuid "{uid(fname + "val")}") (effects (font (size 1 1) (thickness 0.15))))',
    ]
    key = fname
    for layer, w in (("F.Fab", 0.12), ("F.SilkS", 0.15), ("F.CrtYd", 0.05), ("Cmts.User", 0.10)):
        for i, o in enumerate(OUTLINE):
            if o[0] == "line":
                lines.append(fp_line(o[1], o[2], o[3], o[4], layer, w, f"{key}-o-{i}"))
            else:
                lines.append(fp_arc(o[1], o[2], o[3], o[4], o[5], o[6], layer, w, f"{key}-o-{i}"))
    lines += [
        fp_text("UM982eb V1.0 outline 71.08 x 45.47 mm", 0, -21.535, "F.Fab", 0.8, 0.12, key + "t1"),
        fp_text("U1 UM982", -2.42, -0.705, "F.Fab", 0.9, 0.12, key + "t2"),
        fp_text(f"J6 {interface} P2.0", 32.46, -0.035, "F.Fab", 0.65, 0.10, key + "t3"),
    ]
    hole_sets = [("outer", outer, outer_mode, 3.4), ("inner", inner, inner_mode, 2.5), ("medium", medium, medium_mode, 2.0)]
    models_to_add = []
    for gname, pts, mode, drill in hole_sets:
        if mode == "no":
            continue
        for hi, (x, y) in enumerate(pts):
            if mode == "hole":
                lines.append(pad_npth(x, y, drill, f"{key}-{gname}-{hi}"))
            else:
                pad_d = drill + 2.1
                lines.append(pad_pth("", x, y, pad_d, drill, "circle", f"{key}-{gname}-{hi}"))
                models_to_add.append(model(f"${{KIPRJMOD}}/3d/solder_in_standoff_{stand_tag}.step", x, y))
    # J6 interface pads
    female_pad, female_drill = (1.35, 0.8) if is_female else (1.8, 1.0)
    n = 0
    for ri in rows:
        y = -13.035 + 2.0 * ri
        for x in (33.46, 31.46):
            n += 1
            shape = "rect" if n == 1 else "circle"
            lines.append(pad_pth(str(n), x, y, female_pad, female_drill, shape, f"{key}-j6-{n}"))
    if is_female:
        row0_y = -13.035 + 2.0 * rows[0]
        models_to_add.append(model(
            f"${{KICAD9_3DMODEL_DIR}}/Connector_PinSocket_2.00mm.3dshapes/PinSocket_2x{pins}_P2.00mm_Vertical.step",
            33.46, row0_y))
    lines += models_to_add
    lines.append(")")
    assets = []
    if any(m in ("standoff",) for m in (outer_mode, inner_mode, medium_mode)):
        assets.append(f"solder_in_standoff_{stand_tag}.step")
    return "\n".join(lines) + "\n", assets


outputs = {}
hole_modes = ["no", "hole", "standoff"]
interfaces = ["female_2x14", "female_2x10", "holes_2x14", "holes_2x10"]
for iface in interfaces:
    for om in hole_modes:
        for im in hole_modes:
            for mm in hole_modes:
                fp_txt, assets = footprint_text(iface, om, im, mm)
                outputs[f"{iface}/{om}/{im}/{mm}"] = {
                    "footprint": fp_txt,
                    "assets": assets,
                }
(MODELS / "carrier_outputs.json").write_text(json.dumps(outputs, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("wrote carrier_outputs.json", len(outputs), "configurations")

# ============================================================ viewer manifest
HOLES_LOW = ["holes_2x14", "holes_2x10"]
HOLES_HIGH = ["female_2x14", "female_2x10"]
LOW = [0, -0.0025, 0]
HIGH = [0, -0.0076, 0]


def layer(id_, glb, nodes=None, exclude=None, when=None, translation=None):
    d = {"id": id_, "glb": glb}
    if nodes is not None:
        d["nodes"] = nodes
    if exclude is not None:
        d["exclude_nodes"] = exclude
    if when is not None:
        d["when"] = when
    if translation is not None:
        d["translation"] = translation
    return d


layers = [
    layer("carrier_pcb_low", "models/um982_carrier.glb", ["carrier_pcb"], when={"interface": HOLES_LOW}, translation=LOW),
    layer("carrier_pcb_high", "models/um982_carrier.glb", ["carrier_pcb"], when={"interface": HOLES_HIGH}, translation=HIGH),
    layer("iface_holes_2x14", "models/um982_carrier.glb", ["iface_holes_2x14"], when={"interface": ["holes_2x14"]}, translation=LOW),
    layer("iface_holes_2x10", "models/um982_carrier.glb", ["iface_holes_2x10"], when={"interface": ["holes_2x10"]}, translation=LOW),
    layer("iface_female_2x14", "models/um982_carrier.glb", ["iface_female_2x14"], when={"interface": ["female_2x14"]}, translation=HIGH),
    layer("iface_female_2x10", "models/um982_carrier.glb", ["iface_female_2x10"], when={"interface": ["female_2x10"]}, translation=HIGH),
]
for g in ("outer", "inner", "medium"):
    layers += [
        layer(f"hole_{g}_low", "models/um982_carrier.glb", [f"holes_{g}"], when={"interface": HOLES_LOW, g: "hole"}, translation=LOW),
        layer(f"hole_{g}_high", "models/um982_carrier.glb", [f"holes_{g}"], when={"interface": HOLES_HIGH, g: "hole"}, translation=HIGH),
        layer(f"standoff_{g}_low", "models/um982_carrier.glb", [f"standoff_{g}_2p5"], when={"interface": HOLES_LOW, g: "standoff"}, translation=LOW),
        layer(f"standoff_{g}_high", "models/um982_carrier.glb", [f"standoff_{g}_7p6"], when={"interface": HOLES_HIGH, g: "standoff"}, translation=HIGH),
    ]
layers += [
    layer("eval_main", "models/um982eb.glb", exclude=["J5", "J7", "J6"], when={"show_board": True}),
    layer("eval_j5", "models/um982eb.glb", ["J5"], when={"show_board": True, "ufl_j5": True}),
    layer("eval_j7", "models/um982eb.glb", ["J7"], when={"show_board": True, "ufl_j7": True}),
    layer("eval_j6_2x14", "models/um982eb.glb", ["J6"], when={"show_board": True, "j6_pins": "2x14"}),
    layer("eval_j6_2x10", "models/um982_header_variants.glb", ["J6_2x10"], when={"show_board": True, "j6_pins": "2x10"}),
]

readme = (
    "UM982EB carrier footprint - Fortney Manufacturing LLC\n"
    "License: CERN-OHL-S-2.0 (hardware/CAD)\n\n"
    "Configuration: interface={interface}; outer={outer}; inner={inner}; medium={medium}\n\n"
    "Files:\n"
    "  UM982EB_Carrier.kicad_mod  - configured footprint, origin at eval-board centre\n"
    "  3d/*.step                  - solder-in standoff model(s) referenced by the footprint\n\n"
    "The footprint references solder-in standoffs as ${KIPRJMOD}/3d/solder_in_standoff_*.step.\n"
    "Copy the 3d folder next to your KiCad project as 3d/. Interface models use the standard\n"
    "KiCad 3D library model via ${KICAD9_3DMODEL_DIR}/Connector_PinSocket_2.00mm.3dshapes/.\n"
    "Verify hole positions, mating heights and footprints against physical parts before fab.\n"
)

manifest = {
    "schema": "fortney.hardware-viewer/v1",
    "page": {
        "title": "UM982EB Carrier Configurator | FortneyMFG",
        "eyebrow": ["Open hardware", "KiCad 9", "CERN-OHL-S-2.0"],
        "kicker": "UM982EB / CARRIER",
        "heading_html": "Carrier <span>configurator</span>",
        "lead_html": "Configure the UM982eb evaluation board, its J6 header, U.FL connectors, carrier mounting holes and carrier interface. The demo carrier, standoffs, headers and downloads follow the current selection.",
        "specs": [
            {"label": "Eval board", "value": "71.08 &times; 45.47 mm"},
            {"label": "Carrier", "value": "96 &times; 66 mm"},
            {"label": "Status", "value": "reconstruction"},
        ],
        "hints": ["Drag to orbit", "Scroll to zoom"],
        "mark_html": "FortneyMFG <span class=\"sep\">/</span> Open hardware",
        "note_html": "Carrier standoff height follows the electrical interface: female-header interfaces lift the eval board 7.6 mm, direct-solder interfaces lift it 2.5 mm. Download the configured .kicad_mod (and standoff models), or export the currently visible scene as a GLB. Hole positions and 3D models are reconstruction references; verify against physical parts before fabrication.",
        "count_noun": "layers visible",
        "stage_badge": "UM982EB carrier configurator",
    },
    "groups": [],
    "controls": [
        {"id": "show_board", "type": "checkbox", "label": "Show UM982eb evaluation board", "default": True, "section": "UM982eb board", "wide": True},
        {"id": "j6_pins", "type": "select", "label": "J6 male pins", "default": "2x14", "section": "UM982eb board",
         "options": [
             {"value": "2x14", "label": "Full 2x14 male pins"},
             {"value": "2x10", "label": "2x10 centre pins (20)"},
             {"value": "none", "label": "No male pins"},
         ]},
        {"id": "ufl_j5", "type": "checkbox", "label": "U.FL ANT1 (J5)", "default": True, "section": "UM982eb board", "wide": False},
        {"id": "ufl_j7", "type": "checkbox", "label": "U.FL ANT2 (J7)", "default": True, "section": "UM982eb board", "wide": False},
        {"id": "outer", "type": "select", "label": "Outer X1-X4 (3.4 mm)", "default": "standoff", "section": "Carrier footprint",
         "options": [{"value": "no", "label": "No hole"}, {"value": "hole", "label": "Hole (NPTH)"}, {"value": "standoff", "label": "Standoff"}]},
        {"id": "inner", "type": "select", "label": "Inner X5-X8 (2.5 mm)", "default": "hole", "section": "Carrier footprint",
         "options": [{"value": "no", "label": "No hole"}, {"value": "hole", "label": "Hole (NPTH)"}, {"value": "standoff", "label": "Standoff"}]},
        {"id": "medium", "type": "select", "label": "Medium X9-X12 (2.0 mm)", "default": "hole", "section": "Carrier footprint",
         "options": [{"value": "no", "label": "No hole"}, {"value": "hole", "label": "Hole (NPTH)"}, {"value": "standoff", "label": "Standoff"}]},
        {"id": "interface", "type": "select", "label": "J6 carrier interface", "default": "female_2x14", "section": "Carrier footprint", "wide": True,
         "options": [
             {"value": "female_2x14", "label": "2x14 female standoff (7.6 mm)"},
             {"value": "female_2x10", "label": "2x10 female standoff (7.6 mm)"},
             {"value": "holes_2x14", "label": "2x14 direct-solder holes (2.5 mm)"},
             {"value": "holes_2x10", "label": "2x10 direct-solder holes (2.5 mm)"},
         ]},
    ],
    "layers": layers,
    "attachments": [
        {"id": "solder_in_standoff_2p5mm.step", "path": "carrier-footprints/3d/solder_in_standoff_2p5mm.step"},
        {"id": "solder_in_standoff_7p6mm.step", "path": "carrier-footprints/3d/solder_in_standoff_7p6mm.step"},
    ],
    "downloads": [
        {"id": "carrier_footprint", "kind": "text", "label": "Carrier footprint (.kicad_mod)",
         "filename": "UM982EB_Carrier_{interface}_{outer}-{inner}-{medium}.kicad_mod",
         "source": "models/carrier_outputs.json", "key": "{interface}/{outer}/{inner}/{medium}", "field": "footprint"},
        {"id": "carrier_bundle", "kind": "zip", "label": "Carrier footprint + 3D models (.zip)",
         "filename": "UM982EB_Carrier_{interface}_{outer}-{inner}-{medium}.zip",
         "source": "models/carrier_outputs.json", "key": "{interface}/{outer}/{inner}/{medium}", "field": "footprint",
         "zip_filename": "UM982EB_Carrier.kicad_mod", "assets_field": "assets", "asset_prefix": "3d/",
         "readme": readme},
        {"id": "visible_model", "kind": "visible_glb", "label": "Current view 3D model (.glb)",
         "filename": "UM982EB_{interface}_{outer}-{inner}-{medium}_{j6_pins}.glb"},
    ],
    "camera": {"fov": 32, "default_view": "iso", "padding": 1.16, "zoom_min_m": 0.02, "zoom_max_m": 2.0},
    "build": {"outputs": ["docs/index.html"]},
}
(ROOT / "viewer.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
print("wrote viewer.json with", len(manifest["controls"]), "controls and", len(layers), "layers")
