<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982eb carrier footprints

Footprints for placing an off-the-shelf Unicore UM982eb on a carrier board.

Library: `UM982EB_Carrier.pretty/`
Origin: centre of the UM982eb board = (35.54, 22.735) mm from its top-left corner.

| Footprint | Description |
|---|---|
| `UM982EB_Carrier_FemaleHeader` | **Recommended default mount.** All 12 holes (outer X1–X4 as plated solder-in standoff pads), 4× 7.6 mm solder-in threaded standoffs, 2×14 2.0 mm female header for J6, outline/markers and 3D models |
| `UM982EB_Carrier_DirectSolder` | Direct-solder mount: all 12 holes (outer X1–X4 as plated standoff pads), 4× 2.5 mm solder-in standoffs, 28 plated through-holes for soldering the eval-board J6 pins, outline/markers and 3D models |
| `UM982EB_Carrier_StandIn` | Hole-only mechanical stand-in: all 12 NPTH holes plus eval-board outline, U1, J6 and J5/J7 markers on Fab (use your own standoffs) |
| `UM982EB_Holes_Outer4` | X1–X4 corner holes, NPTH Ø3.4 mm |
| `UM982EB_Holes_Inner4` | X5–X8 inner holes, NPTH Ø2.5 mm |
| `UM982EB_Holes_Medium4` | X9–X12 medium holes, NPTH Ø2.0 mm |
| `UM982EB_Holes_All8` | X1–X8 combined |
| `UM982EB_Holes_All12` | X1–X12 combined |

## Mounting options

- **Female header + standoffs** (`UM982EB_Carrier_FemaleHeader`): the carrier has the 2×14 2.0 mm female socket for the eval-board J6 header and four solder-in hex standoffs. Standoff height is 7.6 mm, sized for the KiCad `PinSocket_2x14_P2.00mm_Vertical` model mated with the eval-board J6 header.
- **Direct solder + standoffs** (`UM982EB_Carrier_DirectSolder`): the carrier has 28 plated through-holes on the J6 pin grid; the eval-board J6 pins pass through and solder directly into the carrier. Standoff height is 2.5 mm so the pins protrude below the 1.6 mm carrier for solder fillets.
- **Own standoffs** (`UM982EB_Carrier_StandIn`, `UM982EB_Holes_*`): hole-only footprints with NPTH holes matching the eval board.

In both mount footprints, outer holes X1–X4 are plated Ø3.4 mm holes with 5.5 mm solder pads for the standoff flanges; inner X5–X8 and medium X9–X12 holes remain NPTH. The female-header footprints include 28 plated pads on the J6 grid (drill 0.8 mm, pad 1.35 mm); the direct-solder footprint uses 1.0 mm drill / 1.8 mm pads.

The standoff 3D models are in `carrier-footprints/3d/` (`solder_in_standoff_7p6mm.step`, `solder_in_standoff_2p5mm.step`). The footprints reference them as `${KIPRJMOD}/3d/...`, so copy `carrier-footprints/3d/` into your KiCad project as `3d/` (or adjust the model path) to see them in 3D. The female header model references KiCad's standard `${KICAD9_3DMODEL_DIR}` library.

Verify stack height, header mating depth, pad sizes and standoff body dimensions against the physical parts before ordering a carrier. `images/carrier_footprint_3d.png`, `images/carrier_mounted_3d.png` and `images/carrier_direct_solder_3d.png` show the demo carrier examples.

## Hole coordinates

Millimetres from the eval board's top-left corner.

| Hole | Group | Drill | X | Y | Source |
|---|---|---|---|---|---|
| X1 | outer | 3.4 mm | 3.32 | 5.61 | official vector drawing |
| X2 | outer | 3.4 mm | 67.79 | 5.61 | official vector drawing |
| X3 | outer | 3.4 mm | 3.32 | 39.88 | official vector drawing |
| X4 | outer | 3.4 mm | 67.79 | 39.88 | official vector drawing |
| X5 | inner | 2.5 mm | 10.06 | 4.70 | measured from manual top photo |
| X6 | inner | 2.5 mm | 56.02 | 4.72 | measured from manual top photo |
| X7 | inner | 2.5 mm | 10.17 | 40.78 | measured from manual top photo |
| X8 | inner | 2.5 mm | 56.04 | 40.80 | measured from manual top photo |
| X9 | medium | 2.0 mm | 10.06 | 8.73 | measured from manual top photo |
| X10 | medium | 2.0 mm | 56.00 | 8.75 | measured from manual top photo |
| X11 | medium | 2.0 mm | 10.17 | 36.78 | measured from manual top photo |
| X12 | medium | 2.0 mm | 56.06 | 36.74 | measured from manual top photo |

## Notes

- Add `UM982EB_Carrier.pretty` to your KiCad project footprint libraries and place the footprint you need. More than one may overlap if placed at the same origin; pick the one that matches your carrier.
- Holes are NPTH on the carrier. If you only want a placement/keepout guide, use `UM982EB_Carrier_StandIn` or delete the holes.
- Eval board outline: 71.08 × 45.47 mm, R2.54 corners. U1 centre (33.12, 22.73). J6 pads at X ≈ 67.0 / 69.0, Y ≈ 9.7…35.7. J5/J7 at (4.33, 13.48) and (4.33, 30.48).
- Verify hole sizes, inner/medium positions, J6 body overhang and pin-1 side, connector heights and standoff height against the physical board before fabrication.
- The eval board also has three small bare-copper fiducial dots near corners: (6.14, 1.22), (65.98, 1.30), (6.32, 43.57). They are represented in the KiCad board as bare pads, not in these carrier hole footprints.

## Generated configurator footprints (new)

The live configurator generates a configured footprint from the selected options (324 combinations):

- Mounting-hole groups X1-X4 / X5-X8 / X9-X12 each chosen as no hole, NPTH hole, or plated standoff pad with the real `solder_in_standoff_2p5mm.step` / `solder_in_standoff_7p6mm.step` model.
- J6 interface: 2x14 or 2x10 female-header lift (7.6 mm, standard KiCad `PinSocket` STEP model) or direct-solder holes (2.5 mm).
- Direct-solder interfaces automatically add 3.8 mm NPTH through-holes at the J5/J7 antenna-connector positions (world/eval-board coordinates 4.33,13.48 and 4.33,30.48) so populated underside MMCX connectors clear the carrier.
- Debug-port carrier option (J3/J4/J8/J9): no feature, eight plated pass-through holes (1.0 mm drill / 1.7 mm pad), or four 1x02 2.54 mm female standoffs mounted on the carrier (referencing the standard KiCad `PinSocket_1x02_P2.54mm_Vertical.step` model).
- Generated footprint coordinates are relative to the eval-board centre; standoff models use `${KIPRJMOD}/3d/...` and chassis sockets use `${KICAD9_3DMODEL_DIR}`.

The static example footprints in `UM982EB_Carrier.pretty/` are KiCad 9 reference footprints from the earlier carrier-board render; the configurator downloads are the richer generated variants. Regenerate the configurator library, detailed board GLB and viewer manifest with `python tools/generate_um982_viewer_assets.py` (see the top-level README).

