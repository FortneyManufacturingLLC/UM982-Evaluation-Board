<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982eb carrier footprints

Footprints for placing an off-the-shelf Unicore UM982eb on a carrier board.

Library: `UM982EB_Carrier.pretty/`
Origin: centre of the UM982eb board = (35.54, 22.735) mm from its top-left corner.

| Footprint | Description |
|---|---|
| `UM982EB_Holes_Outer4` | X1–X4 corner holes, NPTH Ø3.4 mm |
| `UM982EB_Holes_Inner4` | X5–X8 inner holes, NPTH Ø2.5 mm |
| `UM982EB_Holes_Medium4` | X9–X12 medium holes, NPTH Ø2.0 mm |
| `UM982EB_Holes_All8` | X1–X8 combined |
| `UM982EB_Holes_All12` | X1–X12 combined |
| `UM982EB_Carrier_StandIn` | all 12 holes plus eval-board outline, U1, J6 and J5/J7 markers on Fab |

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
