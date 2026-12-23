# UM982eb carrier footprints

Footprints for placing an off-the-shelf Unicore UM982eb on a larger carrier PCB.

**Library folder:** `UM982EB_Carrier.pretty/`
**Origin:** centre of the UM982eb board = (35.54, 22.735) mm from its top-left corner.
**View:** top view, mm, X → right, Y → down (footprint local Y is flipped in KiCad; coordinates below are evaluated/tested in KiCad 9).

| Footprint | Description |
|---|---|
| `UM982EB_Holes_Outer4` | 4 outer corner holes X1–X4, NPTH ⌀3.4 mm drill. Eval-board outline on Silk/Fab/Courtyard. |
| `UM982EB_Holes_Inner4` | 4 inner holes X5–X8, NPTH ⌀2.5 mm drill. **Photo-estimated positions.** |
| `UM982EB_Holes_All8` | All 8 holes combined (outer ⌀3.4 mm + inner ⌀2.5 mm). |
| `UM982EB_Carrier_StandIn` | Everything above + U1 (21×16 mm), J6 header zone, J5/J7 MMCX locations on Fab. Mechanical stand-in/keepout aid. |

## Hole coordinates

Coordinates are mm from the eval board's top-left corner.

| Hole | Type | Drill | X | Y | Confidence |
|---|---|---|---|---|---|
| X1 | outer | 3.4 mm | 3.32 | 5.61 | exact from vector drawing |
| X2 | outer | 3.4 mm | 67.79 | 5.61 | exact |
| X3 | outer | 3.4 mm | 3.32 | 39.88 | exact |
| X4 | outer | 3.4 mm | 67.79 | 39.88 | exact |
| X5 | inner | 2.5 mm | 10.20 | 4.70 | photo-estimated (±0.5–1 mm) |
| X6 | inner | 2.5 mm | 56.10 | 4.70 | photo-estimated |
| X7 | inner | 2.5 mm | 10.20 | 40.40 | photo-estimated |
| X8 | inner | 2.5 mm | 56.10 | 40.40 | photo-estimated |

Relative to the footprint origin (board centre):

| Hole | dx | dy |
|---|---|---|
| X1 | −32.22 | −17.125 |
| X2 | +32.25 | −17.125 |
| X3 | −32.22 | +17.145 |
| X4 | +32.25 | +17.145 |
| X5 | −25.34 | −18.035 |
| X6 | +20.56 | −18.035 |
| X7 | −25.34 | +17.665 |
| X8 | +20.56 | +17.665 |

## Usage

1. In KiCad: *Preferences → Manage Footprint Libraries → Project Specific Libraries* → add `UM982EB_Carrier.pretty` (nickname e.g. `UM982EB_Carrier`).
2. Place the desired footprint on your carrier. Either place your own M3/standoff holes separately and use the footprint as a guide, or keep the NPTH holes as the carrier mounting holes.
3. Layout reference: eval-board outline **71.08 × 45.47 mm**, corner radius **2.54 mm**; UM982 module centre at (33.12, 22.73) mm; J6 right-angle 2×14 2.0 mm header along the right edge at X ≈ 67→69 mm, Y ≈ 9.7→35.7 mm; J5/J7 antenna MMCX at (4.33, 13.48) and (4.33, 30.48).

## Verify on the physical board before fabricating a carrier

- Actual outer/inner hole diameters — we modelled 3.4 mm / 2.5 mm from photos + standard M3 clearance; the official line drawing only gives centres.
- Inner-hole positions (X5–X8) — photo estimated, not on the official drawing.
- J6 body overhang/height and pin-1 side — schematic pin map is verified, physical orientation should be buzzed out.
- Antenna connector style & heights (official MMCX; HZWL clones use U.FL).
- Tallest bottom-side parts (BT1 coin cell, MMCX bodies, J6 body) to set standoff height and keepouts.

See `../images/carrier_reference.png` for the annotated drawing.
