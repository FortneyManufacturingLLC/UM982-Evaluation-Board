# Third-Party Notices and Licensing Audit

## Unicore documentation and reference design

- **UM982eb User Manual R1.2** (and earlier revisions), **UM982 User Manual**, and related Unicore documentation are © Unicore Communications, Inc.
- The KiCad schematic, footprint placement and silkscreen in this repository were recreated from the schematics, assembly drawings and photos published in the UM982eb User Manual R1.2. The underlying circuit design originates from Unicore's reference design.
- The official PDF manuals are **not** included in this repository; `docs/REFERENCES.md` links to them.
- No license from Unicore has been obtained for redistribution or commercial use of Unicore's design or documentation. The repository license covers only Fortney Manufacturing LLC's original reconstruction work and does not grant rights to Unicore intellectual property.

## KiCad libraries

- Standard-package footprints in `kicad/um982eb.pretty/` (`R_0402`, `R_0603`, `R_0805`, `C_0603`, `C_0805`, `L_0603`, `L_1206`, `LED_0603`, `D_SOD123FL`, `D_SOD323`, `D_SOD523`, `D_ESD`, `SON8_3x3`, `DFN8_3x2`, `SOT23_5`, `MMCX`, `BT_MS621T`, `HDR_2x14_P2.0`) are copies or modified copies of footprints from the official KiCad footprint libraries (KiCad 9), with their names changed to project-local names.
- KiCad libraries are distributed under the Creative Commons Attribution-ShareAlike 4.0 International License, with the KiCad library exception for use in designs. See https://gitlab.com/kicad/libraries/kicad-footprints for the upstream license and attribution.
- The 3D bodies in `reports/um982eb_3d.step` include models referenced by those library footprints from the KiCad 3D model library, under the same upstream terms.
- Original KiCad symbols in `kicad/um982eb.kicad_sym` and custom footprints (`UM982_LGA48`, `UM982EB_BoardFeatures`, `FC_NFM21P`, `TP_1P7`, `MH_PLATED_3.4`, `MH_INNER_2.5`, `HDR_1x02_P2.54`) were created for this project.

## Custom 3D models

- `kicad/3d/UM982.step` and `kicad/3d/NFM21P.step` are simplified geometric stand-ins generated for this project (CadQuery), licensed CERN-OHL-S-2.0.

## Tools used (not redistributed)

- KiCad 9 (GPL-3.0-or-later) for project files, DRC/ERC, renders and exports.
- Python, CadQuery, PyMuPDF, Pillow, OpenCV and RapidOCR were used to extract and generate data during reconstruction; no code from these tools is bundled.
- Unicore UM982 is a third-party component; its datasheet and firmware are subject to Unicore's terms.

## Ownership and approvals

- Company-owned work is attributed to Fortney Manufacturing LLC.
- This project is a reconstruction of a third-party (Unicore) reference design, not a first-party Fortney Manufacturing hardware platform. Fortney Manufacturing holds rights only in its original reconstruction work.
- No alternative commercial license is offered for this repository; see `COMMERCIAL_LICENSING.md`. Any commercial licensing would require permission from the relevant rights holders where applicable and owner approval.
- Commercial users should independently confirm whether permission from Unicore is required for their intended use.
