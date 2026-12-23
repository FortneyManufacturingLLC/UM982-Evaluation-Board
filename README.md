<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# UM982 Evaluation Board

Unofficial KiCad reconstruction of the Unicore UM982eb evaluation board â€” the carrier board for the Unicore UM982 dual-antenna RTK GNSS module.

Rebuilt from the vector schematics, assembly drawings and board photos in the UM982eb User Manual R1.2. There are no public official CAD files for this board.

[Open the live interactive 3D viewer &rarr;](https://fortneymanufacturingllc.github.io/UM982-Evaluation-Board/)

![UM982eb top](images/3d_top.png)
![UM982eb bottom](images/3d_bottom.png)

### Interactive 3D viewer &amp; carrier configurator

[Open the live carrier configurator &rarr;](https://fortneymanufacturingllc.github.io/UM982-Evaluation-Board/)

![UM982EB interactive carrier configurator](images/interactive-viewer.png)

`docs/index.html` is a self-contained WebGL configurator built by the shared
[`FortneyManufacturingLLC/hardware-viewer`](https://github.com/FortneyManufacturingLLC/hardware-viewer)
engine from `viewer.json`. It shows the 96 &times; 66 mm demo carrier PCB with detailed copper
and silkscreen, LCSC SMT standoffs and cheap LCSC headers, and the UM982eb evaluation board seated on top.
The evaluation board itself is a reference reconstruction; its component notes are in
`manufacturing/LCSC_SOURCING.md` and its BOM is not cost-reduced.
The evaluation board's actual KiCad copper, solder-mask openings and silkscreen layers are
rendered onto `models/um982eb_surface.glb` with alpha-tested real drill cutouts (no painted
black spots). The **3/4 Top** and **3/4 Bottom** views are the standard camera angles used for
the README snapshots; dragging orbits smoothly under the board. Both presets were nudged
toward a slightly more top-down/up angle (`phi=0.68` rad).

Options in the sidebar:

- **Show UM982eb evaluation board** checkbox hides/shows the evaluation board itself.
- **Show carrier board** checkbox hides/shows the carrier, so the evaluation board can be
  inspected by itself from either **3/4 Top** or **3/4 Bottom**.
- **J6 male pins** dropdown: full **2&times;14** male pins (cheap LCSC `C56596886` YXY-PZ2.0-2X14PIN-DIP,
  $0.098 @5, stock 465), reduced **2&times;10** centre pins (`C56596882` YXY-PZ2.0-2X10PIN-DIP, $0.070 @10),
  or no male pins. The 2&times;10 variant omits the four end pins and uses a matching 2&times;10
  header model (`models/um982_header_variants.glb`).
- **PPS2 coaxial (J1)** and **PPS1 coaxial (J2)** checkboxes optionally populate the two
  top-side MMCX PPS/coaxial footprints (unpopulated on the reference board). The bottom-side
  antenna connectors J5/J7 stay populated.
- **Debug headers (J3/J4/J8/J9)** optionally populates the four bottom-side 1&times;2 debug headers.
- **Carrier mounting holes** dropdowns for outer X1&ndash;X4 (3.4 mm), inner X5&ndash;X8 (2.5 mm) and
  medium X9&ndash;X12 (2.0 mm): **No hole**, **Hole (NPTH)** or **Standoff**. Standoffs use cheap
  LCSC YIYUAN SMT parts: `C5301796` SMTSOM365BTR (6.5 mm above board) for female-header builds
  and `C49236535` SMTSOM325BTR (2.5 mm above board) for direct-solder builds, on 6.4 mm SMD pads
  with 4.22 mm NPTH locating holes for their 1.53 mm underside pegs. Hole
  positions are real cutouts in the carrier mesh; no-hole and standoff modes plug them flush.
- **J6 carrier interface** dropdown: **2&times;14 female** (`C22436146` HC-PM200-4.3H-2x14PZ),
  **2&times;10 female** (`C22373861` HC-PM200-4.3H-2x10PZ), **2&times;14 direct-solder holes** or
  **2&times;10 direct-solder holes**. Female interfaces use the nominal 6.5 mm lift with the
  4.3 mm-high LCSC sockets (verify engagement); direct-solder interfaces use the 2.5 mm lift.
  The 3D views use the KiCad `PinSocket_2x14/2x10_P2.00mm_Vertical.step` geometry as a visual
  stand-in for the LCSC sockets.
- **Debug port carrier option**: **No holes**, **Pass-through holes** (8 plated holes on the
  J3/J4/J8/J9 pin grid for populated debug headers) or **Female standoffs** (four 1&times;2 sockets
  on the carrier under the debug headers).
- **Antenna clearance is automatic**: direct-solder (2.5 mm) interfaces show two real 3.8 mm
  NPTH pass-through cutouts at the J5/J7 antenna-connector positions, so the connectors clear
  the carrier and can be accessed from the underside; female-header (6.5 mm) interfaces already
  have vertical clearance and plug those cutouts.

### Configuration identifiers

Two read-only identifiers are shown above the download buttons, each with a **Copy** button,
and update live with the controls. They are also embedded in download filenames and the ZIP
README.

- **PCB configuration** &mdash; `UM982EB-{j6_pins}-PPS{pps_j2}{pps_j1}-DBG{dbg_ports}`
  - `j6_pins`: `2x14`, `2x10CP` (2&times;10 centre pins) or `0PINS`
  - `PPS`: first digit is PPS1 (J2), second is PPS2 (J1), e.g. `PPS00`, `PPS10`, `PPS01`, `PPS11`
  - `dbg_ports`: `DBG0` or `DBG4` (all four debug headers)
  - example: `UM982EB-2x10CP-PPS11-DBG4`
- **Carrier footprint** &mdash; `UM982EB-CAR-{interface}-{outer}-{inner}-{medium}-DBG{debug_iface}`
  - `interface`: `F2x14`, `F2x10` (LCSC female socket + 6.5 mm SMT standoffs) or `H2x14`, `H2x10` (direct-solder holes + 2.5 mm SMT standoffs)
  - hole codes for outer/inner/medium: `S` standoff, `H` hole (NPTH), `N` no hole
  - `debug_iface`: `DBGN` no holes, `DBGH` pass-through holes, `DBGF` female standoffs
  - example: `UM982EB-CAR-F2x14-S-H-H-DBGN`

Downloads use the current selection:

- **Carrier footprint (.kicad_mod)** &mdash; `<carrier_config>.kicad_mod`, configured with the
  selected hole treatment, interface pads/header, debug-port option and automatic J5/J7
  clearance holes on direct-solder interfaces.
- **Carrier footprint + 3D models (.zip)** &mdash; `<carrier_config>.zip` containing the configured
  footprint, `3d/` LCSC SMT standoff STEP model(s) and a README with both configuration IDs and
  the LCSC carrier-hardware part numbers. Female-header/debug-socket footprints reference standard KiCad
  `PinSocket_*.step` models through `KICAD9_3DMODEL_DIR` as geometry stand-ins for the LCSC sockets.
- **Current view 3D model (.glb)** &mdash; `<pcb_config>_<carrier_config>.glb`, a merged GLB of
  everything currently visible (including the detailed carrier copper/silkscreen and the STEP
  connector/standoff geometry). Export is a dynamically baked GLB; a full configured assembly
  STEP is not generated by the browser. The repository also carries the full evaluation-board
  STEP export in `reports/um982eb_3d.step`.

The UM982eb evaluation board's actual layer artwork is shown by `models/um982eb_surface.glb`
(supporting textured glTF overlays in the shared viewer): `tools/export_um982eb_surfaces.py`
plots the KiCad `F.Mask`/`B.Mask` exposed-copper openings, `F.SilkS`/`B.SilkS` silkscreen and
drill files from `kicad/um982eb.kicad_pcb`, composites 3072 &times; 1965 top/bottom RGBA
textures (green mask, ENIG gold, white silk) and writes aligned top/bottom overlay meshes
(top at y = 1.6 mm). Drill holes are alpha-tested out of the overlay so the real substrate
cutouts show through, and a third mesh adds inward-facing plated copper barrels inside the 74
PTH component/mounting holes (visible from above and in exported GLBs). The view exports
these textures and barrels in the visible-scene GLB too. It needs `kicad-cli` 9 (native
plotting; KiCad 8 fallback still works), PyMuPDF, Pillow and NumPy. KiCad 9.0.9 is installed
per-user at `%LOCALAPPDATA%\Programs\KiCad\9.0` on this workstation. `tools/style_um982eb_glb.py`
post-processes the KiCad-exported evaluation-board GLB to give components proper PBR colours
(black ICs/headers, tan MLCCs, dark resistors/inductors, white LEDs, gold coax/test parts,
silver module shield) and a solder-mask green substrate matching the overlay.

The detailed carrier PCB in `models/um982_carrier_board.glb` includes rounded 1.6 mm substrate
with real cut-out holes and side walls, front/back ground pours, perimeter guard tracks,
internal buses, vias, exposed test pads, fiducials and two-sided KiCad stroke-font silkscreen.
Real STEP-derived connector/hardware models live in `models/um982_carrier_hw.glb` (LCSC SMT
standoffs and 2&times;14/2&times;10 J6 sockets), `models/um982eb_extras.glb` (J1/J2 MMCX and
J3/J4/J8/J9 debug headers) and `models/um982_header_variants.glb` (2&times;10 J6 header).
`tools/generate_um982_viewer_assets.py` (needs Shapely for the cut-out triangulation) builds
the board/detail GLBs, all 324 configured footprints and `viewer.json`.

README product renders in `images/` (`3d_top.png`, `3d_bottom.png`, `carrier_*_3d.png`) use
KiCad 9's raytracer at the viewer's **3/4 Top** and **3/4 Bottom** camera angles
(`--rotate -51,0,-24` top and `51,0,156` bottom, approximately `theta=0.42, phi=+/-0.68`),
so they show real component colours, shadows, exposed copper and plated barrels. Only
`interactive-viewer.png` is a browser screenshot, captured at the same **3/4 Top** angle by
`tools/capture_viewer_snapshots.py` (Playwright/Chromium, defaulting to that single image).
Rebuild locally after updating CAD, labels or options:

```powershell
$k9 = "$env:LOCALAPPDATA\Programs\KiCad\9.0\bin"
# re-export the eval-board GLB from KiCad 9 after board changes
& "$k9\kicad-cli.exe" pcb export glb --subst-models --force --no-dnp -o models/um982eb.glb kicad/um982eb.kicad_pcb
# apply component/substrate PBR colours to the exported GLB
python tools/style_um982eb_glb.py
# regenerate the real evaluation-board copper/silkscreen alpha texture overlay + barrels
python tools/export_um982eb_surfaces.py
# regenerate STEP-backed standoff/header overlays (needs kicad-cli + standard KiCad 3D libraries)
python tools/export_kicad_step_glbs.py
# regenerate carrier silk strokes after editing labels (KiCad 9 Python, needs pcbnew)
& "$k9\python.exe" tools/export_carrier_silk_strokes.py
python tools/generate_um982_viewer_assets.py
python ../hardware-viewer/tools/build_viewer.py viewer.json
# README product renders from the KiCad 9 raytracer at 3/4 Top / 3/4 Bottom
& "$k9\kicad-cli.exe" pcb render --width 2200 --height 1400 --side top --quality high --background opaque --floor --perspective --rotate "-51,0,-24" --zoom 0.86 -o images/3d_top.png kicad/um982eb.kicad_pcb
& "$k9\kicad-cli.exe" pcb render --width 2200 --height 1400 --side bottom --quality high --background opaque --floor --perspective --rotate "51,0,156" --zoom 0.86 -o images/3d_bottom.png kicad/um982eb.kicad_pcb
$env:KICAD_CLI = "$k9\kicad-cli.exe"; & "$k9\python.exe" .github/scripts/render_um982_images.py
# interactive configurator screenshot (uses the viewer 3/4 Top preset)
python tools/capture_viewer_snapshots.py --html docs/index.html --images-dir images
```

### Automated cloud rebuilds

`.github/workflows/render-images.yml` runs in GitHub Actions on every published release,
manual workflow dispatch, and pushes touching CAD/tooling. It installs KiCad 9 and Python
dependencies, re-exports and styles the evaluation-board GLB, rebuilds the real copper/
silkscreen textures + copper barrels, carrier hardware GLBs, all 324 footprints, `viewer.json`,
the self-contained viewer HTML, KiCad 9 raytraced README renders at the 3/4 Top / 3/4 Bottom
angles, and the interactive-viewer screenshot, then commits the updated generated artifacts
and dispatches the Pages deployment. No local PC is needed for release updates.

All 324 generated footprint configurations were loaded with KiCad `pcbnew.FootprintLoad`.
Verify hole positions, mating heights, debug/antenna clearances and footprints against physical
parts before fabrication. The committed `models/um982eb.glb` is exported from the KiCad 9 board
with the standard KiCad 3D models and the first-party `kicad/3d/UM982.step` module body.
GitHub Pages uses the reusable workflow in `.github/workflows/pages.yml`; viewer changes come
from the central repository.

## Board

- 71.08 Ã— 45.47 mm, 2.54 mm corner radius, 1.6 mm, 4-layer
- 223 components, 126 nets
- UM982 module, 3.3 V LDO, 5 V boost for antenna bias, dual antenna bias/feed with FPF2004 short protection, MS621T backup cell, 2Ã—14 2 mm host header, 14 indicator LEDs, test points and debug headers
- Placement, outline, silkscreen graphics and net assignments are done; copper routing is not. Treat this as a mechanical/assembly and schematic reference, not a fab-ready routed board.

Other views are in `images/`: 2D top/bottom renders, schematic preview, the carrier reference drawing and carrier board examples. `reports/schematic.pdf`, `reports/um982eb.net` and `reports/um982eb_3d.step` are also included.

## Repository layout

```
kicad/                         KiCad 9 project (open kicad/um982eb.kicad_pro)
  um982eb.kicad_pro/.kicad_sch/.kicad_pcb/.kicad_sym
  um982eb.pretty/              footprints
  3d/                          STEP bodies for U1 (UM982) and FC1
models/um982eb.glb             evaluation-board GLB used by the interactive viewer
models/um982eb_surface.glb     actual KiCad copper/mask/silkscreen/drill textures (top+bottom)
models/um982_carrier_board.glb detailed 96x66 carrier PCB copper/via/fiducial/silkscreen GLB
models/um982_carrier.glb       configurable hole/pad/debug-socket overlay GLB
models/um982_carrier_hw.glb    LCSC SMT standoffs + 2x14/2x10 J6 female sockets
models/um982eb_extras.glb      optional J1/J2 MMCX PPS jacks + J3/J4/J8/J9 debug headers
models/um982_header_variants.glb  2x10 J6 male-header overlay
models/carrier_silk_strokes.json  KiCad stroke-font silk segments for carrier_board.glb
models/carrier_outputs.json    prebuilt 324 configured carrier footprints (no UUID bloat)
viewer.json                    configurator manifest for the shared FortneyMFG hardware-viewer
docs/index.html                self-contained built viewer/configurator
.github/workflows/pages.yml    reusable Pages build/deploy caller
.github/workflows/render-images.yml  cloud rebuild of viewer/assets/footprints/snapshots on release
tools/style_um982eb_glb.py             proper component/substrate PBR colours for the eval-board GLB
tools/capture_viewer_snapshots.py      Playwright interactive-viewer.png (3/4 Top; optional viewer fallbacks)
carrier-footprints/            carrier footprints, LCSC SMT standoff STEP models and README
tools/generate_um982_viewer_assets.py  board GLB, footprints and viewer manifest generator
tools/export_um982eb_surfaces.py       actual eval-board F/B mask/silk/drill -> textured overlay GLB
tools/export_carrier_silk_strokes.py   KiCad Python helper for carrier vector silkscreen
tools/export_kicad_step_glbs.py        kicad-cli helper for STEP-backed connector GLBs
manufacturing/                 BOM, placement, pin/net map, J6 pinout, LCSC sourcing
images/                        renders and reference drawing
reports/                       schematic PDF, netlist export, STEP export
docs/REFERENCES.md             source documents and links
```

## Carrier footprints

`carrier-footprints/UM982EB_Carrier.pretty/` contains footprints for mounting the eval board on a carrier. Origin is the centre of the eval board.

| Footprint | Mounting |
|---|---|
| `UM982EB_Carrier_FemaleHeader` | **Default.** LCSC C5301796 SMTSOM365BTR SMT standoffs (6.5 mm above board + 1.53 mm peg) on 6.4 mm SMD pads + LCSC C22436146 4.3H 2x14 female socket for J6 |
| `UM982EB_Carrier_DirectSolder` | LCSC C49236535 SMTSOM325BTR SMT standoffs (2.5 mm above board + 1.53 mm peg) + 28 plated through-holes for direct-soldering the J6 pins |
| `UM982EB_Carrier_StandIn` | All 12 holes + outline/markers, no hardware (use your own standoffs) |
| `UM982EB_Holes_Outer4` / `Inner4` / `Medium4` | Hole groups only (NPTH Ã˜3.4 / Ã˜2.5 / Ã˜2.0 mm) |
| `UM982EB_Holes_All8` / `All12` | Combined hole sets |

Coordinates, stack-height assumptions and model notes are in `carrier-footprints/README.md`; `images/carrier_reference.png` shows the hole layout. Outer hole centres and the board outline come from the official vector drawing. Inner and medium hole sizes/positions are photo-measured â€” check them against the physical board before cutting a carrier. The eval board also has three small bare-copper fiducial dots at the corners; they are in the KiCad board as bare pads, not carrier holes.

### Carrier board example

Carrier footprints placed on a simple 96 Ã— 66 mm demo carrier:

![Carrier footprint with female header and standoffs](images/carrier_footprint_3d.png)
![Eval board mounted on carrier](images/carrier_mounted_3d.png)
![Direct-solder carrier footprint](images/carrier_direct_solder_3d.png)

Images are regenerated by `.github/workflows/render-images.yml` in GitHub Actions using KiCad 9's raytracer and the viewer's 3/4 Top / 3/4 Bottom camera angles (release, workflow_dispatch, and CAD/tooling pushes).

## KiCad notes

- Open with KiCad 9 (`kicad/um982eb.kicad_pro`). The schematic is a clean redraw using global labels; the exported netlist matches the design data.
- Standard package footprints come from the KiCad library. The UM982 footprint (`UM982_LGA48`) is reconstructed from the module datasheet: 48 perimeter pads at 1.27 mm pitch plus 35 thermal pads. Check it against Unicore's recommended land pattern before fabricating.
- Bottom-side placement was extracted from the manual's bottom assembly drawing; most parts are within a few tenths of a millimetre, some ICs/test points closer to Â±1 mm.
- The bottom exposed-copper pad, via grid, three fiducials, bare-copper pads and medium holes are in `UM982EB_BoardFeatures`.
- Known DRC notes: no shorts or clearance errors; remaining courtyard overlaps are from tight official spacing, and unrouted nets show as unconnected. Silkscreen labels and bottom-side passive value codes are matched to the official photos.
- R45 and the other `NC`/DNP parts are deliberately unpopulated per the schematic; their footprints/pads are on the board.
- The evaluation board is a reference reconstruction of the real UM982eb; its BOM/footprints are not modified for cost. LCSC component notes and carrier-hardware sourcing are in `manufacturing/LCSC_SOURCING.md` and `manufacturing/lcsc_bom.csv`.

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

This is an unofficial reconstruction based on Unicore's published reference design. The licenses above cover Fortney Manufacturing LLC's original reconstruction work only; they do not grant rights to Unicore's design, documentation or trademarks. No alternative commercial license is currently offered â€” see `COMMERCIAL_LICENSING.md`. See the company policy at https://github.com/FortneyManufacturingLLC/governance#readme.

These licensing choices are guided by Fortney Manufacturing LLC's [Open Source, Community Stewardship & Intellectual Property Policy](https://github.com/FortneyManufacturingLLC/governance#readme), which explains how we choose licenses, handle contributions and steward community projects.

This repository is not affiliated with or endorsed by Unicore Communications. Unicore, UM982 and UM982eb are trademarks of Unicore Communications, Inc. Official Unicore manuals are not redistributed here.

