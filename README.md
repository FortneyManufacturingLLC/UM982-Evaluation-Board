<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982 Evaluation Board

Unofficial KiCad reconstruction of the Unicore UM982eb evaluation board — the carrier board for the Unicore UM982 dual-antenna RTK GNSS module.

Rebuilt from the vector schematics, assembly drawings and board photos in the UM982eb User Manual R1.2. There are no public official CAD files for this board.

![UM982eb top](images/3d_top.png)
![UM982eb bottom](images/3d_bottom.png)

## Board

- 71.08 × 45.47 mm, 2.54 mm corner radius, 1.6 mm, 4-layer
- 223 components, 126 nets
- UM982 module, 3.3 V LDO, 5 V boost for antenna bias, dual antenna bias/feed with FPF2004 short protection, MS621T backup cell, 2×14 2 mm host header, 14 indicator LEDs, test points and debug headers
- Placement, outline, silkscreen graphics and net assignments are done; copper routing is not. Treat this as a mechanical/assembly and schematic reference, not a fab-ready routed board.

Other views are in `images/`: 2D top/bottom renders, schematic preview, the carrier reference drawing and carrier board examples. `reports/schematic.pdf`, `reports/um982eb.net` and `reports/um982eb_3d.step` are also included.

## Repository layout

```
kicad/                         KiCad 9 project (open kicad/um982eb.kicad_pro)
  um982eb.kicad_pro/.kicad_sch/.kicad_pcb/.kicad_sym
  um982eb.pretty/              footprints
  3d/                          STEP bodies for U1 (UM982) and FC1
carrier-footprints/            mounting-hole footprints for a carrier board
manufacturing/                 BOM, placement, pin/net map, J6 pinout
images/                        renders and reference drawing
reports/                       schematic PDF, netlist export, STEP export
docs/REFERENCES.md             source documents and links
```

## Carrier footprints

`carrier-footprints/UM982EB_Carrier.pretty/` contains footprints for mounting the eval board on a carrier. Origin is the centre of the eval board.

| Footprint | Holes |
|---|---|
| `UM982EB_Holes_Outer4` | X1–X4 corner holes, NPTH Ø3.4 mm |
| `UM982EB_Holes_Inner4` | X5–X8 inner holes, NPTH Ø2.5 mm |
| `UM982EB_Holes_Medium4` | X9–X12 medium holes, NPTH Ø2.0 mm |
| `UM982EB_Holes_All8` | outer + inner (8 holes) |
| `UM982EB_Holes_All12` | outer + inner + medium (12 holes) |
| `UM982EB_Carrier_StandIn` | all 12 holes plus eval-board outline, U1, J6 and J5/J7 markers |

Coordinates and notes are in `carrier-footprints/README.md`; `images/carrier_reference.png` shows the hole layout. Outer hole centres and the board outline come from the official vector drawing. Inner and medium hole sizes/positions are photo-measured — check them against the physical board before cutting a carrier. The eval board also has three small bare-copper fiducial dots at the corners; they are in the KiCad board as bare pads, not carrier holes.

### Carrier board example

`UM982EB_Carrier_StandIn` placed on a simple 96 × 66 mm demo carrier, bare and with the eval board mounted:

![Carrier footprint](images/carrier_footprint_3d.png)
![Eval board mounted on carrier](images/carrier_mounted_3d.png)

## KiCad notes

- Open with KiCad 9 (`kicad/um982eb.kicad_pro`). The schematic is a clean redraw using global labels; the exported netlist matches the design data.
- Standard package footprints come from the KiCad library. The UM982 footprint (`UM982_LGA48`) is reconstructed from the module datasheet: 48 perimeter pads at 1.27 mm pitch plus 35 thermal pads. Check it against Unicore's recommended land pattern before fabricating.
- Bottom-side placement was extracted from the manual's bottom assembly drawing; most parts are within a few tenths of a millimetre, some ICs/test points closer to ±1 mm.
- The bottom exposed-copper pad, via grid, three fiducials, bare-copper pads and medium holes are in `UM982EB_BoardFeatures`.
- Known DRC notes: no shorts or clearance errors; remaining courtyard overlaps are from tight official spacing, and unrouted nets show as unconnected. Silkscreen labels and bottom-side passive value codes are matched to the official photos.
- R45 and the other `NC`/DNP parts are deliberately unpopulated per the schematic; their footprints/pads are on the board.

## References

See `docs/REFERENCES.md`.

## Licensing

Copyright (c) 2026 Fortney Manufacturing LLC. See `NOTICE`, `THIRD_PARTY_NOTICES.md` and `GOVERNANCE.md`.

| Material | License |
|---|---|
| KiCad designs: `kicad/`, `carrier-footprints/` | CERN-OHL-S-2.0 (`LICENSE`, `LICENSES/CERN-OHL-S-2.0.txt`) |
| Mechanical CAD/STEP models, renders and drawings | CERN-OHL-S-2.0 |
| Documentation: `README.md`, `docs/`, `manufacturing/`, `carrier-footprints/README.md` | CC-BY-SA-4.0 (`LICENSES/CC-BY-SA-4.0.txt`) |
| Names, logos and trademarks | All rights reserved (`TRADEMARKS.md`) |

This is an unofficial reconstruction based on Unicore's published reference design. The licenses above cover Fortney Manufacturing LLC's original reconstruction work only; they do not grant rights to Unicore's design, documentation or trademarks. No alternative commercial license is currently offered — see `COMMERCIAL_LICENSING.md`. See the company policy at https://github.com/FortneyManufacturingLLC/governance#readme.

These licensing choices are guided by Fortney Manufacturing LLC's [Open Source, Community Stewardship & Intellectual Property Policy](https://github.com/FortneyManufacturingLLC/governance#readme), which explains how we choose licenses, handle contributions and steward community projects.

This repository is not affiliated with or endorsed by Unicore Communications. Unicore, UM982 and UM982eb are trademarks of Unicore Communications, Inc. Official Unicore manuals are not redistributed here.
