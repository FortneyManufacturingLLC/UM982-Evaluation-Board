import os, uuid
OUT = r'C:\dev\um982eb-kicad'
LIB = os.path.join(OUT, 'um982eb.pretty')
os.makedirs(LIB, exist_ok=True)
def U(): return str(uuid.uuid4())

def fmt(v): return ('%.4f' % v).rstrip('0').rstrip('.')

def write_fp(name, descr, items, attrs='smd', tags=''):
    body = '\n'.join('  '+it for it in items)
    txt = f'''(footprint "{name}"
  (version 20241229)
  (generator "um982eb_gen")
  (generator_version "9.0")
  (layer "F.Cu")
  (descr "{descr}")
  (tags "{tags}")
  (property "Reference" "REF**" (at 0 -2 0) (unlocked yes) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (property "Value" "VAL**" (at 0 2 0) (unlocked yes) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (attr {attrs})
{body}
)
'''
    open(os.path.join(LIB, name+'.kicad_mod'), 'w', encoding='utf-8').write(txt)

def line(x1,y1,x2,y2,layer='F.SilkS',w=0.12):
    return f'(fp_line (start {fmt(x1)} {fmt(y1)}) (end {fmt(x2)} {fmt(y2)}) (stroke (width {w}) (type solid)) (layer "{layer}") (uuid "{U()}"))'
def rect(x1,y1,x2,y2,layer='F.SilkS',w=0.12):
    return '\n'.join([line(x1,y1,x2,y1,layer,w), line(x2,y1,x2,y2,layer,w), line(x2,y2,x1,y2,layer,w), line(x1,y2,x1,y1,layer,w)])
def circ(cx,cy,r,layer='F.SilkS',w=0.12,fill='none'):
    return f'(fp_circle (center {fmt(cx)} {fmt(cy)}) (end {fmt(cx+r)} {fmt(cy)}) (stroke (width {w}) (type solid)) (fill {fill}) (layer "{layer}") (uuid "{U()}"))'
def text(txt,x,y,layer='F.SilkS',size=0.8,thick=0.12,rot=0):
    return f'(fp_text user "{txt}" (at {fmt(x)} {fmt(y)} {rot}) (layer "{layer}") (effects (font (size {fmt(size)} {fmt(size)}) (thickness {fmt(thick)}))))'
def pad(num, typ, shape, x, y, w, h, layers='F.Cu F.Paste F.Mask', drill=None, rratio=None, rot=None):
    s = f'(pad "{num}" {typ} {shape} (at {fmt(x)} {fmt(y)}{"" if rot is None else " "+fmt(rot)}) (size {fmt(w)} {fmt(h)})'
    if drill is not None: s += f' (drill {fmt(drill)})'
    s += f' (layers ' + ' '.join('"%s"'%l for l in layers.split()) + ')'
    if rratio is not None: s += f' (roundrect_rratio {fmt(rratio)})'
    s += ')'
    return s

def chip2(name, descr, padw, padh, spacing, bodyw, bodyh, cy=1.1, silk_extra=None):
    items=[]
    items.append(rect(-bodyw/2,-bodyh/2,bodyw/2,bodyh/2,'F.Fab',0.1))
    items.append(rect(-bodyw/2,-bodyh/2,bodyw/2,bodyh/2,'F.SilkS',0.12))
    items.append(pad('1','smd','roundrect',-spacing/2,0,padw,padh,rratio=0.25))
    items.append(pad('2','smd','roundrect',spacing/2,0,padw,padh,rratio=0.25))
    items.append(rect(-(spacing/2+padw/2+0.15),-(padh/2+0.15),(spacing/2+padw/2+0.15),(padh/2+0.15),'F.CrtYd',0.05))
    write_fp(name, descr, items, 'smd')

chip2('R_0402','Resistor SMD 0402 (1.0x0.5mm)',0.55,0.65,1.02,0.95,0.45)
chip2('R_0603','Resistor SMD 0603 (1.6x0.8mm)',0.9,0.95,1.6,1.5,0.7)
chip2('R_0805','Resistor SMD 0805 (2.0x1.25mm)',1.05,1.45,1.9,1.9,1.1)
chip2('C_0603','Capacitor SMD 0603 (1.6x0.8mm)',0.9,0.95,1.6,1.5,0.7)
chip2('C_0805','Capacitor SMD 0805 (2.0x1.25mm)',1.05,1.45,1.9,1.9,1.1)
chip2('L_0603','Inductor SMD 0603 (1.6x0.8mm)',0.9,0.95,1.6,1.5,0.7)
chip2('L_1206','Inductor SMD 1206 (3.2x1.6mm)',1.2,1.8,3.0,3.0,1.4)
# LED 0603 with polarity marker
items=[rect(-0.75,-0.35,0.75,0.35,'F.Fab',0.1), rect(-0.95,-0.4,0.95,0.4,'F.SilkS',0.12),
       pad('1','smd','roundrect',-0.8,0,0.9,0.85,rratio=0.25), pad('2','smd','roundrect',0.8,0,0.9,0.85,rratio=0.25),
       line(-0.2,-0.55,-0.2,0.55,'F.SilkS',0.12), rect(-1.45,-0.7,1.45,0.7,'F.CrtYd',0.05)]
write_fp('LED_0603','LED SMD 0603 (1.6x0.8mm)',items,'smd')

# diodes
def diode2(name, descr, padw,padh,spacing,bodyw,bodyh):
    items=[rect(-bodyw/2,-bodyh/2,bodyw/2,bodyh/2,'F.Fab',0.1), rect(-bodyw/2,-bodyh/2,bodyw/2,bodyh/2,'F.SilkS',0.12),
           line(-0.35,-bodyh/2, -0.35, bodyh/2,'F.SilkS',0.15), line(-0.35,-bodyh/2+0.1, 0,0,'F.SilkS',0.12), line(-0.35,bodyh/2-0.1,0,0,'F.SilkS',0.12),
           pad('1','smd','roundrect',-spacing/2,0,padw,padh,rratio=0.15), pad('2','smd','roundrect',spacing/2,0,padw,padh,rratio=0.15),
           rect(-(spacing/2+padw/2+0.15),-(padh/2+0.15),(spacing/2+padw/2+0.15),(padh/2+0.15),'F.CrtYd',0.05)]
    write_fp(name, descr, items, 'smd')
diode2('D_SOD123FL','Diode SOD-123FL (2.8x1.8mm)',1.05,1.25,3.6,2.5,1.3)
diode2('D_SOD323','Diode SOD-323 (1.7x1.25mm)',0.7,0.9,2.6,1.55,0.8)
diode2('D_ESD','ESD protection diode, SOD-523 footprint (1.2x0.8mm)',0.55,0.65,1.1,0.9,0.5)

# FC1 3-terminal feedthrough cap
items=[rect(-1.6,-1.0,1.6,1.0,'F.Fab',0.1), rect(-1.7,-1.0,1.7,1.0,'F.SilkS',0.12),
       pad('1','smd','roundrect',-1.15,0,0.8,1.3,rratio=0.2), pad('3','smd','roundrect',1.15,0,0.8,1.3,rratio=0.2),
       pad('2','smd','roundrect',0,-0.75,0.9,0.5,rratio=0.2), pad('2','smd','roundrect',0,0.75,0.9,0.5,rratio=0.2),
       rect(-2.0,-1.35,2.0,1.35,'F.CrtYd',0.05)]
write_fp('FC_NFM21P','Feedthrough capacitor NFM21P 0805 3-terminal',items,'smd')

# BT1 MS621T coin cell
items=[circ(0,0,3.2,'F.Fab',0.1), circ(0,0,3.2,'F.SilkS',0.12), circ(0,0,0.5,'F.SilkS',0.1),
       pad('1','smd','roundrect',2.54,0,1.2,2.2,rratio=0.1), pad('2','smd','roundrect',-2.54,0,1.0,2.2,rratio=0.1),
       rect(-4.2,-3.5,4.2,3.5,'F.CrtYd',0.05),
       text('+',2.54,-1.7,'F.SilkS',1.0,0.15)]
write_fp('BT_MS621T','Coin cell holder / tab cell MS621T (6.8mm)',items,'smd')

# SOT-23-5
items=[rect(-1.5,-1.0,1.5,1.0,'F.Fab',0.1), rect(-1.6,-1.1,1.6,1.1,'F.SilkS',0.12)]
for num,x,y in [('1',-1.4,-0.95),('2',-1.4,0),('3',-1.4,0.95),('4',1.4,0.95),('5',1.4,-0.95)]:
    items.append(pad(num,'smd','roundrect',x,y,0.65,1.1,rratio=0.15))
items.append(rect(-2.2,-1.6,2.2,1.6,'F.CrtYd',0.05))
write_fp('SOT23_5','SOT-23-5 package (2.9x1.6mm)',items,'smd')

# SON8 3x3 (TPS7A8101DRB)
items=[rect(-1.5,-1.5,1.5,1.5,'F.Fab',0.1), rect(-1.6,-1.6,1.6,1.6,'F.SilkS',0.12), circ(-1.0,1.0,0.15,'F.SilkS',0.1,'solid')]
for i,y in enumerate([-0.975,-0.325,0.325,0.975]):
    items.append(pad(str(i+1),'smd','roundrect',-1.4,y,0.35,0.5,rratio=0.15))
for i,y in enumerate([0.975,0.325,-0.325,-0.975]):
    items.append(pad(str(5+i),'smd','roundrect',1.4,y,0.35,0.5,rratio=0.15))
items.append(pad('9','smd','roundrect',0,0,1.7,2.4,rratio=0.1))
items.append(rect(-2.1,-1.9,2.1,1.9,'F.CrtYd',0.05))
write_fp('SON8_3x3','VSON-8 3x3mm 0.65mm pitch with EP (TI DRB)',items,'smd')

# DFN8 3x2 (LT3467AIDDB)
items=[rect(-1.5,-1.0,1.5,1.0,'F.Fab',0.1), rect(-1.6,-1.1,1.6,1.1,'F.SilkS',0.12), circ(-1.05,-0.6,0.14,'F.SilkS',0.1,'solid')]
for i,y in enumerate([-0.75,-0.25,0.25,0.75]):
    items.append(pad(str(i+1),'smd','roundrect',-1.35,y,0.3,0.35,rratio=0.15))
for i,y in enumerate([0.75,0.25,-0.25,-0.75]):
    items.append(pad(str(5+i),'smd','roundrect',1.35,y,0.3,0.35,rratio=0.15))
items.append(pad('9','smd','roundrect',0,0,1.6,0.8,rratio=0.1))
items.append(rect(-2.0,-1.45,2.0,1.45,'F.CrtYd',0.05))
write_fp('DFN8_3x2','DFN-8 3x2mm 0.5mm pitch with EP (LT3467AIDDB)',items,'smd')

# MMCX
items=[circ(0,0,2.0,'F.Fab',0.1), circ(0,0,2.1,'F.SilkS',0.12)]
for num,x,y in [('1',0,0),('2',-2.2,0),('3',2.2,0),('4',0,-2.2),('5',0,2.2)]:
    items.append(pad(num,'thru_hole','circle',x,y,1.2,1.2,layers='*.Cu *.Mask',drill=0.6))
items.append(rect(-3.0,-3.0,3.0,3.0,'F.CrtYd',0.05))
write_fp('MMCX','MMCX coaxial connector (5 pads: 1 centre, 2-5 shield)',items,'through_hole')

# 2x14 header 2mm
items=[line(-1.0,-13.0,1.0,-13.0,'F.Fab',0.1), line(-1.0,13.0,1.0,13.0,'F.Fab',0.1),
       line(-1.0,-13.0,-1.0,13.0,'F.Fab',0.1), line(1.0,-13.0,1.0,13.0,'F.Fab',0.1),
       rect(-2.2,-13.2,2.2,13.2,'F.CrtYd',0.05)]
for i in range(14):
    y=-13.0+2.0*i
    items.append(pad(str(2*i+1),'thru_hole','rect' if i==0 else 'oval',-1.0,y,1.1,1.3,layers='*.Cu *.Mask',drill=0.8))
    items.append(pad(str(2*i+2),'thru_hole','oval',1.0,y,1.1,1.3,layers='*.Cu *.Mask',drill=0.8))
write_fp('HDR_2x14_P2.0','Dual-row 2x14 pin header, 2.0mm pitch (CH71283V100)',items,'through_hole')

# 1x02 2.54 header
items=[rect(-1.3,-2.8,1.3,2.8,'F.CrtYd',0.05), rect(-1.0,-2.54,1.0,2.54,'F.SilkS',0.12)]
items.append(pad('1','thru_hole','rect',0,-1.27,1.7,1.7,layers='*.Cu *.Mask',drill=1.0))
items.append(pad('2','thru_hole','circle',0,1.27,1.7,1.7,layers='*.Cu *.Mask',drill=1.0))
write_fp('HDR_1x02_P2.54','1x2 pin header 2.54mm (debug port)',items,'through_hole')

# test point
items=[circ(0,0,0.85,'F.Fab',0.1), circ(0,0,0.95,'F.SilkS',0.12), pad('1','thru_hole','circle',0,0,1.7,1.7,layers='*.Cu *.Mask',drill=0.9), circ(0,0,1.1,'F.CrtYd',0.05)]
write_fp('TP_1P7','Through-hole test point (1.7mm pad, 0.9mm drill)',items,'through_hole')

# mounting holes
items=[circ(0,0,3.25,'F.Fab',0.1), circ(0,0,3.3,'F.SilkS',0.12), pad('1','thru_hole','circle',0,0,6.5,6.5,layers='*.Cu *.Mask',drill=3.4), circ(0,0,3.6,'F.CrtYd',0.05)]
write_fp('MH_PLATED_3.4','Plated mounting hole 3.4mm drill, 6.5mm pad (socket hole X)',items,'through_hole')
items=[circ(0,0,2.05,'F.Fab',0.1), circ(0,0,2.1,'F.SilkS',0.12), pad('1','thru_hole','circle',0,0,4.0,4.0,layers='*.Cu *.Mask',drill=2.5), circ(0,0,2.4,'F.CrtYd',0.05)]
write_fp('MH_INNER_2.5','Plated inner mounting hole 2.5mm drill, 4.0mm pad (X5-X8)',items,'through_hole')

# UM982 module footprint
items=[]
W,H = 21.0,16.0
items.append(rect(-W/2,-H/2,W/2,H/2,'F.Fab',0.1))
# silk outline with pin1 chamfer bottom-left
items.append(line(-W/2,-H/2,W/2,-H/2,'F.SilkS',0.15)); items.append(line(W/2,-H/2,W/2,H/2,'F.SilkS',0.15))
items.append(line(W/2,H/2,-W/2+2.0,H/2,'F.SilkS',0.15)); items.append(line(-W/2+2.0,H/2,-W/2,H/2-2.0,'F.SilkS',0.15)); items.append(line(-W/2,H/2-2.0,-W/2,-H/2,'F.SilkS',0.15))
items.append(circ(-W/2+1.3,H/2-1.3,0.35,'F.SilkS',0.15,'solid'))
items.append(rect(-W/2-0.4,-H/2-0.4,W/2+0.4,H/2+0.4,'F.CrtYd',0.05))
# perimeter pads: top/bottom rows
for p in range(1,14):
    x=-7.62+(p-1)*1.27; items.append(pad(str(p),'smd','roundrect',x,6.95,0.82,1.05,rratio=0.15))
for p in range(25,38):
    k=37-p; x=-7.62+k*1.27; items.append(pad(str(p),'smd','roundrect',x,-6.95,0.82,1.05,rratio=0.15))
for p in range(14,25):
    y=6.35-(p-14)*1.27; items.append(pad(str(p),'smd','roundrect',9.45,y,1.05,0.82,rratio=0.15))
for p in range(38,49):
    y=-6.35+(p-38)*1.27; items.append(pad(str(p),'smd','roundrect',-9.45,y,1.05,0.82,rratio=0.15))
# thermal pads Y1..Y35 (5 rows x 7 cols pitch 2.1mm), bottom test pads B.Cu? place on F.Cu as module ground pads
n=1
for row in range(5):
    for col in range(7):
        x=-6.3+col*2.1; y=-4.2+row*2.1
        items.append(pad('Y%d'%n,'smd','roundrect',x,y,1.15,1.15,rratio=0.15))
        n+=1
write_fp('UM982_LGA48','Unicore UM982 48-pin LGA 21x16mm + 35 thermal GND pads (reconstructed)',items,'smd')

print('footprints written:', len(os.listdir(LIB)))
