import re, shutil, os
SRC = r'C:\Users\killo\AppData\Local\Programs\KiCad\9.0\share\kicad\footprints'
DST = r'C:\dev\um982eb-kicad\um982eb.pretty'
# copy D_SOD-523 as D_SOD523
shutil.copyfile(os.path.join(SRC,'Diode_SMD.pretty','D_SOD-523.kicad_mod'), os.path.join(DST,'D_SOD523.kicad_mod'))
p=os.path.join(DST,'D_SOD523.kicad_mod'); s=open(p,encoding='utf-8').read(); s=s.replace('(footprint "D_SOD-523"','(footprint "D_SOD523"',1); open(p,'w',encoding='utf-8').write(s)
# MMCX vertical
shutil.copyfile(os.path.join(SRC,'Connector_Coaxial.pretty','MMCX_Molex_73415-1471_Vertical.kicad_mod'), os.path.join(DST,'MMCX.kicad_mod'))
p=os.path.join(DST,'MMCX.kicad_mod'); s=open(p,encoding='utf-8').read(); s=s.replace('(footprint "MMCX_Molex_73415-1471_Vertical"','(footprint "MMCX"',1); open(p,'w',encoding='utf-8').write(s)
# MH pad 5.5
p=os.path.join(DST,'MH_PLATED_3.4.kicad_mod'); s=open(p,encoding='utf-8').read(); s=s.replace('(size 5.6 5.6)','(size 5.5 5.5)'); open(p,'w',encoding='utf-8').write(s)
# inspect pads
for fn in ['HDR_2x14_P2.0','SOT23_5','D_SOD323','D_SOD523','MMCX','BT_MS621T']:
    p=os.path.join(DST, fn+'.kicad_mod'); t=open(p,encoding='utf-8').read()
    pads=re.findall(r'\(pad "([^"]+)"[^\n]*\n\s*\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?[^\n]*\n\s*\(size ([-\d.]+) ([-\d.]+)\)', t)
    print(fn, 'pads', len(pads), [(a,b,c,d or '0',e,g) for a,b,c,d,e,g in pads[:10]])
    # edge cuts count
    print('   edgecuts', t.count('Edge.Cuts'))
