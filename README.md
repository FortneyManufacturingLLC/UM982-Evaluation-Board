# UM982 Evaluation Board — KiCad reconstruction

[![KiCad 9](https://img.shields.io/badge/KiCad-9.0-2f6fed)](https://www.kicad.org/)
![Not affiliated with Unicore](https://img.shields.io/badge/unofficial-reconstruction-orange)

An open, source-controlled KiCad reconstruction of the **Unicore UM982eb** evaluation board — the carrier board for the Unicore UM982 dual-antenna RTK GNSS positioning & heading module.

Built from the full vector schematics, assembly drawings and PCB photos in the official **UM982eb User Manual R1.2** (no official CAD files exist publicly). Includes the complete schematic/netlist, placed PCB, reconstructed 3D models, assembly/manufacturing data, and **ready-to-use carrier-board mounting footprints**.

<p align="center">
  <img src="images/3d_top.png" alt="UM982eb 3D render — top side" width="100%">
</p>

<p align="center">
  <img src="images/3d_bottom.png" alt="UM982eb 3D render — bottom side" width="100%">
</p>

---

## ✨ What's inside

| | |
|---|---|
| **PCB** | 71.08 × 45.47 mm, 2.54 mm corner radius, 1.6 mm, 4-layer |
| **Schematic** | 223 components, 126 nets — complete from manual Appendix sheets 3 & 4; ERC **0 errors**; exported netlist verified pin-for-pin |
| **PCB status** | Placement + outline + net-assigned pads + silkscreen; **0 shorts, 0 clearance errors, 0 edge errors, 0 malformed-outline errors**; **not routed** (0 tracks/zones), so it is a mechanical/assembly & reference-design CAD model, not a fab-ready routed board |
| **Coverage** | UM982 module footprint, 3.3 V LDO (`TPS7A8101DRB`), 5 V boost for antenna bias (`LT3467AIDDB`), dual FPF2004 antenna short protection, antenna feed/bias networks, `MS621T` backup cell, 28-pin 2.0 mm host connector, 14 status LEDs, test points, debug headers |
| **Extras** | Carrier mounting-hole footprints (4 outer / 4 inner / all 8 / full stand-in), BOM, placement, pin->net CSV, JLCPCB prototype notes, 3D renders, STEP export, DXF export |

### More views

| 2D top | 2D bottom (mirrored) |
|---|---|
| ![2D top](images/pcb_top.png) | ![2D bottom](images/pcb_bottom.png) |

<p align="center">
  <img src="images/schematic_preview.png" alt="Schematic preview" width="100%">
</p>

---

## 📁 Repository layout

```
├─ kicad/                         KiCad 9 project (open kicad/um982eb.kicad_pro)
│  ├─ um982eb.kicad_pro / .kicad_sch / .kicad_pcb / .kicad_sym
│  ├─ um982eb.pretty/             project footprints
│  ├─ 3d/                         STEP models for UM982 module & FC1
│  └─ sym-lib-table, fp-lib-table
├─ carrier-footprints/            footprints for your carrier board
│  ├─ UM982EB_Carrier.pretty/
│  │  ├─ UM982EB_Holes_Outer4.kicad_mod      (X1–X4, Ø3.4 mm NPTH)
│  │  ├─ UM982EB_Holes_Inner4.kicad_mod      (X5–X8, Ø2.5 mm NPTH, estimated)
│  │  ├─ UM982EB_Holes_All8.kicad_mod        (all 8 holes)
│  │  └─ UM982EB_Carrier_StandIn.kicad_mod   (outline/keepout + 8 holes + U1/J6/J5/J7 markers)
│  └─ README.md                   carrier footprint usage & coordinates
├─ manufacturing/
│  ├─ bom.csv                     full BOM (223 components incl. DNP flags)
│  ├─ bom_prototype_no_leds.csv   prototype variant with D1–D14 LEDs marked DNP
│  ├─ placement.csv               side, X/Y mm, rotation, footprint, source
│  ├─ netlist_pins.csv            every pin → net
│  └─ J6_pinout.csv               J6 28-pin host connector map
├─ images/                        renders & mechanical reference drawing
├─ reports/
│  ├─ schematic.pdf               full A0 schematic
│  ├─ drc.json / erc.json         current DRC / ERC reports
│  ├─ um982eb.net                 KiCad netlist export
│  ├─ um982eb_3d.step             board + available 3D models
│  ├─ mechanical_dxf/             Edge.Cuts / Silk / Fab DXF exports
│  └─ pcb_top.svg / pcb_bottom_mirrored.svg
├─ scripts/                       generators & data used to build the project
└─ docs/REFERENCES.md             official docs & links
```

---

## 📐 Carrier-board footprints

Use these when placing the off-the-shelf UM982eb on your own carrier PCB. All have **origin at the eval-board centre (35.54, 22.735 mm from its top-left corner)**, top view, mm.

<p align="center">
  <img src="images/carrier_reference.png" alt="UM982eb carrier reference drawing" width="100%">
</p>

| Footprint | Holes | Drill | Notes |
|---|---|---|---|
| `UM982EB_Holes_Outer4` | X1–X4 corner holes | **3.4 mm** NPTH (M3 clearance) | Positions exact from official drawing |
| `UM982EB_Holes_Inner4` | X5–X8 inner holes | **2.5 mm** NPTH | Positions **photo-estimated** — verify on real board |
| `UM982EB_Holes_All8` | all 8 | 3.4 / 2.5 mm | Combined pattern |
| `UM982EB_Carrier_StandIn` | all 8 + outline | 3.4 / 2.5 mm | Adds eval-board outline/keepout, U1, J6, J5/J7 locations |

**Hole coordinates (mm from top-left corner of the eval board):**

| Outer (official) | X | Y | | Inner (photo-estimated) | X | Y |
|---|---|---|---|---|---|---|
| X1 | 3.32 | 5.61 | | X5 | 10.20 | 4.70 |
| X2 | 67.79 | 5.61 | | X6 | 56.10 | 4.70 |
| X3 | 3.32 | 39.88 | | X7 | 10.20 | 40.40 |
| X4 | 67.79 | 39.88 | | X8 | 56.10 | 40.40 |

- Footprints contain **NPTH holes on the carrier** sized for M3 screws / standoffs (outer) and alignment pins/standoffs (inner). If you only need a placement/keepout guide, place `UM982EB_Carrier_StandIn` or delete the pads.
- To add the library in KiCad: *Preferences → Manage Footprint Libraries → Project Specific Libraries → Add existing library* and point it at `carrier-footprints/UM982EB_Carrier.pretty`.
- **Before cutting a carrier:** verify hole sizes, inner-hole positions, J6 mating connector overhang/pin-1 orientation and component heights on the physical UM982eb you buy. See `carrier-footprints/README.md` for the full checklist.

---

## 🔌 KiCad project

Open **`kicad/um982eb.kicad_pro`** in KiCad 9 (KiCad 8 may open the schematic/board with warnings; generated with KiCad 9.0.9).

- The schematic is a clean single-sheet redraw organised as a two-pin component grid + functional blocks on the right, using global labels for all nets. It is electrically complete and verified, not a pixel copy of Unicore's drawing.
- The PCB is **placement-accurate** — outline, U1 module, LEDs, corner holes and most bottom-side parts are at official drawing positions (bottom placement extracted from the assembly drawing; see `manufacturing/placement.csv` for per-part source/coordinates).
- The `um982eb_3d.step` export and 3D renders include KiCad library 3D models for standard footprints plus custom STEP bodies for the UM982 module (`kicad/3d/UM982.step`) and FC1 (`kicad/3d/NFM21P.step`).

### Known limitations / confidence

- **No copper routing, planes or Gerbers.** Nets/pads are complete but tracks = 0, zones = 0. Route and run final DRC before fabrication.
- **UM982 module land pattern** is reconstructed from the datasheet mechanical drawing (48 perimeter pads 1.27 mm pitch + 35 thermal GND pads `Y1…Y35` at 2.1 mm pitch) — confirm against Unicore's recommended footprint.
- **Bottom-side placement** is ±0.3–0.6 mm typical, ±1 mm for some ICs/test points.
- **Inner holes X5–X8** are photo-measured estimates; outer holes X1–X4 and the board outline are exact from the official vector assembly drawing.
- 49 courtyard-only overlaps remain (official packing is tighter than KiCad default courtyards; no copper conflict). DRC also shows expected unconnected-net items and silkscreen text warnings.
- Official manuals are **not mirrored here** for copyright reasons; links are in [`docs/REFERENCES.md`](docs/REFERENCES.md).

---

## 🏭 Manufacturing notes

- Populated design (excluding U1 module & DNP refs): **165 SMD parts + J6 + 2× MMCX + UM982 (hand/reflow later)**. `bom_prototype_no_leds.csv` additionally marks the 14 LEDs DNP for a single-sided prototype run.
- For 10 prototypes: omit LEDs (only the top-side SMD parts), run **JLCPCB Economic PCBA on the bottom side only**, and hand-solder LEDs + J6/MMCX + UM982. See `docs/REFERENCES.md` and the notes below for ballparks.
- For 200 boards: double-sided SMT or bottom-only SMT; the UM982 modules dominate the total cost.

---

## 📚 References & credits

See [`docs/REFERENCES.md`](docs/REFERENCES.md). Primary source: **Unicore UM982eb User Manual R1.2** (schematic sheets 3 & 4, assembly top/bottom, vector drawings).

**Disclaimer:** unofficial community reconstruction, not affiliated with or endorsed by Unicore Communications. Unicore, UM982 and UM982eb are trademarks of their respective owner. Verify all mechanical and electrical details against the real hardware before manufacturing.

## License

MIT — see [LICENSE](LICENSE). Official Unicore documentation remains © Unicore Communications, Inc. and is linked, not redistributed.
