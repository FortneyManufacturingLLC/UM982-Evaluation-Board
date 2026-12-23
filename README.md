<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982 Evaluation Board

Unofficial KiCad reconstruction of the Unicore UM982eb evaluation board, the carrier for the UM982 dual-antenna RTK GNSS module. Rebuilt from the schematics, assembly drawings and board photos in the UM982eb User Manual R1.2; no official CAD files are public.

![UM982eb top](images/3d_top.png)
![UM982eb bottom](images/3d_bottom.png)

## Interactive viewer

[Open the live 3D viewer and carrier configurator &rarr;](https://fortneymanufacturingllc.github.io/UM982-Evaluation-Board/)

![Carrier configurator](images/interactive-viewer.png)

`docs/index.html` is a self-contained WebGL configurator built with the shared [`FortneyManufacturingLLC/hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer) engine. It shows the UM982eb board on a 96 × 66 mm demo carrier and lets you toggle the board, J6 male pins (2×14, 2×10 or none), optional PPS/debug connectors, carrier holes/standoffs, J6 interface, and debug-port options. It also exports configured carrier footprints, 3D model bundles and GLBs.

The evaluation board is a reference reconstruction; its components and BOM are not modified for cost. Carrier footprints use cheap LCSC hardware. See `manufacturing/LCSC_SOURCING.md` and `carrier-footprints/README.md` for part numbers and sourcing notes.

## Board

- 71.08 × 45.47 mm, 2.54 mm corner radius, 1.6 mm, 4-layer
- 223 components, 126 nets
- UM982 module, 3.3 V LDO, 5 V boost for antenna bias, dual antenna bias/feed with FPF2004 short protection, MS621T backup cell, 2×14 2 mm host header, 14 indicator LEDs, test points and debug headers
- Placement, outline, silkscreen and net assignments are done; copper routing is not. Treat this as a mechanical/assembly and schematic reference, not a fab-ready routed board.

Other views are in `images/`; `reports/` has the schematic PDF, netlist and board STEP.

## Repository layout

```
kicad/              KiCad 9 project and footprints (open kicad/um982eb.kicad_pro)
carrier-footprints/ carrier mount footprints + LCSC SMT standoff STEP models
manufacturing/      BOM, placement, pin/net map, J6 pinout, LCSC sourcing notes
models/             viewer GLBs, carrier outputs and related assets
tools/              asset and export generators
docs/               configurator page and REFERENCES.md
images/             renders, reference drawings and carrier examples
reports/            schematic PDF, netlist, board STEP
```

## Carrier footprints

`carrier-footprints/UM982EB_Carrier.pretty/` has footprints for mounting the eval board on a carrier. Origin is the centre of the eval board.

| Footprint | Mounting |
|---|---|
| `UM982EB_Carrier_FemaleHeader` | **Default.** 6.5 mm LCSC SMT standoffs on 6.4 mm SMD pads + 4.3 mm 2×14 female socket for J6 |
| `UM982EB_Carrier_DirectSolder` | 2.5 mm LCSC SMT standoffs + 28 plated through-holes for direct-soldering the J6 pins |
| `UM982EB_Carrier_StandIn` | All 12 holes + outline/markers, no hardware (use your own standoffs) |
| `UM982EB_Holes_Outer4` / `Inner4` / `Medium4` | Hole groups only (NPTH Ø3.4 / Ø2.5 / Ø2.0 mm) |
| `UM982EB_Holes_All8` / `All12` | Combined hole sets |

The carrier hardware uses LCSC parts: 2×14/2×10 male headers (`C56596886` / `C56596882`), 4.3 mm female sockets (`C22436146` / `C22373861`) and SMT standoffs (`C5301796` 6.5 mm above board and `C49236535` 2.5 mm above board). The standoffs have a 1.53 mm locating peg that goes into a 4.22 mm carrier hole. Details are in `carrier-footprints/README.md`.

Coordinates and hole notes are in `carrier-footprints/README.md`; `images/carrier_reference.png` shows the hole layout. Inner and medium hole positions are photo-measured — verify them against the physical board before cutting a carrier.

### Carrier board examples

![Carrier footprint with female header and SMT standoffs](images/carrier_footprint_3d.png)
![Eval board mounted on carrier](images/carrier_mounted_3d.png)
![Direct-solder carrier footprint](images/carrier_direct_solder_3d.png)

## KiCad notes

- Open with KiCad 9 (`kicad/um982eb.kicad_pro`). The schematic is a clean redraw; the exported netlist matches the design data.
- Standard footprints come from the KiCad library. `UM982_LGA48` is reconstructed from the module datasheet: 48 perimeter pads at 1.27 mm pitch plus 35 thermal pads. Check it against Unicore's recommended land pattern before fabricating.
- Bottom-side placement comes from the manual's bottom assembly drawing; most parts are within a few tenths of a millimetre, some ICs/test points closer to ±1 mm.
- The bottom exposed-copper pad, via grid, fiducials, bare-copper pads and medium holes are in `um982eb:UM982EB_BoardFeatures`.
- DRC has no shorts or clearance errors; remaining courtyard overlaps come from tight official spacing, and unrouted nets show as unconnected.
- `NC`/DNP parts such as R45 are intentionally unpopulated; their footprints and pads remain on the board.

## Rebuilding assets

Generated images, GLBs and configurator files are rebuilt by `.github/workflows/render-images.yml` on release, manual dispatch and relevant pushes. Locally, the main steps are:

```powershell
python tools/export_kicad_step_glbs.py
python tools/generate_um982_viewer_assets.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
```

See the headers of the scripts in `tools/` for KiCad/Python prerequisites. All 324 generated carrier footprints are loaded with KiCad `pcbnew`. Verify hole positions, heights, clearances and footprints against physical parts before fabrication.

## References

See `docs/REFERENCES.md`.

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
