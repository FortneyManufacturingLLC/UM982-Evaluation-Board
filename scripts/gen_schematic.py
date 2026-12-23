import os, uuid, math
import design
OUT = r'C:\dev\um982eb-kicad'
os.makedirs(OUT, exist_ok=True)
def U(): return str(uuid.uuid4())
def f(v): return ('%.3f' % v).rstrip('0').rstrip('.') or '0'

# ---------------- symbol definitions ----------------
SYMS = {}   # name -> dict(pins: list of (num,name,x,y,angle), rect (x1,y1,x2,y2) or circle r, ref_prefix, hide_pin_numbers)
def symdef(name, pins, rect=None, circle=None, prefix='U', ref_at=(0,0), val_at=(0,0)):
    SYMS[name] = dict(pins=pins, rect=rect, circle=circle, prefix=prefix, ref_at=ref_at, val_at=val_at)

# 2-pin horizontal symbols
for nm,pre in [('R','R'),('C','C'),('L','L'),('LED','D'),('D','D'),('BAT','BT')]:
    symdef(nm, [('1','~',-5.08,0,0),('2','~',5.08,0,180)], rect=(-2.54,-1.27,2.54,1.27), prefix=pre)
symdef('TP', [('1','TP',-2.54,0,0)], circle=(0,0,1.27), prefix='TP')
symdef('MH', [('1','MH',0,-5.08,90)], circle=(0,0,2.54), prefix='X')
symdef('FC1', [('1','1',-7.62,0,0),('2','2',0,-5.08,90),('3','3',7.62,0,180)], rect=(-3.81,-2.54,3.81,2.54), prefix='FC')
symdef('SOT5', [('5','VIN',-7.62,5.08,0),('4','ON',-7.62,0,0),('2','GND',-7.62,-5.08,0),
                ('1','VOUT',7.62,5.08,180),('3','FLAGB',7.62,-5.08,180)], rect=(-5.08,-6.35,5.08,6.35), prefix='U')
symdef('U3', [('7','IN#1',-10.16,6.35,0),('8','IN#2',-10.16,3.81,0),('5','EN',-10.16,0,0),('6','NR',-10.16,-3.81,0),
              ('1','OUT#1',10.16,6.35,180),('2','OUT#2',10.16,3.81,180),('3','FB/SNS',10.16,0,180),('4','GND',10.16,-3.81,180),('9','EP',10.16,-6.35,180)],
      rect=(-7.62,-7.62,7.62,7.62), prefix='U')
symdef('U4', [('6','VIN',-10.16,7.62,0),('8','SHDN#',-10.16,5.08,0),('2','GND#1',-10.16,2.54,0),('5','GND#2',-10.16,0,0),('9','EP',-10.16,-2.54,0),('7','SS',-10.16,-5.08,0),
              ('3','SW#1',10.16,6.35,180),('4','SW#2',10.16,3.81,180),('1','FB',10.16,0,180)],
      rect=(-7.62,-8.89,7.62,8.89), prefix='U')
symdef('MMCX', [('1','1',7.62,0,180),('2','2',-7.62,0,0)],
      rect=(-5.08,-5.08,5.08,5.08), prefix='J')
# J6 28 pin
p=[]
for i in range(14):
    y=16.51-2.54*i
    p.append((str(2*i+2),'~',-12.7,y,0))
    p.append((str(2*i+1),'~',12.7,y,180))
symdef('HDR28', p, rect=(-10.16,-17.78,10.16,17.78), prefix='J')
symdef('HDR2', [('1','1',-5.08,1.27,0),('2','2',5.08,1.27,180)], rect=(-2.54,-2.54,2.54,2.54), prefix='J')
# UM982 48-pin
U1NAMES = {
 1:'GND#01',2:'ANT1_IN',3:'GND#03',4:'GND#04',5:'V_BCKP',6:'SPIS_CSN',7:'SPIS_MOSI',8:'SPIS_CLK',9:'SPIS_MISO',10:'SPIS_SDRY',
 11:'RSV#11',12:'RSV#12',13:'RSV#13',14:'ERR_STAT',15:'PVT_STAT',16:'RTK_STAT',17:'RXD1',18:'TXD1',19:'RXD2',20:'TXD2',
 21:'SCL',22:'SDA',23:'VCCIN#23',24:'VCCIN#24',25:'BIF#25',26:'BIF#26',27:'TXD3',28:'RXD3',29:'RSV#29',30:'PPS',
 31:'RSV#31',32:'EVENT',33:'RESET_N',34:'GND#34',35:'GND#35',36:'ANT2_IN',37:'GND#37',38:'RSV#38',39:'RSV#39',40:'RSV#40',
 41:'GND#41',42:'RSV#42',43:'GND#43',44:'RSV#44',45:'GND#45',46:'RSV#46',47:'RSV#47',48:'RSV#48'}
p=[]; ytop=38.1
for i,n in enumerate(range(43,49)):
    p.append((str(n), U1NAMES[n], -20.32, ytop-2.54*i, 0))
for i,n in enumerate(range(1,23)):
    p.append((str(n), U1NAMES[n], -20.32, 22.86-2.54*i, 0))
for i,n in enumerate(range(42,24,-1)):
    p.append((str(n), U1NAMES[n], 20.32, ytop-2.54*i, 180))
p.append(('24',U1NAMES[24],20.32,-10.16,180))
p.append(('23',U1NAMES[23],20.32,-12.7,180))
symdef('UM982', p, rect=(-17.78,-33.02,17.78,40.64), prefix='U')

def libsym_sexp(name):
    d = SYMS[name]
    L=[]
    L.append(f'    (symbol "um982eb:{name}" (pin_names (offset 0.254)) (exclude_from_sim no) (in_bom yes) (on_board yes)')
    L.append(f'      (property "Reference" "{d["prefix"]}" (at 0 5.08 0) (effects (font (size 1.27 1.27))))')
    L.append(f'      (property "Value" "{name}" (at 0 -5.08 0) (effects (font (size 1.27 1.27))))')
    L.append(f'      (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    L.append(f'      (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    L.append(f'      (property "Description" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))')
    L.append(f'      (symbol "{name}_0_1"')
    if d['rect']:
        x1,y1,x2,y2 = d['rect']
        L.append(f'        (rectangle (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width 0.254) (type default)) (fill (type background)))')
    if d['circle']:
        cx,cy,r = d['circle']
        L.append(f'        (circle (center {f(cx)} {f(cy)}) (radius {f(r)}) (stroke (width 0.254) (type default)) (fill (type none)))')
    L.append('      )')
    L.append(f'      (symbol "{name}_1_1"')
    for num,pname,px,py,ang in d['pins']:
        L.append(f'        (pin passive line (at {f(px)} {f(py)} {ang}) (length 2.54) (name "{pname}" (effects (font (size 1.0 1.0)))) (number "{num}" (effects (font (size 1.0 1.0)))))')
    L.append('      )')
    L.append('    )')
    return '\n'.join(L)

# ---------------- schematic construction ----------------
root = U()
lines = []
def wire(x1,y1,x2,y2):
    lines.append(f'  (wire (pts (xy {f(x1)} {f(y1)}) (xy {f(x2)} {f(y2)})) (stroke (width 0) (type default)) (uuid "{U()}"))')
def glabel(txt,x,y,ang):
    just = 'right' if ang==180 else ('left' if ang==0 else 'left')
    lines.append(f'  (global_label "{txt}" (shape passive) (at {f(x)} {f(y)} {ang}) (fields_autoplaced yes) (effects (font (size 1.0 1.0)) (justify {just})) (uuid "{U()}") (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {f(x)} {f(y)} 0) (effects (font (size 1.0 1.0)) (hide yes))))')
def no_connect(x,y):
    lines.append(f'  (no_connect (at {f(x)} {f(y)}) (uuid "{U()}"))')
def sch_text(txt,x,y,size=4):
    lines.append(f'  (text "{txt}" (exclude_from_sim no) (at {f(x)} {f(y)} 0) (effects (font (size {f(size)} {f(size)}) (thickness 0.6)) (justify left bottom)) (uuid "{U()}"))')

def place(ref, cx, cy, symname, pinpos):
    c = design.COMPS[ref]
    d = SYMS[symname]
    # properties
    refy = cy - (max([abs(p[3]) for p in d['pins']]) + 2.54 if d['pins'] else 3)
    L=[]
    L.append(f'  (symbol (lib_id "um982eb:{symname}") (at {f(cx)} {f(cy)} 0) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp {"yes" if c["dnp"] else "no"}) (uuid "{U()}")')
    L.append(f'    (property "Reference" "{ref}" (at {f(cx)} {f(cy - 2.5)} 0) (effects (font (size 1.1 1.1))))')
    L.append(f'    (property "Value" "{c["value"]}" (at {f(cx)} {f(cy + 2.5)} 0) (effects (font (size 1.0 1.0))))')
    L.append(f'    (property "Footprint" "um982eb:{c["fp"]}" (at {f(cx)} {f(cy)} 0) (effects (font (size 1.0 1.0)) (hide yes)))')
    L.append(f'    (property "Datasheet" "" (at {f(cx)} {f(cy)} 0) (effects (font (size 1.0 1.0)) (hide yes)))')
    L.append(f'    (property "Description" "{c["desc"]}" (at {f(cx)} {f(cy)} 0) (effects (font (size 1.0 1.0)) (hide yes)))')
    for num,_,_,_,_ in d['pins']:
        L.append(f'    (pin "{num}" (uuid "{U()}"))')
    L.append(f'    (instances (project "um982eb" (path "/{root}" (reference "{ref}") (unit 1))))')
    L.append('  )')
    lines.extend(L)
    # attach labels/wires
    for num,pname,px,py,ang in d['pins']:
        sx, sy = cx + px, cy - py
        net = c['pins'].get(num)
        if net is None:
            no_connect(sx, sy)
            continue
        # direction outward based on pin angle: ang in symbol coords: 0 pin points right into body from left => outward left
        # sheet y flips: symbol pin at left (px negative, ang 0) -> outward left; right (ang180) -> outward right; bottom (py negative, ang 90) -> outward down; top (py positive, ang 270) -> outward up
        if ang == 0:   # pin on left side
            wire(sx,sy,sx-3.81,sy); glabel(net, sx-3.81, sy, 180)
        elif ang == 180: # right side
            wire(sx,sy,sx+3.81,sy); glabel(net, sx+3.81, sy, 0)
        elif ang == 90:  # bottom side
            wire(sx,sy,sx,sy+3.81); glabel(net, sx, sy+3.81, 270)
        else:
            wire(sx,sy,sx,sy-3.81); glabel(net, sx, sy-3.81, 90)

# choose symbol per component
def sym_for(ref, c):
    k = c['kind']
    if ref == 'U1': return 'UM982'
    if k in ('FC1',): return 'FC1'
    if k == 'U2': return 'SOT5'
    if k == 'U3': return 'U3'
    if k == 'U4': return 'U4'
    if k == 'J6': return 'HDR28'
    if k == 'J2': return 'MMCX'
    if k == 'HDR2': return 'HDR2'
    if k == 'TP': return 'TP'
    if k == 'MH': return 'MH'
    if len(c['pins']) == 2:
        return {'R':'R','C':'C','L':'L','LED':'LED','tvs':'D','BT1':'BAT'}.get(k) or {'R':'R','C':'C','L':'L','D':'D'}.get(ref[0],'R')
    raise Exception('no symbol for '+ref+' kind '+k)

# layout
placed = []
two_pin = []
multi = []
for ref,c in design.COMPS.items():
    sn = sym_for(ref,c)
    if sn in ('R','C','L','LED','D','BAT'):
        two_pin.append((ref,c,sn))
    else:
        multi.append((ref,c,sn))

# 2-pin grid on left/middle
cols = 9; cellw = 64; cellh = 18; x0 = 70; y0 = 60
for i,(ref,c,sn) in enumerate(two_pin):
    col = i % cols; row = i // cols
    cx = x0 + col*cellw; cy = y0 + row*cellh
    place(ref, cx, cy, sn, None)
    placed.append(ref)
maxrow = len(two_pin)//cols

# multi-pin placement on right side
place('U1', 760, 125, 'UM982', None)
place('J6', 1040, 95, 'HDR28', None)
place('U4', 1040, 285, 'U4', None)
place('U3', 1040, 385, 'U3', None)
place('U2', 740, 340, 'SOT5', None)
place('U5', 740, 420, 'SOT5', None)
place('FC1', 940, 470, 'FC1', None)
place('J5', 700, 520, 'MMCX', None)
place('J7', 850, 520, 'MMCX', None)
place('J1', 1000, 520, 'MMCX', None)
place('J2', 1100, 520, 'MMCX', None)
place('J3', 700, 600, 'HDR2', None)
place('J4', 800, 600, 'HDR2', None)
place('J8', 900, 600, 'HDR2', None)
place('J9', 1000, 600, 'HDR2', None)
# TPs & MH in row at bottom
tprefs = ['TP%d'%i for i in range(1,11)]
for i,r in enumerate(tprefs):
    place(r, 700 + (i%5)*75, 670 + (i//5)*40, 'TP', None)
for i,r in enumerate(['X1','X2','X3','X4']):
    place(r, 1040 + i*45, 670, 'MH', None)

# block labels
sch_text('UM982eb (Unicore) - reconstructed from UM982eb User Manual R1.2 schematics (sheets 3 & 4 of 5).', 20, 22, 5)
sch_text('Signal / passive grid (all two-pin parts, grouped by designator order)', 20, 42, 3)
sch_text('UM982 GNSS module', 700, 66, 3.5)
sch_text('J6 28-pin interface (CH71283V100)', 975, 45, 3)
sch_text('DC/DC 5V', 1000, 250, 3)
sch_text('LDO 3.3V', 1000, 355, 3)
sch_text('Antenna bias switches', 680, 315, 3)
sch_text('Power filter + MMCX + debug headers', 680, 470, 3)
sch_text('Test points / holes', 680, 640, 3)

all_syms = sorted(set(sym_for(r,c) for r,c in design.COMPS.items()))
sch = []
sch.append(f'(kicad_sch (version 20241229) (generator "eeschema") (generator_version "9.0")')
sch.append(f'  (uuid "{root}")')
sch.append(f'  (paper "A0")')
sch.append(f'  (title_block (title "UM982eb - reconstructed") (rev "0.1") (comment 1 "Reconstructed from Unicore UM982eb User Manual R1.2 appendix schematics & assembly drawings"))')
sch.append('  (lib_symbols')
for sn in all_syms:
    sch.append(libsym_sexp(sn))
sch.append('  )')
sch.extend(lines)
sch.append(f'  (sheet_instances (path "/" (page "1")))')
sch.append(')')
open(os.path.join(OUT,'um982eb.kicad_sch'),'w',encoding='utf-8').write('\n'.join(sch))
open(os.path.join(OUT,'um982eb.kicad_pro'),'w').write('{"meta":{"filename":"um982eb.kicad_pro","version":1}}')
print('placed', len(placed)+len(multi)+len(tprefs)+4, 'of', len(design.COMPS), 'two_pin', len(two_pin), 'multi', len(multi))
