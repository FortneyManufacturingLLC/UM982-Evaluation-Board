#!/usr/bin/env python3
"""Generate the UM982EB carrier symbol library and reference schematic.

Outputs (all committed):
  carrier-footprints/UM982EB_Carrier.kicad_sym
  carrier-footprints/UM982EB_Carrier.kicad_sch
  carrier-footprints/sym-lib-table
  carrier-footprints/fp-lib-table

The schematic is authored in KiCad 8 format so both KiCad 8 and KiCad 9
kicad-cli can export it.  Standard symbols (connectors, capacitor, GND) are
copied from the installed KiCad 8/9 symbol libraries into the schematic's
embedded lib_symbols block, so the generated .kicad_sch is self-contained.
"""
from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "carrier-footprints"
PROJECT = "UM982EB_Carrier"
ROOT_UUID = "3d5f7c1e-7c8a-4e0f-9d1a-2b3c4d5e6f70"
NAMESPACE = uuid.UUID("6f61d7b2-6a7e-4a9c-9d2e-8b1a0c3d5e7f")

# J6 pin names from manufacturing/J6_pinout.csv (eval-board pin numbers).
PIN_NAMES = {
    1: "SPIS_MOSI", 2: "SPIS_CSN", 3: "SPIS_CLK", 4: "SPIS_SDRY",
    5: "LNA_PWR", 6: "VIN", 7: "SPIS_MISO", 8: "RXD3",
    9: "RSTN", 10: "RSV#12", 11: "EVENT", 12: "RSV#29",
    13: "TXD3", 14: "GND", 15: "TXD1", 16: "RXD1",
    17: "GND", 18: "TXD2", 19: "RXD2", 20: "GND",
    21: "PVT_STAT", 22: "GND", 23: "PPS1_R", 24: "RSV#31_R",
    25: "RTK_R", 26: "ERR_R", 27: "SDA1_R", 28: "SCL1_R",
}
# Numbered debug footprint pads (always 29..36, independent of 2x14/2x10).
DEBUG_NAMES = {
    29: "J3_1", 30: "J3_2", 31: "J4_1", 32: "J4_2",
    33: "J8_1", 34: "J8_2", 35: "J9_1", 36: "J9_2",
}


def uid(key: str) -> str:
    return str(uuid.uuid5(NAMESPACE, key))


def find_std_lib(filename: str) -> Path:
    candidates = []
    for env in ("KICAD9_SYMBOL_DIR", "KICAD8_SYMBOL_DIR"):
        val = os.environ.get(env)
        if val:
            candidates.append(Path(val) / filename)
    candidates += [
        Path(r"C:\Program Files\KiCad\9.0\share\kicad\symbols") / filename,
        Path(r"C:\Program Files\KiCad\8.0\share\kicad\symbols") / filename,
        Path("/usr/share/kicad/symbols") / filename,
        Path("/usr/local/share/kicad/symbols") / filename,
    ]
    for p in candidates:
        if p.exists():
            return p
    raise FileNotFoundError(f"cannot find KiCad symbol library {filename}")


def extract_symbol(text: str, name: str) -> str:
    """Return the parenthesised (symbol "name" ...) block from a .kicad_sym."""
    key = f'(symbol "{name}"'
    pos = text.find(key)
    if pos < 0:
        raise ValueError(f"symbol {name!r} not found")
    start = pos
    depth = 0
    i = pos
    in_str = False
    esc = False
    while i < len(text):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        i += 1
    raise ValueError(f"unterminated symbol {name!r}")


def embed_symbol(block: str, library: str, name: str) -> str:
    return block.replace(f'(symbol "{name}"', f'(symbol "{library}:{name}"', 1)


def parse_symbol_pins(block: str) -> dict[str, tuple[float, float]]:
    """Map pin number -> (x, y) symbol coordinates for an embedded symbol."""
    pins: dict[str, tuple[float, float]] = {}
    for chunk in block.split("(pin ")[1:]:
        m_at = re.search(r"\(at\s+([-\d.]+)\s+([-\d.]+)(?:\s+[-\d.]+)?\s*\)", chunk)
        m_num = re.search(r'\(number\s+"([^"]+)"', chunk)
        if m_at and m_num:
            pins[m_num.group(1)] = (float(m_at.group(1)), float(m_at.group(2)))
    return pins


def module_symbol(name: str, main_pins: list[int], debug: bool, description: str) -> tuple[str, dict[int, dict]]:
    """Build one carrier module symbol; return (symbol text, pin placement info)."""
    pins: dict[int, str] = {n: PIN_NAMES[n] for n in main_pins}
    if debug:
        pins.update(DEBUG_NAMES)

    right = [n for n in sorted(pins) if n % 2 == 1 and n <= 28]
    left = [n for n in sorted(pins) if n % 2 == 0 and n <= 28]
    rows: list[tuple[int | None, int | None] | None] = []
    for i in range(max(len(right), len(left))):
        rows.append((right[i] if i < len(right) else None,
                     left[i] if i < len(left) else None))
    if debug:
        rows.append(None)  # visual gap before debug pads
        dbg_r = [29, 31, 33, 35]
        dbg_l = [30, 32, 34, 36]
        for r, l in zip(dbg_r, dbg_l):
            rows.append((r, l))

    pitch = 2.54
    y_top = (len(rows) - 1) * pitch / 2.0
    half_w = 15.24
    pin_x = 17.78
    body_h = y_top + 2.54
    pin_info: dict[int, dict] = {}
    pin_lines = []
    for row_idx, row in enumerate(rows):
        if row is None:
            continue
        y = y_top - row_idx * pitch
        for num in row:
            if num is None:
                continue
            side = "right" if num % 2 == 1 else "left"
            x = pin_x if side == "right" else -pin_x
            angle = 180 if side == "right" else 0
            pin_info[num] = {
                "x": x, "y": y, "side": side, "name": pins[num],
            }
            pin_lines.append(
                f'''      (pin passive line (at {x:.2f} {y:.2f} {angle}) (length 2.54)
        (name "{pins[num]}" (effects (font (size 1.27 1.27))))
        (number "{num}" (effects (font (size 1.27 1.27))))
      )'''
            )
    ref_y = body_h + 2.54
    val_y = -(body_h + 2.54)
    text = f'''(symbol "{name}"
    (pin_names (offset 0.508))
    (exclude_from_sim no)
    (in_bom yes)
    (on_board yes)
    (property "Reference" "J" (at 0 {ref_y:.2f} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{name}" (at 0 {val_y:.2f} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "{description}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "{name}_0_1"
      (rectangle (start -{half_w:.2f} {body_h:.2f}) (end {half_w:.2f} -{body_h:.2f})
        (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "{name}_1_1"
{chr(10).join(pin_lines)}
    )
  )'''
    return text, pin_info


def vin_symbol() -> str:
    src = find_std_lib("power.kicad_sym").read_text(encoding="utf-8")
    block = extract_symbol(src, "+5V")
    block = block.replace('(symbol "+5V"', '(symbol "VIN"', 1)
    block = block.replace('(symbol "+5V_0_1"', '(symbol "VIN_0_1"', 1)
    block = block.replace('(symbol "+5V_1_1"', '(symbol "VIN_1_1"', 1)
    block = block.replace('(property "Value" "+5V"', '(property "Value" "VIN"', 1)
    block = block.replace('name \\"+5V\\"', 'name \\"VIN\\"')
    return block.strip()


def pin_transform(px: float, py: float, rotation: float) -> tuple[float, float]:
    """Rotate symbol-local (x,y up) for schematic instance rotation."""
    rot = int(round(rotation)) % 360
    if rot == 0:
        return px, py
    if rot == 180:
        return -px, -py
    if rot == 270:  # KiCad 270 == -90 in symbol coords; not currently used
        return py, -px
    if rot == 90:
        return -py, px
    raise ValueError(rotation)


def symbol_instance(lib_id: str, x: float, y: float, rot: float,
                    reference: str, value: str, footprint: str,
                    description: str, pins: list[str],
                    ref_at: tuple[float, float] | None = None,
                    val_at: tuple[float, float] | None = None,
                    hide_ref: bool = False, hide_val: bool = False,
                    hide_footprint: bool = True, hide_description: bool = True) -> str:
    rx, ry = ref_at if ref_at else (x, y - 5.08)
    vx, vy = val_at if val_at else (x, y + 5.08)

    def prop(name: str, val: str, at: tuple[float, float], size: float,
             hide: bool) -> str:
        esc = val.replace("\\", "\\\\").replace('"', '\\"')
        hide_s = " hide" if hide else ""
        return (f'    (property "{name}" "{esc}" (at {at[0]:.2f} {at[1]:.2f} 0)\n'
                f'      (effects (font (size {size:.2f} {size:.2f})){hide_s})\n'
                f'    )')

    lines = [
        f'  (symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {int(rot)}) (unit 1)',
        '    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)',
        f'    (uuid {uid("sym:" + reference)})',
        prop("Reference", reference, (rx, ry), 1.27, hide_ref),
        prop("Value", value, (vx, vy), 1.27, hide_val),
        prop("Footprint", footprint, (x, y), 1.27, hide_footprint),
        prop("Datasheet", "", (x, y), 1.27, True),
        prop("Description", description, (x, y), 1.27, hide_description),
    ]
    for p in pins:
        lines.append(f'    (pin "{p}" (uuid {uid("pin:" + reference + ":" + p)}))')
    lines += [
        '    (instances',
        f'      (project "{PROJECT}"',
        f'        (path "/{ROOT_UUID}"',
        f'          (reference "{reference}") (unit 1)',
        '        )',
        '      )',
        '    )',
        '  )',
    ]
    return "\n".join(lines)


def wire(x1: float, y1: float, x2: float, y2: float, key: str) -> str:
    return (f'  (wire (pts (xy {x1:.2f} {y1:.2f}) (xy {x2:.2f} {y2:.2f}))\n'
            f'    (stroke (width 0) (type default)) (uuid {uid("wire:" + key)})\n'
            f'  )')


def label(text: str, x: float, y: float, justify: str, key: str) -> str:
    return (f'  (label "{text}" (at {x:.2f} {y:.2f} 0) (fields_autoplaced)\n'
            f'    (effects (font (size 1.27 1.27)) (justify {justify} bottom))\n'
            f'    (uuid {uid("label:" + key)})\n'
            f'  )')


def text_item(text: str, x: float, y: float, size: float = 1.27,
              thickness: float = 0.15, bold: bool = False, key: str = "") -> str:
    esc = text.replace("\\", "\\\\").replace('"', '\\"')
    th = f'\n        (thickness {thickness:.2f})' if thickness else ""
    return (f'  (text "{esc}"\n'
            f'    (exclude_from_sim no) (at {x:.2f} {y:.2f} 0)\n'
            f'    (effects (font (size {size:.2f} {size:.2f}){th}) (justify left bottom))\n'
            f'    (uuid {uid("text:" + key + ":" + text[:24])})\n'
            f'  )')


def main() -> None:
    OUT.mkdir(exist_ok=True)

    # ---- symbol library -------------------------------------------------
    sym_2x14, pins_2x14 = module_symbol(
        "UM982EB_Carrier_2x14", list(range(1, 29)), False,
        "UM982eb carrier mount, 2x14 interface. Pins 1-28 are J6 pins 1-28. "
        "Use F2x14 (6.5 mm female socket) or H2x14 (4.0 mm direct-solder) footprint.")
    sym_2x14_dbg, _ = module_symbol(
        "UM982EB_Carrier_2x14_DBG", list(range(1, 29)), True,
        "UM982eb carrier mount, 2x14 interface with debug pads 29-36 (J3/J4/J8/J9). "
        "Use generated 2x14 DBGH/DBGF footprint.")
    sym_2x10, pins_2x10 = module_symbol(
        "UM982EB_Carrier_2x10", list(range(5, 25)), False,
        "UM982eb carrier mount, 2x10 centre interface. Pins 5-24 are J6 pins 5-24 "
        "(pins 1-4 and 25-28 are not present). Use F2x10 or H2x10 footprint.")
    sym_2x10_dbg, _ = module_symbol(
        "UM982EB_Carrier_2x10_DBG", list(range(5, 25)), True,
        "UM982eb carrier mount, 2x10 centre interface (J6 pins 5-24) with debug pads "
        "29-36 (J3/J4/J8/J9). Use generated 2x10 DBGH/DBGF footprint.")

    lib_blocks = [sym_2x14, sym_2x14_dbg, sym_2x10, sym_2x10_dbg, vin_symbol()]
    sym_lib = ("(kicad_symbol_lib (version 20231120) "
               "(generator \"kicad_symbol_editor\") (generator_version \"8.0\")\n"
               + "\n".join(lib_blocks) + "\n)\n")
    (OUT / "UM982EB_Carrier.kicad_sym").write_text(sym_lib, encoding="utf-8", newline="\n")

    (OUT / "sym-lib-table").write_text(
        "(sym_lib_table\n"
        "  (version 7)\n"
        "  (lib (name \"UM982EB_Carrier\")(type \"KiCad\")"
        "(uri \"${KIPRJMOD}/UM982EB_Carrier.kicad_sym\")(options \"\")"
        "(descr \"UM982eb carrier module symbols\"))\n"
        ")\n", encoding="utf-8", newline="\n")
    (OUT / "fp-lib-table").write_text(
        "(fp_lib_table\n"
        "  (version 7)\n"
        "  (lib (name \"UM982EB_Carrier\")(type \"KiCad\")"
        "(uri \"${KIPRJMOD}/UM982EB_Carrier.pretty\")(options \"\")"
        "(descr \"UM982eb carrier footprints\"))\n"
        ")\n", encoding="utf-8", newline="\n")

    # ---- standard symbols for the embedded lib_symbols block ------------
    conn_src = find_std_lib("Connector_Generic.kicad_sym").read_text(encoding="utf-8")
    dev_src = find_std_lib("Device.kicad_sym").read_text(encoding="utf-8")
    power_src = find_std_lib("power.kicad_sym").read_text(encoding="utf-8")

    conn_1x02 = extract_symbol(conn_src, "Conn_01x02")
    conn_2x14 = extract_symbol(conn_src, "Conn_02x14_Odd_Even")
    cap_block = extract_symbol(dev_src, "C")
    gnd_block = extract_symbol(power_src, "GND")
    conn_1x02_pins = parse_symbol_pins(conn_1x02)
    conn_2x14_pins = parse_symbol_pins(conn_2x14)
    cap_pins = parse_symbol_pins(cap_block)

    embedded_libs = [
        embed_symbol(sym_2x14, "UM982EB_Carrier", "UM982EB_Carrier_2x14"),
        embed_symbol(sym_2x14_dbg, "UM982EB_Carrier", "UM982EB_Carrier_2x14_DBG"),
        embed_symbol(sym_2x10, "UM982EB_Carrier", "UM982EB_Carrier_2x10"),
        embed_symbol(sym_2x10_dbg, "UM982EB_Carrier", "UM982EB_Carrier_2x10_DBG"),
        embed_symbol(vin_symbol(), "UM982EB_Carrier", "VIN"),
        embed_symbol(conn_1x02, "Connector_Generic", "Conn_01x02"),
        embed_symbol(conn_2x14, "Connector_Generic", "Conn_02x14_Odd_Even"),
        embed_symbol(cap_block, "Device", "C"),
        embed_symbol(gnd_block, "power", "GND"),
    ]

    # ---- reference schematic --------------------------------------------
    items: list[str] = []

    def add(s: str) -> None:
        items.append(s)

    # Module J1 (2x14) and example host header J2.
    mod_x, mod_y = 78.0, 88.0
    for num, info in pins_2x14.items():
        px = mod_x + info["x"]
        py = mod_y - info["y"]
        if info["side"] == "right":
            add(wire(px, py, px + 4.45, py, f"j1-{num}"))
            add(label(info["name"], px + 4.45, py, "left", f"j1-{num}"))
        else:
            add(wire(px, py, px - 4.45, py, f"j1-{num}"))
            add(label(info["name"], px - 4.45, py, "right", f"j1-{num}"))
    add(symbol_instance(
        "UM982EB_Carrier:UM982EB_Carrier_2x14", mod_x, mod_y, 0,
        "J1", "UM982EB-Carrier",
        "UM982EB_Carrier:UM982EB-CAR-F2x14-S-H-H-DBGN",
        "UM982eb evaluation board on carrier; 2x14 J6 interface",
        [str(n) for n in sorted(pins_2x14)],
        ref_at=(mod_x, mod_y - 22.4), val_at=(mod_x, mod_y + 23.9)))

    host_x, host_y = 220.0, 88.0
    for num_s in sorted(conn_2x14_pins, key=lambda s: int(s)):
        num = int(num_s)
        sx, sy = conn_2x14_pins[num_s]
        px = host_x + sx
        py = host_y - sy
        net = PIN_NAMES[num]
        if sx < 0:
            add(wire(px, py, px - 4.45, py, f"j2-{num}"))
            add(label(net, px - 4.45, py, "right", f"j2-{num}"))
        else:
            add(wire(px, py, px + 4.45, py, f"j2-{num}"))
            add(label(net, px + 4.45, py, "left", f"j2-{num}"))
    add(symbol_instance(
        "Connector_Generic:Conn_02x14_Odd_Even", host_x, host_y, 0,
        "J2", "HOST_2x14",
        "Connector_PinHeader_2.54mm:PinHeader_2x14_P2.54mm_Vertical",
        "Example host interface header; replace with host MCU/connector",
        [str(n) for n in range(1, 29)],
        ref_at=(host_x, host_y - 21.4), val_at=(host_x, host_y + 21.4)))

    # Power input J3 and optional bulk capacitor C1.
    pwr_x, pwr_y = 45.0, 160.0
    j3_pins = []
    for num_s, net, just in (("1", "VIN", "left"), ("2", "GND", "left")):
        sx, sy = pin_transform(*conn_1x02_pins[num_s], 180.0)
        px = pwr_x + sx
        py = pwr_y - sy
        add(wire(px, py, px + 8.0, py, f"j3-{num_s}"))
        add(label(net, px + 8.0, py, just, f"j3-{num_s}"))
        j3_pins.append(num_s)
    add(symbol_instance(
        "Connector_Generic:Conn_01x02", pwr_x, pwr_y, 180,
        "J3", "PWR_IN",
        "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
        "Carrier power input: VIN (eval-board input) and GND",
        ["1", "2"],
        ref_at=(pwr_x, pwr_y - 7.1), val_at=(pwr_x, pwr_y + 8.9)))

    cap_x, cap_y = 94.0, 160.0
    c1_top = cap_y - cap_pins["1"][1]
    c1_bot = cap_y - cap_pins["2"][1]
    vin_y = c1_top - 5.08
    gnd_y = c1_bot + 5.08
    add(wire(cap_x, c1_top, cap_x, vin_y, "c1-top"))
    add(wire(cap_x, c1_bot, cap_x, gnd_y, "c1-bot"))
    add(symbol_instance(
        "Device:C", cap_x, cap_y, 0, "C1", "10uF",
        "Capacitor_SMD:C_0805_2012Metric",
        "Optional carrier VIN bulk capacitor",
        ["1", "2"], ref_at=(cap_x + 3.8, cap_y - 2.3),
        val_at=(cap_x + 3.8, cap_y + 2.3)))
    add(symbol_instance(
        "UM982EB_Carrier:VIN", cap_x, vin_y, 0, "#PWR01", "VIN", "",
        "VIN power symbol", ["1"],
        ref_at=(cap_x, vin_y + 5.08), val_at=(cap_x, vin_y - 3.56),
        hide_ref=True))
    add(symbol_instance(
        "power:GND", cap_x, gnd_y, 0, "#PWR02", "GND", "",
        "Ground power symbol", ["1"],
        ref_at=(cap_x, gnd_y + 5.08), val_at=(cap_x, gnd_y + 3.81),
        hide_ref=True))

    # Sheet text and notes.
    add(text_item("UM982EB CARRIER REFERENCE", 18.0, 24.0, 2.6, 0.36, key="title"))
    add(text_item("Passive carrier interface - module symbol, host breakout and optional VIN bulk capacitance",
                  18.0, 30.0, 1.35, 0.18, key="subtitle"))
    notes = [
        "J1 = UM982EB_Carrier_2x14 (shown); 2x10 symbol uses J6 pins 5-24 only.",
        "Footprints: F2x14/F2x10 = 6.5 mm standoffs + female socket;",
        "H2x14/H2x10 = 4.0 mm standoffs + direct-solder PTH; M3 screws at X1-X4.",
        "Eval board has its own 3.3 V LDO, 5 V LNA bias, input TVS,",
        "feedthrough capacitor and backup cell.",
        "Eval-board DNP links: R65 SDRY, R53 RTK, R57 ERR, R82/R85 I2C -",
        "populate before using those nets; add I2C pull-ups on the host side.",
        "Debug pads 29-36 = J3/J4/J8/J9 optional sockets/pass-through.",
    ]
    for i, txt in enumerate(notes):
        add(text_item(txt, 28.0, 118.0 + i * 3.9, 1.25, 0.15, key=f"note{i}"))
    add(text_item("J3: supply VIN on J6 pin 6; GND on J6 pins 14, 17, 20, 22.",
                  43.0, 181.0, 1.25, 0.15, key="power-note"))
    add(text_item("C1 optional carrier bulk capacitance; J2 is an example host header.",
                  43.0, 185.5, 1.25, 0.15, key="power-note2"))

    sch = f'''(kicad_sch (version 20230819) (generator eeschema)
  (uuid {ROOT_UUID})
  (paper "A4")
  (title_block
    (title "UM982EB carrier reference")
    (rev "1.0")
    (company "Fortney Manufacturing LLC")
    (comment 1 "Reference carrier circuit for the UM982eb evaluation board")
    (comment 2 "Passive routing, optional bulk input capacitor; see carrier-footprints/README.md")
  )
  (lib_symbols
{chr(10).join("    " + b.replace(chr(10), chr(10) + "    ") for b in embedded_libs)}
  )
{chr(10).join(items)}
  (sheet_instances
    (path "/" (page "1"))
  )
)
'''
    # Fix embedded library block: embed_symbol produced lines starting with '(';
    # indent each line by 4 spaces without double-indenting blank lines.
    (OUT / "UM982EB_Carrier.kicad_sch").write_text(sch, encoding="utf-8", newline="\n")
    print("wrote", OUT / "UM982EB_Carrier.kicad_sym")
    print("wrote", OUT / "UM982EB_Carrier.kicad_sch")
    print("wrote", OUT / "sym-lib-table", "and", OUT / "fp-lib-table")


if __name__ == "__main__":
    main()
