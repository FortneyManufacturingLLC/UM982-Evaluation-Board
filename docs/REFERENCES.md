# References

## Official Unicore documents (not mirrored here)

- **UM982eb User Manual R1.2** (primary source: Appendix schematics p23–24, assembly drawings p25–26)  
  https://en.unicore.com/uploads/file/UM982eb_User%20Manual_EN_R1.2.pdf
- UM982eb User Manual R1.1 (mirror / older revision)  
  https://en.unicore.com/uploads/file/um982eb-user-manual-en-r1.1.pdf
- UM982eb User Manual P1.0.3 (older `UM982-EB` title)  
  https://en.unicore.com/uploads/file/um982-eb-user-manual-en-p1-0-3.pdf
- UM982 product page  
  https://en.unicore.com/products/um982/
- UM982 User Manual R1.1 (module hardware, mechanical drawing, pin table, RF reference circuits)  
  https://en.unicore.com/uploads/file/um982-user-manual-en-r1-1.pdf
- UM982eb product page  
  https://en.unicore.com/products/um982eb/
- Unicore Reference Commands Manual for N4 High Precision Products V2 EN R1.4  
  https://en.unicore.com/uploads/file/Unicore%20Reference%20Commands%20Manual%20For%20N4%20High%20Precision%20Products_V2_EN_R1.4.pdf
- Unicore Download Center  
  https://en.unicore.com/download-center/
- Unicore high-precision evaluation kits  
  https://en.unicore.com/products/high-precision-products-kits/

## Third-party documentation & tools

- Holybro H-RTK Unicore UM982 docs (pinout, dimensions, CAD download, UPrecise)  
  https://docs.holybro.com/gps-and-rtk-system/h-rtk-unicore-um982
- ArduSimple: How to configure Unicore UM980/UM981/UM982  
  https://www.ardusimple.com/how-to-configure-unicore-um980-um981-um982/
- ArduSimple documentation index (simpleRTK3B Compass datasheets, footprint, 3D STEP)  
  https://www.ardusimple.com/documentation/
- JLCPCB PCB assembly pricing / fee structure  
  https://jlcpcb.com/help/article/pcb-assembly-price
- JLCPCB assembly FAQ  
  https://jlcpcb.com/help/article/pcb-assembly-faqs

## Related variants

- The HZWL “UM982cb V1.0” board from AliExpress is a near 1:1 copy of the official UM982eb V1.0 design, with U.FL antenna jacks instead of vertical MMCX.

## Cost notes (estimates, not quotes)

Live JLCPCB quote for **200 bare boards**, 4-layer, 71.08 × 45.47 mm, 1.6 mm, 1 oz, green, HASL(lead), flying probe (Dec 2026):

- HASL (lead): **$155.60** ($0.78/board)
- LeadFree HASL: **$163.80**
- ENIG: **$187.20**
- Shipping estimate shown: $38.40 UPS Express Saver DDP (2.37 kg)

For 10–200 boards, JLCPCB assembly setup for **Economic PCBA** is ~$8.18 + $1.53 stencil + $3.07/unique Extended part + ~$0.0017/joint. **Standard PCBA** (needed for double-sided SMT) is ~$51 setup + $16.42 stencil + $1.53/unique part + joint fee. Omitting the top-side LEDs makes the board eligible for single-sided Economic assembly.
