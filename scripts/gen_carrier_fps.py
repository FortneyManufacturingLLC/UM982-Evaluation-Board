import os, uuid
OUT = r'C:\dev\um982-evaluation-board\carrier-footprints\UM982EB_Carrier.pretty'
os.makedirs(OUT, exist_ok=True)
U = lambda: str(uuid.uuid4())
def f(v): return ('%.4f' % v).rstrip('0').rstrip('.') or '0'
W, H = 71.08, 45.47
CX, CY = W/2, H/2   # footprint origin = eval-board centre
R = 2.54

# hole centres in eval-board top-left coords (mm)
outer = {'X1':(3.32,5.61), 'X2':(67.79,5.61), 'X3':(3.32,39.88), 'X4':(67.79,39.88)}
inner = {'X5':(10.20,4.70), 'X6':(56.10,4.70), 'X7':(10.20,40.40), 'X8':(56.10,40.40)}
def rel(p): return (p[0]-CX, p[1]-CY)

def fp_line(x1,y1,x2,y2,layer,w=0.1):
    return f'  (fp_line (start {f(x1)} {f(y1)}) (end {f(x2)} {f(y2)}) (stroke (width {f(w)}) (type solid)) (layer "{layer}") (uuid "{U()}"))'
def outline(layer,w=0.1):
    # rounded rect approximated with arcs using fp_arc (KiCad 9)
    x1,y1,x2,y2 = -CX,-CY,CX,CY
    L=[]
    L.append(fp_line(x1+R,y1,x2-R,y1,layer,w))            # top
    L.append(f'  (fp_arc (start {f(x2-R)} {f(y1)}) (mid {f(x2-R+R*0.7071)} {f(y1+R-R*0.7071)}) (end {f(x2)} {f(y1+R)}) (stroke (width {f(w)}) (type solid)) (layer "{layer}") (uuid "{U()}"))')
    L.append(fp_line(x2,y1+R,x2,y2-R,layer,w))            # right
    L.append(f'  (fp_arc (start {f(x2)} {f(y2-R)}) (mid {f(x2-R+R*0.7071)} {f(y2-R+R*0.7071)}) (end {f(x2-R)} {f(y2)}) (stroke (width {f(w)}) (type solid)) (layer "{layer}") (uuid "{U()}"))')
    L.append(fp_line(x2-R,y2,x1+R,y2,layer,w))            # bottom
    L.append(f'  (fp_arc (start {f(x1+R)} {f(y2)}) (mid {f(x1+R-R*0.7071)} {f(y2-R+R*0.7071)}) (end {f(x1)} {f(y2-R)}) (stroke (width {f(w)}) (type solid)) (layer "{layer}") (uuid "{U()}"))')
    L.append(fp_line(x1,y2-R,x1,y1+R,layer,w))            # left
    L.append(f'  (fp_arc (start {f(x1)} {f(y1+R)}) (mid {f(x1+R-R*0.7071)} {f(y1+R-R*0.7071)}) (end {f(x1+R)} {f(y1)}) (stroke (width {f(w)}) (type solid)) (layer "{layer}") (uuid "{U()}"))')
    return '\n'.join(L)
def rect(x1,y1,x2,y2,layer,w=0.1):
    return '\n'.join([fp_line(x1,y1,x2,y1,layer,w), fp_line(x2,y1,x2,y2,layer,w), fp_line(x2,y2,x1,y2,layer,w), fp_line(x1,y2,x1,y1,layer,w)])
def fp_text(txt,x,y,layer,size=0.8,thick=0.12):
    return f'  (fp_text user "{txt}" (at {f(x)} {f(y)} 0) (layer "{layer}") (effects (font (size {f(size)} {f(size)}) (thickness {f(thick)}))))'
def npth(x,y,d):
    return f'  (pad "" np_thru_hole circle (at {f(x)} {f(y)}) (size {f(d)} {f(d)}) (drill {f(d)}) (layers "*.Cu" "*.Mask") (uuid "{U()}"))'

def build(name, descr, holes, standin=False):
    parts = []
    parts.append(f'(footprint "{name}"')
    parts.append('  (version 20241229)')
    parts.append('  (generator "um982eb_gen")')
    parts.append('  (generator_version "9.0")')
    parts.append('  (layer "F.Cu")')
    parts.append(f'  (descr "{descr}")')
    parts.append('  (tags "UM982eb carrier mounting holes")')
    parts.append('  (attr exclude_from_pos_files exclude_from_bom)')
    parts.append(f'  (property "Reference" "REF**" (at 0 {f(-CY-2.5)} 0) (unlocked yes) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    parts.append(f'  (property "Value" "{name}" (at 0 {f(CY+2.5)} 0) (unlocked yes) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
    # eval board outline on Fab + Silk, courtyard slightly expanded
    parts.append(outline('F.Fab', 0.12))
    parts.append(outline('F.SilkS', 0.15))
    parts.append(outline('F.CrtYd', 0.05))
    # outer courtyard a bit bigger? keep board outline + 0.25mm
    parts.append(outline('Cmts.User', 0.1))
    # labels for corners / module
    parts.append(fp_text('UM982eb V1.0 outline 71.08 x 45.47 mm', 0, -CY+1.2, 'F.Fab', 1.0, 0.14))
    # holes
    for ref,(x,y) in holes.items():
        rx,ry = rel((x,y))
        d = 3.4 if ref in outer else 2.5
        parts.append(npth(rx,ry,d))
        parts.append(fp_text(ref, rx, ry-(d/2+0.9), 'F.SilkS', 0.75, 0.12))
        parts.append(fp_text(f'{ref} {x:.2f},{y:.2f} d{d:.1f}', rx, ry+(d/2+0.9), 'F.Fab', 0.55, 0.1))
    if standin:
        # U1 module outline (21x16) centred at board coords (33.12,22.73)
        ux,uy = rel((33.12,22.73))
        parts.append(rect(ux-10.5, uy-8.0, ux+10.5, uy+8.0, 'F.Fab', 0.15))
        parts.append(fp_text('U1 UM982', ux, uy-0.7, 'F.Fab', 0.9, 0.12))
        # J6 header footprint region (pads cols 67.0 & 69.0, rows 9.7..35.7)
        jx1,jy1 = rel((66.0,9.2)); jx2,jy2 = rel((70.0,36.2))
        parts.append(rect(jx1,jy1,jx2,jy2,'F.Fab',0.15))
        parts.append(fp_text('J6 2x14 2mm', (jx1+jx2)/2, (jy1+jy2)/2, 'F.Fab', 0.7, 0.1))
        # MMCX J5/J7 reference circles
        for nm,p in [('J5',(4.33,13.48)),('J7',(4.33,30.48))]:
            mx,my = rel(p)
            parts.append(f'  (fp_circle (center {f(mx)} {f(my)}) (end {f(mx+2.2)} {f(my)}) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab") (uuid "{U()}"))')
            parts.append(fp_text(nm, mx, my-2.8, 'F.Fab', 0.6, 0.1))
        parts.append(fp_text('Carrier stand-in: eval-board keepout + all 8 mounting holes (inner X5-X8 photo-estimated)', 0, CY-1.3, 'F.Fab', 0.62, 0.1))
    parts.append(')')
    open(os.path.join(OUT, name+'.kicad_mod'),'w',encoding='utf-8').write('\n'.join(parts))
    print('wrote', name)

build('UM982EB_Holes_Outer4', 'UM982eb carrier mounting-hole pattern: 4 outer corner holes X1-X4, NPTH 3.4 mm drill (M3 clearance). Origin = eval-board centre. Official drawing positions.', outer)
build('UM982EB_Holes_Inner4', 'UM982eb carrier mounting-hole pattern: 4 inner holes X5-X8, NPTH 2.5 mm drill. Origin = eval-board centre. Positions PHOTO-ESTIMATED - verify on real board.', inner)
build('UM982EB_Holes_All8', 'UM982eb carrier mounting-hole pattern: all 8 holes (outer X1-X4 3.4 mm, inner X5-X8 2.5 mm), NPTH. Origin = eval-board centre. Inner 4 positions photo-estimated.', {**outer, **inner})
build('UM982EB_Carrier_StandIn', 'UM982eb carrier reference/keepout: eval-board outline 71.08x45.47 mm R2.54, all 8 NPTH mounting holes, U1/J6/J5/J7 locations. Origin = eval-board centre. Use as mechanical stand-in on carrier PCB.', {**outer, **inner}, standin=True)
