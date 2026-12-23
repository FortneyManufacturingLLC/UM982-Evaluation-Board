import os, sys, json, math
sys.path.insert(0, r'C:\Users\killo\AppData\Local\Temp\opencode')
import pcbnew
import design

OUT = r'C:\dev\um982eb-kicad'
LIB = os.path.join(OUT, 'um982eb.pretty')
W, H = 71.08, 45.47
R = 2.54

board = pcbnew.BOARD()
board.SetCopperLayerCount(4)
# nets
netinfo = {}
allnets = set()
for ref,c in design.COMPS.items():
    for p,n in c['pins'].items():
        if n: allnets.add(n)
for n in sorted(allnets):
    ni = pcbnew.NETINFO_ITEM(board, n)
    board.Add(ni); netinfo[n] = ni

def mm(v): return pcbnew.VECTOR2I(pcbnew.FromMM(v[0]), pcbnew.FromMM(v[1]))
def add_line(p1,p2,layer=pcbnew.Edge_Cuts,w=0.1):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(mm(p1)); s.SetEnd(mm(p2)); s.SetLayer(layer); s.SetWidth(pcbnew.FromMM(w))
    board.Add(s)

# rounded rectangle edge cuts (arc approximated by segments, 16 per corner)
def arc_pts(cx,cy,a0,a1,n=12):
    return [(cx+R*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+R*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
pts = []
pts += arc_pts(W-R,R,-90,0)                  # top-right corner, ends at (W,R)
pts += arc_pts(W-R,H-R,0,90)                 # bottom-right corner, starts at (W,H-R)
pts += arc_pts(R,H-R,90,180)                 # bottom-left corner, starts at (R,H)
pts += arc_pts(R,R,180,270)                  # top-left corner, starts at (0,R)
pts.append(pts[0])                           # close loop
# remove consecutive duplicates (defensive)
clean = [pts[0]]
for p in pts[1:]:
    if abs(p[0]-clean[-1][0]) > 1e-6 or abs(p[1]-clean[-1][1]) > 1e-6:
        clean.append(p)
if abs(clean[0][0]-clean[-1][0]) < 1e-6 and abs(clean[0][1]-clean[-1][1]) < 1e-6:
    clean.pop()
for i in range(len(clean)):
    add_line(clean[i], clean[(i+1)%len(clean)])

# text on Fab
t = pcbnew.PCB_TEXT(board)
t.SetText('UM982eb V1.0 reconstruction (photo/drawing-derived placement)')
t.SetPosition(mm((8, H+2.0))); t.SetLayer(pcbnew.F_Fab); t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.2),pcbnew.FromMM(1.2))); t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
board.Add(t)

# placements
bottom = json.load(open(r'C:\Users\killo\AppData\Local\Temp\opencode\placements_bottom.json'))
top_pl = {
 'U1': (33.12, 22.73, 0),
 'J1': (62.00, 4.99, 0), 'J2': (62.00, 40.51, 0),
}
led_y = [11.20,12.98,14.75,16.53,18.30,20.09,21.86,23.64,25.41,27.19,28.97,30.75,32.52,34.29]
for i in range(14):
    top_pl['D%d'%(i+1)] = (60.97, led_y[i], 0)
for ref,(x,y) in {'X1':(3.32,5.61),'X2':(67.79,5.61),'X3':(3.32,39.88),'X4':(67.79,39.88)}.items():
    top_pl[ref] = (x,y,0)

def place_fp(ref, fpname, value, x, y, rot, side, pins=None, dnp=False):
    fp = pcbnew.FootprintLoad(LIB, fpname)
    if fp is None:
        raise RuntimeError('cannot load '+fpname)
    fp.SetReference(ref); fp.SetValue(value)
    try:
        fp.Value().SetVisible(False)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.7), pcbnew.FromMM(0.7)))
        fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
    except Exception as e:
        print('text style err', e)
    try:
        fp.SetFPID(pcbnew.LIB_ID('um982eb', fpname))
    except Exception as e:
        print('fpid err', e)
    board.Add(fp)
    fp.SetPosition(mm((x,y)))
    fp.SetOrientationDegrees(rot)
    if side == 'B':
        fp.Flip(fp.GetPosition(), False)
    if dnp:
        try: fp.SetDNP(True)
        except Exception: pass
    if pins is not None:
        for pad in fp.Pads():
            num = pad.GetNumber()
            net = pins.get(num)
            if net is None and fpname == 'UM982_LGA48' and num.startswith('Y'):
                net = 'GND'
            if net and net in netinfo:
                pad.SetNet(netinfo[net])
    return fp

nplaced = 0
for ref,(x,y,rot) in top_pl.items():
    c = design.COMPS[ref]
    place_fp(ref, c['fp'], c['value'], x, y, rot, 'F', c['pins'], c['dnp']); nplaced += 1
for ref,p in bottom.items():
    c = design.COMPS[ref]
    place_fp(ref, c['fp'], c['value'], p['x'], p['y'], p['rot'], 'B', c['pins'], c['dnp']); nplaced += 1
# inner holes X5..X8 (socket mounting holes, GND)
inner = {'X5':(10.20,4.70),'X6':(56.10,4.70),'X7':(10.20,40.40),'X8':(56.10,40.40)}
for ref,(x,y) in inner.items():
    fp = place_fp(ref, 'MH_INNER_2.5', 'MH inner', x, y, 0, 'F', {'1':'GND'}, False); nplaced += 1

print('placed footprints', nplaced)
# set page? 
pcbnew.SaveBoard(os.path.join(OUT,'um982eb.kicad_pcb'), board)
print('saved board')
