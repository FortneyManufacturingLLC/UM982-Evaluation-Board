import os, shutil, json, csv, sys
sys.path.insert(0, r'C:\Users\killo\AppData\Local\Temp\opencode')
import design
OUT = r'C:\dev\um982eb-kicad'
TMP = r'C:\Users\killo\AppData\Local\Temp\opencode'
for sub in ['docs','scripts','reports']:
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)

# docs
for s,d in [('um982eb_manual_r1_2.pdf','docs/UM982eb_User_Manual_EN_R1.2.pdf'),
            ('um982_manual_r1_1.pdf','docs/UM982_User_Manual_EN_R1.1.pdf'),
            ('ref_commands_r1_4.pdf','docs/Unicore_Reference_Commands_Manual_N4_V2_EN_R1.4.pdf')]:
    if os.path.exists(os.path.join(TMP,s)):
        shutil.copyfile(os.path.join(TMP,s), os.path.join(OUT,d))

# scripts & data
for s in ['design.py','gen_footprints.py','copy_std_fps.py','fix_libs2.py','fix_fp3.py','gen_schematic.py','gen_libs.py','placements.py','build_board.py','label_assign_bottom.json','placements_bottom.json','comps_bottom.json']:
    if os.path.exists(os.path.join(TMP,s)):
        shutil.copyfile(os.path.join(TMP,s), os.path.join(OUT,'scripts',s))

# CSVs
bottom = json.load(open(os.path.join(TMP,'placements_bottom.json')))
top = {'U1':(33.12,22.73,0),'J1':(62.00,4.99,0),'J2':(62.00,40.51,0),
       'X1':(3.32,5.61,0),'X2':(67.79,5.61,0),'X3':(3.32,39.88,0),'X4':(67.79,39.88,0)}
led_y = [11.20,12.98,14.75,16.53,18.30,20.09,21.86,23.64,25.41,27.19,28.97,30.75,32.52,34.29]
for i in range(14): top['D%d'%(i+1)] = (60.97, led_y[i], 0)
# BOM
with open(os.path.join(OUT,'bom.csv'),'w',newline='',encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Reference','Value','Footprint','DNP','Description'])
    for ref in sorted(design.COMPS, key=lambda r:(r[0], int(''.join(ch for ch in r if ch.isdigit()) or 0))):
        c=design.COMPS[ref]
        w.writerow([ref,c['value'],'um982eb:'+c['fp'],'DNP' if c['dnp'] else '',c['desc']])
# placement
with open(os.path.join(OUT,'placement.csv'),'w',newline='',encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Reference','Side','X_mm','Y_mm','Rotation_deg','Footprint','Value','Source'])
    for ref,(x,y,r) in top.items():
        src = 'assembly_top_drawing' if ref!='U1' else 'assembly_top_drawing'
        w.writerow([ref,'Top',round(x,2),round(y,2),r,design.COMPS[ref]['fp'],design.COMPS[ref]['value'],src])
    for ref,p in bottom.items():
        w.writerow([ref,'Bottom',round(p['x'],2),round(p['y'],2),p['rot'],design.COMPS[ref]['fp'],design.COMPS[ref]['value'],p['src']])
    for ref,(x,y) in {'X5':(10.20,4.70),'X6':(56.10,4.70),'X7':(10.20,40.40),'X8':(56.10,40.40)}.items():
        w.writerow([ref,'Top',x,y,0,'MH_INNER_2.5','Mounting hole inner (GND)','photo-measured'])
# netlist pins
with open(os.path.join(OUT,'netlist_pins.csv'),'w',newline='',encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Reference','Pin','Net'])
    for ref in sorted(design.COMPS):
        for pin,net in design.COMPS[ref]['pins'].items():
            w.writerow([ref,pin,net if net else '(unconnected)'])
# J6 pin table
with open(os.path.join(OUT,'J6_pinout.csv'),'w',newline='',encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['J6_pin','Net','UB482 table wording'])
    ub = {1:'SPI_MOSI',2:'SPI_CS',3:'SPI_CLK',4:'TPO_MID',5:'RSV (LNA_PWR)',6:'VCC',7:'SPI_MISO',8:'RXD3',9:'RESETIN_N',10:'FRESET_N',11:'EVENT',12:'RSV (SPEED)',13:'TXD3',14:'GND',15:'TXD1',16:'RXD1',17:'GND',18:'TXD2',19:'RXD2',20:'GND',21:'PV',22:'GND',23:'PPS',24:'RSV (FWR)',25:'TPO+',26:'TPI+',27:'TPO-',28:'TPI-'}
    for pin in sorted(design.COMPS['J6']['pins']):
        w.writerow([pin, design.COMPS['J6']['pins'][pin], ub[int(pin)]])
print('csvs written')
