<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->
# LCSC sourcing and cost-down notes

Snapshot: 2026-12-23. LCSC prices, stock and minimum order quantities change daily; verify before ordering. Part-level suggestions are in [`lcsc_bom.csv`](lcsc_bom.csv).

> **Evaluation board is reference-only.** The UM982eb KiCad board/BOM is a reconstruction of the real Unicore UM982eb; its components and footprints are **not** being changed for cost. The tables above/below are sourcing notes only. The carrier hardware below is the exception: carrier footprints/configurator use the cheap LCSC headers and SMT standoffs.

## Coverage

- BOM rows: 223 total, 183 populated, 40 DNP.
- Of the 183 populated rows, 14 are bare-board features (4 mounting holes X1–X4, 10 test points TP1–TP10), leaving **169 purchased placements**.
- LCSC has in-stock listings for **167 of 169 placements (98.8%)**, covering **27 BOM groups**.
- **153 placements** are available at **≤ $0.05/unit** at the first price break.
- Not listed on LCSC: **U1 UM982** (Unicore module) and **BT1 MS621T-FL11E** (Seiko rechargeable coin cell). Those two need another distributor, or a redesign.

## Estimated LCSC cost

Using the cheapest reasonable in-stock listing for each BOM group, excluding U1, BT1, bare PCB and shipping:

| | Cost |
|---|---:|
| Board-relevant subtotal (`unit price × qty`, first break) | **~$11.75** |
| First LCSC cart including MOQs (100 pc passives, 50 pc LEDs/ESD, etc.) | **~$19.23** |

Most of the LCSC subtotal is only a handful of parts:

| Group | Qty | Suggested LCSC part | Unit (first break) | Board cost |
|---|---:|---|---:|---:|
| U4 LT3467AIDDB boost converter | 1 | C670593 `LT3467AIDDB#TRPBF` (stock 22) | $5.8634 | $5.86 |
| U2, U5 FPF2004 load switches | 2 | C463263 `FPF2004` | $0.9331 | $1.87 |
| J5, J7 MMCX jacks | 2 | C49118403 `MMCX-KE` | $0.5274 | $1.05 |
| U3 TPS7A8101 LDO | 1 | C465730 `TPS7A8101DRBR` | $0.9563 | $0.96 |
| D16, D61, D62 MBR120LSFT1G | 3 | C891416 `MBR120LSFT1G` | $0.1612 | $0.48 |
| L1, L3, L5 inductors | 3 | see table below (1210 change needed) | — | $0.38 |
| Everything else (passives, LEDs, ESD, small diodes, headers, FC1, 68 nH) | 153 | — | mostly $0.001–$0.10 | ~$1.15 |

In other words: **~$10.2 of the ~$11.75 LCSC subtotal is just U4, U2/U5, U3, the two MMCX jacks and the three MBR120 diodes.** The 153 cheap commodity placements cost almost nothing; the cost-down opportunity is in those five groups.

## Component suggestions from same-footprint / simple substitutions

| BOM group | Qty | Suggested LCSC part | Price | Notes |
|---|---:|---|---:|---|
| 100nF 0603 | 11 | C14663 `CC0603KRX7R9BB104` YAGEO 50V X7R | $0.0045 @100 | Same 0603 footprint |
| 10uF 0603 | 13 | C19702 `CL10A106KP8NNNC` Samsung 10V X5R | $0.0126 @20 | C1691 6.3V is $0.0089 if 6.3V is acceptable |
| 100pF 0603 | 6 | C14665 `CC0603JRNPO9BN101` YAGEO 50V C0G | $0.0032 @100 | Same 0603 footprint |
| 0402 resistors | 60 | UNI-ROYAL `0402WGF…TCE` series | $0.0008–$0.0034 @100 | 1k C11702, 5.1k C25905, 33R C25105, 16k C25759, 100R C25076, 0R C17168 |
| 0R 0603 / 0805 | 2 / 2 | C21189 / C17477 | $0.0020 / $0.0026 @100 | Same footprints |
| Red 0603 LED | 4 | C2286 `KT-0603R` KENTO | $0.0077 @100 | Original Everlight C72045 is out of stock; verify polarity/mark |
| Yellow-green 0603 LED | 10 | C2289 `KT-0603YG` KENTO | $0.0108 @50 | Closest color to original 19-21SYGC |
| Generic ESD diode | 36 | C5261080 `ESD5451N` HXY | $0.0072 @50 | DFN1006-2L; verify land pattern/voltage/capacitance against `D_ESD` (SOD-882) |
| RF ESD PESD5V0F1BL | 2 | C3001950 `PESD5V0F1BL` UMW | $0.0262 @20 | Safer drop-in if generic ESD is not verified |
| SMF5.0A TVS | 4 | C2857263 `SMF5.0A` JSMSEMI | $0.0186 @50 | SOD-123FL; C193402 MDD is $0.0283 @20 |
| D64 charging diode | 1 | C55191590 `BAT54H` YFW SOD-323 | $0.0108 @50 | Schottky candidate; verify forward-drop/charge behavior |
| J6 2x14 2 mm male header (reference board note) | 1 | C56596886 `YXY-PZ2.0-2X14PIN-DIP` | $0.0982 @5 | Same 2.0 mm 2x14 THT footprint; stock 465 is plenty for prototyping; verify pin length/mating height. Carrier uses this cheap header (2x14). |
| 68nH 0603 inductor | 2 | C98082 `LQW18AN68NJ00D` | $0.0465 @10 | Same 0603 |
| 22uH / 2.2uH inductors | 2 / 1 | C98013 `LQH32CN220K23L` / C92980 `CBC3225T2R2MR` | $0.1371 / $0.1062 @5 | Both are 1210 size, not the current L_1206 footprint; 2.2uH has only 5 in stock — find an alternate |

## What to modify to get meaningfully cheaper

1. **Replace U4 LT3467AIDDB#TRPBF ($5.86, stock 22).** This is half of the LCSC board cost and is almost out of stock. A cheaper 5 V boost converter (e.g. TPS61040/AP3012-class or similar, chosen for the actual antenna-bias current/noise requirement) would need a new footprint and small layout change, but could save **~$5/board**. This is by far the highest-impact change.
2. **Replace U2/U5 FPF2004 ($1.87 for two).** Use a cheaper current-limited load switch or discrete P-MOSFET/load-switch arrangement. Requires footprint/pinout review against `SOT23_5` and the short-circuit protection requirement; potential **~$1–1.5/board**.
3. **Replace the two MMCX jacks with U.FL/IPEX or a cheaper MMCX source ($1.05).** U.FL/IPEX connectors are typically much cheaper but change cabling/mechanics; a cheaper MMCX listing would be a drop-in. Potential **~$0.6–0.9/board**.
4. **Replace U3 TPS7A8101DRBR ($0.96).** A cheaper low-noise 3.3 V LDO could save **~$0.5–0.7**, but GNSS supply noise/PSRR matters, and the VSON-8 footprint would change.
5. **Replace MBR120LSFT1G ×3 ($0.48).** A generic 20 V 1 A SOD-123/SOD-123FL Schottky (for example Shikues MBR120LSF C130880 is $0.0448 @10 in SOD-123) can save **~$0.3–0.4/board**; verify package/pad fit and thermal/Vf.
6. **Switch L1/L3/L5 to a 1210 footprint** if using the LCSC 1210 parts above; also solves availability better than the original unspecified 1206 inductor. Verify saturation current/ESR and find a cheaper 2.2 µH part with stock >5.

## Carrier hardware (standoffs and headers) — implemented

The carrier footprints/configurator now use these cheap LCSC parts:

| Item | LCSC part | Price (qty break) | Notes |
|---|---|---:|---|
| J6 2x14 male header | C56596886 `YXY-PZ2.0-2X14PIN-DIP` | $0.0982 @5 | Stock 465; plenty for prototyping |
| J6 2x10 male header | C56596882 `YXY-PZ2.0-2X10PIN-DIP` | $0.0701 @10 | Stock 4980 |
| 2x14 female socket, 4.3 mm high | C22436146 `HC-PM200-4.3H-2x14PZ` | $0.2925 @7 | Stock 1862; 4.3 mm insulation height; stack with 2.0 mm male header insulation = 6.3 mm |
| 2x10 female socket, 4.3 mm high | C22373861 `HC-PM200-4.3H-2x10PZ` | $0.2082 @29 | Stock 4002; 4.3 mm insulation height; stack with 2.0 mm male header insulation = 6.3 mm |
| SMT standoff, female-header option | C5301796 `SMTSOM365BTR` | $0.1259 @5 | YIYUAN M3x5.56xL6.5+1.53 mm: **6.5 mm above board**, 1.53 mm locating peg goes into a 4.22 mm carrier hole; 6.4 mm SMD pad |
| SMT standoff, direct-solder option | C5301786 `SMTSOM340BTR` | $0.0775 @5 | YIYUAN M3x5.56xL4+1.53 mm: **4.0 mm above board** (clears the 2.79 mm BT1 battery holder), 1.53 mm locating peg into 4.22 mm carrier hole; 6.4 mm SMD pad |
| Optional hex M3 male-female standoff | C551319 `M3X5+4` | $0.0373 @10 | Cheap, but needs screws/nuts and a different carrier land |

Four SMT standoffs cost **~$0.25–0.50 per carrier** (`C5301796` female-header option or `C5301786` direct-solder option). They are YIYUAN `SMTSOM` clones of PEM SMTSO SMT threaded standoffs: 5.56 mm body diameter, **L = height above board**, and **+1.53 mm = locating peg on the underside that goes into the carrier board** (4.22 mm hole, 6.4 mm solder pad). Female socket stack: 4.3 mm socket + 2.0 mm male header insulation = 6.3 mm, so the 6.5 mm `SMTSOM365BTR` is the right height (~0.2 mm clearance). Direct-solder uses `SMTSOM340BTR` at 4.0 mm above board; the old 2.5 mm part does not clear the 2.79 mm BT1 battery holder on the bottom of the UM982eb.

The carrier footprints now use **6.4 mm SMD pads** (F.Cu/F.Mask/F.Paste) plus **4.22 mm NPTH locating holes** for standoffs instead of plated Ø3.4 mm through-holes, and the 3D models are `carrier-footprints/3d/smt_standoff_smtsom365btr.step` and `smt_standoff_smtsom340btr.step`. The earlier custom solder-in standoff models were removed. Direct-solder footprints (static `UM982EB-CAR-H2x14-S-H-H-DBGN` and configurator `H2x14`/`H2x10` options) also include two 6.5 mm NPTH pass-through holes for the underside J5/J7 MMCX antenna connectors and mating plugs.

## Source gaps / warnings

- **UM982** and **MS621T-FL11E** are not listed on LCSC in this check. The UM982 module dominates total board cost; LCSC sourcing cannot reduce that. Keep it with a Unicore distributor and confirm whether a cheaper carrier/module variant (e.g. UM980/UM981) meets the use case.
- MS621T is a rechargeable 3 V lithium cell; a generic CR1220 holder might be cheaper but would need charging-circuit changes and is not a drop-in.
- Generic substitutes with changed land patterns or electrical roles (ESD5451N vs PESD5V0F1BL, BAT54H as charging diode, 1210 inductors, U4/U2/U3 replacements) need verification before fabrication; these are notes only and were not applied to the reference evaluation board. The LCSC 4.3H carrier sockets differ in body height from the KiCad standard `PinSocket` 3D model; the 6.5 mm lift keeps the 2.0 mm male header insulation above the 4.3 mm socket (6.3 mm stack); verify physical fit before ordering.
- JLC/LCSC assembly pricing may differ from raw LCSC catalog prices and MOQs; this table is for relative cost-down planning.
