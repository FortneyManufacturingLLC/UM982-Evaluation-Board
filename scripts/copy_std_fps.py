import os, re, shutil
SRC = r'C:\Users\killo\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints'
DST = r'C:\dev\um982eb-kicad\um982eb.pretty'
mapping = {
 'R_0402': 'Resistor_SMD.pretty/R_0402_1005Metric',
 'R_0603': 'Resistor_SMD.pretty/R_0603_1608Metric',
 'R_0805': 'Resistor_SMD.pretty/R_0805_2012Metric',
 'C_0603': 'Capacitor_SMD.pretty/C_0603_1608Metric',
 'C_0805': 'Capacitor_SMD.pretty/C_0805_2012Metric',
 'L_0603': 'Inductor_SMD.pretty/L_0603_1608Metric',
 'L_1206': 'Inductor_SMD.pretty/L_1206_3216Metric',
 'LED_0603': 'LED_SMD.pretty/LED_0603_1608Metric',
 'D_SOD123FL': 'Diode_SMD.pretty/D_SOD-123F',
 'D_SOD323': 'Diode_SMD.pretty/D_SOD-323',
 'D_ESD': 'Diode_SMD.pretty/D_SOD-882',
 'SOT23_5': 'Package_TO_SOT_SMD.pretty/SOT-23-5',
 'SON8_3x3': 'Package_SON.pretty/Texas_S-PVSON-N8',
 'DFN8_3x2': 'Package_DFN_QFN.pretty/DFN-8-1EP_3x2mm_P0.5mm_EP1.3x1.5mm',
 'MMCX': 'Connector_Coaxial.pretty/MMCX_Molex_73415-0961_Horizontal_1.6mm-PCB',
 'BT_MS621T': 'Battery.pretty/BatteryHolder_Seiko_MS621F',
 'HDR_2x14_P2.0': 'Connector_PinHeader_2.00mm.pretty/PinHeader_2x14_P2.00mm_Horizontal',
 'HDR_1x02_P2.54': 'Connector_PinHeader_2.54mm.pretty/PinHeader_1x02_P2.54mm_Vertical',
}
for name, rel in mapping.items():
    sp = os.path.join(SRC, rel + '.kicad_mod')
    if not os.path.exists(sp):
        print('MISSING', sp); continue
    t = open(sp, encoding='utf-8').read()
    # rename footprint in header
    t2 = re.sub(r'^\(footprint "[^"]+"', f'(footprint "{name}"', t, count=1)
    open(os.path.join(DST, name+'.kicad_mod'),'w',encoding='utf-8').write(t2)
    pads = re.findall(r'\(pad "([^"]+)"', t)
    print(f'{name:15s} <- {rel}  pads={sorted(set(pads))[:14]}')
