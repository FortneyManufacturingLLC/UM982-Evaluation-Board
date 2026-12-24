<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982eb carrier footprints

Footprints for placing an off-the-shelf Unicore UM982eb on a carrier board.

Library: `UM982EB_Carrier.pretty/`
Origin: centre of the UM982eb board = (35.54, 22.735) mm from its top-left corner.

Carrier hardware defaults to cheap, in-stock LCSC parts:

| Function | LCSC part | Part | Price (qty break) |
|---|---|---|---:|
| J6 2x14 male header | `C56596886` | YXY-PZ2.0-2X14PIN-DIP | $0.0982 @5 (stock 465) |
| J6 2x10 male header | `C56596882` | YXY-PZ2.0-2X10PIN-DIP | $0.0701 @10 (stock 4980) |
| 2x14 female socket (4.3 mm) | `C22436146` | HC-PM200-4.3H-2x14PZ | $0.2925 @7 (stock 1862) |
| 2x10 female socket (4.3 mm) | `C22373861` | HC-PM200-4.3H-2x10PZ | $0.2082 @29 (stock 4002) |
| SMT standoff, female option | `C5301796` | SMTSOM365BTR M3x5.56xL6.5+1.53 mm (6.5 mm above board + 1.53 mm locating peg) | $0.1259 @5 (stock 3420) |
| SMT standoff, direct-solder option | `C5301786` | SMTSOM340BTR M3x5.56xL4+1.53 mm (4.0 mm above board + 1.53 mm locating peg; clears 2.79 mm battery holder) | $0.0775 @5 (stock 8005) |

The evaluation board itself is a reference reconstruction of the real Unicore UM982eb; its component list is intentionally not modified for cost. See `manufacturing/LCSC_SOURCING.md` for component notes.

## Footprint identifiers

Static and generated carrier footprints use the same configuration identifier:

`UM982EB-CAR-{interface}-{outer}-{inner}-{medium}-DBG{debug_iface}`

- `interface`: `F2x14` / `F2x10` (female socket + 6.5 mm standoffs) or `H2x14` / `H2x10` (direct-solder holes + 4.0 mm standoffs)
- `outer`, `inner`, `medium` holes: `S` standoff, `H` NPTH hole, `N` no hole
- `debug_iface`: `DBGN` no holes, `DBGH` pass-through holes, `DBGF` female sockets

The identifier is the footprint name and is also printed on the carrier `F.SilkS` layer.

| Footprint | Description |
|---|---|
| `UM982EB-CAR-F2x14-S-H-H-DBGN` | **Recommended default mount.** All 12 holes (outer X1–X4 as 6.4 mm SMD standoff pads + 4.22 mm NPTH locating holes), 4× LCSC C5301796 SMTSOM365BTR SMT threaded standoffs, LCSC C22436146 4.3 mm-high 2x14 2.0 mm female socket for J6, outline/markers and 3D models. Pairs with cheap LCSC male header C56596886 (2x14) or C56596882 (2x10). |
| `UM982EB-CAR-H2x14-S-H-H-DBGN` | Direct-solder mount: all 12 holes (outer X1–X4 as 6.4 mm SMD standoff pads + 4.22 mm NPTH locating holes), 4× LCSC C5301786 SMTSOM340BTR SMT standoffs (4.0 mm above board, clearing the 2.79 mm bottom-side BT1 battery holder), 28 plated through-holes for soldering the eval-board J6 pins directly (C56596886/C56596882 male header), 2× 6.5 mm NPTH J5/J7 antenna clearance holes, outline/markers and 3D models |
| `UM982EB-CAR-STANDIN` | Hole-only mechanical stand-in: all 12 NPTH holes plus eval-board outline, U1, J6 and J5/J7 markers on Fab (use your own standoffs) |
| `UM982EB-CAR-HOLES-OUTER4` | X1–X4 corner holes, NPTH Ø3.4 mm |
| `UM982EB-CAR-HOLES-INNER4` | X5–X8 inner holes, NPTH Ø2.5 mm |
| `UM982EB-CAR-HOLES-MEDIUM4` | X9–X12 medium holes, NPTH Ø2.0 mm |
| `UM982EB-CAR-HOLES-ALL8` | X1–X8 combined |
| `UM982EB-CAR-HOLES-ALL12` | X1–X12 combined |

## Mounting options

- **Female header + SMT standoffs** (`UM982EB-CAR-F2x14-S-H-H-DBGN`): the carrier has the LCSC C22436146 2×14 2.0 mm female socket (4.3 mm insulation height) for the eval-board J6 header and four LCSC C5301796 SMT threaded standoffs (6.5 mm above board; their 1.53 mm locating pegs go into the carrier). Stack: 4.3 mm socket + 2.0 mm male-header insulation height = 6.3 mm; the 6.5 mm standoff gives ~0.2 mm clearance and full pin engagement. Verify physical fit before fabrication.
- **Direct solder + SMT standoffs** (`UM982EB-CAR-H2x14-S-H-H-DBGN`): the carrier has 28 plated through-holes on the J6 pin grid; the eval-board J6 pins pass through and solder directly into the carrier. LCSC C5301786 SMTSOM340BTR SMT standoffs (4.0 mm above board; 1.53 mm locating peg into carrier) give the 4.0 mm lift needed to clear the 2.79 mm-tall bottom-side BT1 battery holder while leaving the J6 pins protruding through the 1.6 mm carrier for solder fillets (verify pin protrusion against the selected header batch). The 6.5 mm NPTH holes at J5/J7 let the underside MMCX connector bodies pass through and give finger/plug clearance for mating the antenna cables.
- **Own standoffs** (`UM982EB-CAR-STANDIN`, `UM982EB-CAR-HOLES-*`): hole-only footprints with NPTH holes matching the eval board.

In both mount footprints, outer holes X1–X4 are **6.4 mm SMD pads** on F.Cu/F.Mask/F.Paste plus a **4.22 mm NPTH locating hole** for the 1.53 mm underside peg of the SMT standoff; inner X5–X8 and medium X9–X12 holes remain NPTH. The female-header footprint includes 28 plated pads on the J6 grid (drill 0.8 mm, pad 1.35 mm) and the direct-solder footprint uses 1.0 mm drill / 1.8 mm pads; the direct-solder footprint also has the two 6.5 mm NPTH J5/J7 antenna holes at (4.33, 13.48) and (4.33, 30.48) mm. The male headers C56596886 (2x14) and C56596882 (2x10) fit the same 2.0 mm 2x14/2x10 grids.

The LCSC SMT standoff 3D models are in `carrier-footprints/3d/` (`smt_standoff_smtsom365btr.step`, `smt_standoff_smtsom340btr.step`). The footprints reference them as `${KIPRJMOD}/3d/...`, so copy `carrier-footprints/3d/` into your KiCad project as `3d/` (or adjust the model path) to see them in 3D. The female socket 3D model references KiCad's standard `${KICAD9_3DMODEL_DIR}` library and is scaled in Z (4.3/5.6) to represent the 4.3 mm-high LCSC C22436146/C22373861 socket.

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
- Holes are NPTH on the hole-only carrier footprints. In the two mount footprints, holes set to "standoff" become 6.4 mm SMD pads with 4.22 mm NPTH locating holes for LCSC SMTSOM SMT standoffs; the direct-solder footprint adds 6.5 mm NPTH J5/J7 antenna clearance holes.
- Eval board outline: 71.08 × 45.47 mm, R2.54 corners. U1 centre (33.12, 22.73). J6 pads at X ≈ 67.0 / 69.0, Y ≈ 9.7…35.7. J5/J7 at (4.33, 13.48) and (4.33, 30.48).
- Verify hole sizes, inner/medium positions, J6 body overhang and pin-1 side, connector heights and standoff height against the physical board before fabrication.
- The eval board also has three small bare-copper fiducial dots near corners: (6.14, 1.22), (65.98, 1.30), (6.32, 43.57). They are represented in the KiCad board as bare pads, not in these carrier hole footprints.

## Schematic symbols and reference carrier circuit

`UM982EB_Carrier.kicad_sym` provides the schematic symbols to pair with these footprints. `UM982EB_Carrier.kicad_sch` is a self-contained KiCad 8/9 reference carrier schematic; the `sym-lib-table` and `fp-lib-table` files in this folder map the `UM982EB_Carrier` library nickname so the example opens directly from here.

| Symbol | Electrical pins | Compatible footprints |
|---|---|---|
| `UM982EB_Carrier_2x14` | J6 pins `1-28` | `F2x14` / `H2x14` static and generated 2x14 footprints |
| `UM982EB_Carrier_2x14_DBG` | J6 pins `1-28` + debug pads `29-36` | Generated 2x14 `DBGH` / `DBGF` footprints |
| `UM982EB_Carrier_2x10` | J6 pins `5-24` (no pins `1-4`, `25-28`) | `F2x10` / `H2x10` footprints |
| `UM982EB_Carrier_2x10_DBG` | J6 pins `5-24` + debug pads `29-36` | Generated 2x10 `DBGH` / `DBGF` footprints |
| `VIN` | Power symbol | Carrier input rail (`J6` pin 6) |

The 2x10 pins keep the eval-board J6 numbers `5-24` rather than renumbering to `1-20`. Debug pads `29-36` map to the optional `J3/J4/J8/J9` carrier holes/sockets (`J3_1`, `J3_2`, `J4_1`, `J4_2`, `J8_1`, `J8_2`, `J9_1`, `J9_2`). Female-header and direct-solder mounts share the same electrical pinout; assign the footprint that matches the mounting choice.

Reference circuit (`UM982EB_Carrier.kicad_sch`):

- `J1` - `UM982EB_Carrier_2x14` is the **only connector symbol**: it is the carrier-side representation of the eval-board J6 interface (shown with the default `F2x14` footprint). The 28 pins carry net labels for routing into the rest of your carrier design.
- **Power** enters through `J1`: supply `VIN` on `J6` pin 6 and `GND` on pins `14, 17, 20, 22`. There is no separate 2-pin power connector on the carrier; feed those nets from your host connector, regulator or other carrier circuitry.
- `C1` - optional 10 uF carrier-side `VIN` bulk capacitor. No active circuitry is required on the carrier: the eval board carries its own 3.3 V LDO, 5 V LNA bias boost, input TVS, feedthrough capacitor and backup cell.
- There is no separate fixed host header in the reference schematic; add whatever host MCU/connector or additional carrier circuitry your design needs.
- Populate eval-board DNP 0 ohm links `R65` (`SPIS_SDRY`), `R53` (`RTK_R`), `R57` (`ERR_R`) and `R82`/`R85` (`SDA1_R`/`SCL1_R`) before using those nets; add I2C pull-ups on the host side if enabling I2C.

The schematic is generated by `python tools/generate_carrier_schematic.py` and the README snapshot `images/carrier_schematic.png` is rendered automatically by `python tools/render_carrier_schematic.py` (also run in the cloud workflow).

![Carrier reference schematic](../images/carrier_schematic.png)

## Generated configurator footprints

The live configurator generates a configured footprint from the selected options (324 combinations):

- Mounting-hole groups X1-X4 / X5-X8 / X9-X12 each chosen as no hole, NPTH hole, or 6.4 mm SMD standoff pad with 4.22 mm NPTH locating hole and the LCSC `smt_standoff_smtsom340btr.step` / `smt_standoff_smtsom365btr.step` model.
- J6 interface: 2x14 or 2x10 female-header lift (nominal 6.5 mm, LCSC C22436146 / C22373861 4.3 mm-high sockets) or direct-solder holes (nominal 4.0 mm lift to clear the 2.79 mm BT1 battery holder, LCSC C5301786 SMTSOM340BTR SMT standoffs). The 2x14/2x10 male pins use cheap LCSC C56596886 / C56596882 headers. **Pin numbering stays in eval-board J6 coordinates:** 2x14 pads are numbered 1-28, while the 2x10 centre-row variant keeps J6 pin numbers 5-24 rather than renumbering them 1-20. This lets one 28-pin schematic symbol (J6 pins 1-28, with unused pins present only on the interface variant that supports them) work across all variants.
- Direct-solder interfaces automatically add 6.5 mm NPTH through-holes at the J5/J7 antenna-connector positions (world/eval-board coordinates 4.33,13.48 and 4.33,30.48) so populated underside MMCX connectors and their mating plugs have clearance through the carrier; the static `UM982EB-CAR-H2x14-S-H-H-DBGN` footprint has the same holes.
- Debug-port carrier option (J3/J4/J8/J9): no feature, eight plated pass-through holes (1.0 mm drill / 1.7 mm pad), or four 1x02 2.54 mm female standoffs mounted on the carrier (referencing the standard KiCad `PinSocket_1x02_P2.54mm_Vertical.step` model). Debug pads are always numbered 29-36 on every interface variant, so they never collide with 2x10 J6 pin numbers. In the configurator the eval-board debug-header checkbox and carrier debug option auto-select each other: female interfaces pick carrier sockets, direct-solder interfaces pick pass-through holes, and choosing either carrier debug option enables the eval-board headers.
- Generated footprint coordinates are relative to the eval-board centre; standoff models use `${KIPRJMOD}/3d/...` and chassis sockets use `${KICAD9_3DMODEL_DIR}`. The configured footprint name, `Value` and `F.SilkS` identifier all match the carrier identifier.

The static footprints in `UM982EB_Carrier.pretty/` are KiCad 9 reference footprints matching the default carrier-board examples; the configurator downloads are the richer generated variants. Regenerate the configurator library, detailed board GLB and viewer manifest with `python tools/generate_um982_viewer_assets.py` (see the top-level README).
