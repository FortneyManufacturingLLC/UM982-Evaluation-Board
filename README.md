<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
<h2 align="center">AgOpenNexus</h2>
<h1 align="center">UM982eb Evaluation Board</h1>

<p align="center">
  <strong>Unofficial KiCad reconstruction of the Unicore UM982eb RTK GNSS evaluation board</strong><br>
  <a href="https://nexuscommons.github.io/UM982-Evaluation-Board/"><strong>Open the interactive 3D configurator &rarr;</strong></a>
  &nbsp;·&nbsp; <a href="#carrier-footprints">Carrier footprints</a>
  &nbsp;·&nbsp; <a href="kicad/um982eb.kicad_pro">KiCad project</a>
</p>

<p align="center">
  <sub>KiCad 9 &nbsp;·&nbsp; 71.08 × 45.47 mm &nbsp;·&nbsp; 4-layer &nbsp;·&nbsp; CERN-OHL-S-2.0 / CC-BY-SA-4.0</sub>
</p>

| Top | Bottom |
|:---:|:---:|
| ![UM982eb top](images/3d_top.png) | ![UM982eb bottom](images/3d_bottom.png) |

> **Reference reconstruction, not a fab-ready board.** The schematic, placement, silkscreen and net assignments are complete; copper routing is not. Use this as a mechanical/assembly and schematic reference. Rebuilt from the schematics, assembly drawings and photos in the Unicore UM982eb User Manual R1.2; no official CAD files are public.

## Interactive viewer

[![UM982eb carrier configurator](images/interactive-viewer.png)](https://nexuscommons.github.io/UM982-Evaluation-Board/)

`docs/index.html` is a self-contained WebGL configurator built with the shared [`FortneyManufacturingLLC/hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer) engine. It shows the evaluation board on a 96 × 66 mm demo carrier and exports configured carrier footprints and 3D models.

| Eval board options | Carrier options |
|---|---|
| **J6 male pins:** 2×14, 2×10 centre pins, or none | **Mounting holes X1–X12:** no hole, NPTH hole, or SMT standoff |
| **PPS coaxial J1 / J2:** optional MMCX jacks | **J6 interface:** 2×14 or 2×10 female socket, or direct-solder holes |
| **Debug headers J3/J4/J8/J9:** optional 1×2 headers | **Debug ports:** no holes, pass-through holes, or female sockets |

Debug headers and carrier debug ports are linked: enabling the headers auto-selects carrier female sockets for a female interface or pass-through holes for direct-solder, and selecting a carrier debug option auto-enables the headers.

The demo carrier has detailed copper, silkscreen, standoffs and headers. The evaluation board itself is a reference reconstruction; its components and BOM are not modified for cost.

## Configuration identifiers

Each board and carrier build has an identifier, shown in the configurator, used in download filenames, and silkscreened on the hardware.

- **Board:** `UM982EB-{j6_pins}-PPS{pps_j2}{pps_j1}-DBG{dbg_ports}`
  - `j6_pins`: `2x14`, `2x10CP` (2×10 centre pins), or `0PINS`
  - `PPS`: first digit is PPS1 (J2), second is PPS2 (J1) — `PPS00`, `PPS10`, `PPS01`, or `PPS11`
  - `dbg_ports`: `DBG0` or `DBG4`
  - default, and silkscreened on the evaluation board: `UM982EB-2x14-PPS00-DBG0`
- **Carrier footprint:** `UM982EB-CAR-{interface}-{outer}-{inner}-{medium}-DBG{debug_iface}`
  - `interface`: `F2x14`, `F2x10` (female socket + 6.5 mm standoffs), or `H2x14`, `H2x10` (direct-solder holes + 4.0 mm standoffs)
  - `outer`, `inner`, `medium` holes: `S` standoff, `H` NPTH hole, `N` no hole
  - `debug_iface`: `DBGN` no holes, `DBGH` pass-through holes, `DBGF` female sockets
  - Generated footprints keep J6 pin numbering: 2x14 uses pads 1-28; the 2x10 centre-row variant uses pads 5-24 (not renumbered 1-20), and debug pads are always 29-36
  - default, and silkscreened on the carrier footprint: `UM982EB-CAR-F2x14-S-H-H-DBGN`

## Board

| | |
|---|---|
| **Size** | 71.08 × 45.47 mm, 2.54 mm corner radius, 1.6 mm, 4-layer |
| **Design** | 223 components, 126 nets |
| **Circuits** | UM982 module, 3.3 V LDO, 5 V boost for antenna bias, dual antenna feed/bias with FPF2004 protection, MS621T backup cell, 2×14 2 mm host header, 14 LEDs, test points and debug headers |
| **Status** | Placement, outline, silkscreen and nets done; copper not routed |

Other renders are in `images/`; `reports/` contains the schematic PDF, netlist and board STEP export.

## Carrier footprints

`carrier-footprints/UM982EB_Carrier.pretty/` provides footprints for mounting the eval board on a carrier board. Origin is the centre of the eval board.

| Footprint | Mounting |
|---|---|
| `UM982EB-CAR-F2x14-S-H-H-DBGN` | **Default.** 6.5 mm LCSC SMT standoffs on 6.4 mm SMD pads + 4.3 mm 2×14 female socket for J6 |
| `UM982EB-CAR-H2x14-S-H-H-DBGN` | 4.0 mm LCSC SMT standoffs (clears the 2.79 mm bottom-side battery holder) + 28 plated through-holes for direct-soldering the J6 pins + 6.5 mm J5/J7 antenna clearance holes |
| `UM982EB-CAR-STANDIN` | All 12 holes + outline/markers, no hardware (use your own standoffs) |
| `UM982EB-CAR-HOLES-OUTER4` · `INNER4` · `MEDIUM4` | Hole groups only (NPTH Ø3.4 / Ø2.5 / Ø2.0 mm) |
| `UM982EB-CAR-HOLES-ALL8` · `ALL12` | Combined hole sets |

Carrier hardware uses cheap LCSC parts: 2x14/2x10 male headers (`C56596886` / `C56596882`), 4.3 mm female sockets (`C22436146` / `C22373861`) and SMT standoffs (`C5301796` 6.5 mm and `C5301786` 4.0 mm above board). The standoffs use a 1.53 mm locating peg in a 4.22 mm carrier hole. Full part notes are in `carrier-footprints/README.md`; component sourcing notes for the eval board are in `manufacturing/LCSC_SOURCING.md`.

Schematic support is in `carrier-footprints/UM982EB_Carrier.kicad_sym` (named 2x14, 2x10, debug variants and `VIN` power symbol) with a self-contained reference carrier schematic in `carrier-footprints/UM982EB_Carrier.kicad_sch`. The reference circuit is passive and has one connector symbol only: the carrier-side J6 interface (`J1`) with net labels on all 28 pins and an optional 10 uF bulk capacitor across VIN/GND. Power enters through the J6 interface (`VIN` pin 6; `GND` pins 14/17/20/22); there is no separate 2-pin power connector or fixed host header. The eval board keeps its own 3.3 V LDO, 5 V LNA bias, input TVS/feedthrough and backup cell; carrier-side active circuitry is not required. See `carrier-footprints/README.md` for the symbol-to-footprint map and DNP-link notes.

![Carrier reference schematic](images/carrier_schematic.png)

| Female header + SMT standoffs | Eval board mounted | Direct solder |
|:---:|:---:|:---:|
| ![Carrier footprint](images/carrier_footprint_3d.png) | ![Eval board mounted on carrier](images/carrier_mounted_3d.png) | ![Direct-solder carrier footprint](images/carrier_direct_solder_3d.png) |

Inner and medium hole positions are photo-measured. Verify hole sizes, heights and clearances against the physical board before cutting a carrier.

## KiCad notes

- Open **`kicad/um982eb.kicad_pro`** in KiCad 9. The schematic is a clean redraw; the exported netlist matches the design data.
- The evaluation board carries its default configuration identifier `UM982EB-2x14-PPS00-DBG0` on the front silkscreen.
- Standard footprints come from the KiCad library. `UM982_LGA48` is reconstructed from the module datasheet: 48 perimeter pads at 1.27 mm pitch plus 35 thermal pads. Check it against Unicore's recommended land pattern before fabricating.
- Bottom-side placement follows the manual's bottom assembly drawing; most parts are within a few tenths of a millimetre, some ICs/test points closer to ±1 mm.
- The bottom exposed-copper pad, via grid, fiducials, bare-copper pads and medium holes are in `um982eb:UM982EB_BoardFeatures`.
- DRC has no shorts or clearance errors. Remaining courtyard overlaps come from tight official spacing; unrouted nets show as unconnected.
- `NC`/DNP parts such as R45 are intentionally unpopulated; their footprints and pads remain on the board.

## Repository map

| Path | Contents |
|---|---|
| `kicad/` | KiCad 9 project, footprints and STEP bodies |
| `carrier-footprints/` | Carrier footprints, schematic symbols/reference circuit, LCSC SMT standoff models |
| `manufacturing/` | BOM, placement, pin/net map, J6 pinout, LCSC sourcing notes |
| `models/` | Viewer GLBs, carrier outputs and related assets |
| `tools/` | Asset/export generators and snapshot capture |
| `reports/` | Schematic PDF, netlist and board STEP |
| `docs/` | Configurator page and `REFERENCES.md` |
| `images/` | Renders, reference drawings and carrier examples |

## Rebuilding assets

Generated images, GLBs and configurator files are rebuilt by `.github/workflows/render-images.yml` on release, manual dispatch and relevant pushes.

<details>
<summary>Local rebuild commands</summary>

```powershell
python tools/export_kicad_step_glbs.py
python tools/generate_um982_viewer_assets.py
python tools/render_carrier_schematic.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

See the script headers in `tools/` for KiCad/Python prerequisites. All 324 generated carrier footprints are loaded with KiCad `pcbnew`.
</details>

## References

See [`docs/REFERENCES.md`](docs/REFERENCES.md).

## Licensing

Copyright (c) 2026 Fortney Manufacturing LLC. See `NOTICE`, `THIRD_PARTY_NOTICES.md` and `GOVERNANCE.md`.

| Material | License |
|---|---|
| KiCad designs: `kicad/`, `carrier-footprints/`, `models/um982eb.glb` | CERN-OHL-S-2.0 (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`) |
| Mechanical CAD/STEP models, renders and drawings | CERN-OHL-S-2.0 |
| Documentation: `README.md`, `docs/`, `manufacturing/`, `carrier-footprints/README.md` | CC-BY-SA-4.0 (`LICENSES/CC-BY-SA-4.0.txt`) |
| Generated viewer code (`docs/index.html`), viewer manifest/workflow | GPL-3.0-only (viewer code; embedded GLB remains CERN-OHL-S-2.0) |
| Names, logos and trademarks | All rights reserved (`TRADEMARKS.md`) |

This is an unofficial reconstruction based on Unicore's published reference design. The licenses above cover Fortney Manufacturing LLC's original reconstruction work only; they do not grant rights to Unicore's design, documentation or trademarks. No alternative commercial license is currently offered — see `COMMERCIAL_LICENSING.md`. See the company policy at https://github.com/FortneyManufacturingLLC/governance#readme.

This repository is not affiliated with or endorsed by Unicore Communications. Unicore, UM982 and UM982eb are trademarks of Unicore Communications, Inc. Official Unicore manuals are not redistributed here.

<sub>Supported by <a href="https://fortneymfg.com">FortneyMFG</a>.</sub>
