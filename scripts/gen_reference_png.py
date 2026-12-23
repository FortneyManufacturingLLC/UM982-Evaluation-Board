from PIL import Image, ImageDraw, ImageFont
import math, os
OUT = r'C:\dev\um982-evaluation-board\images'
os.makedirs(OUT, exist_ok=True)
W,H = 71.08,45.47
S = 17.0
MX,MY = 240, 190
IW,IH = int(W*S+2*MX), int(H*S+2*MY+120)
im = Image.new('RGB',(IW,IH),(12,22,34))
d = ImageDraw.Draw(im)
def font(sz, bold=False):
    try: return ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf', sz)
    except: return ImageFont.load_default()
F_T = font(42, True); F_ST = font(22); F_L = font(18, True); F_S = font(15); F_XS = font(13)
def P(x,y): return (MX+x*S, MY+y*S)
# grid
for gx in range(0,72,5):
    d.line([P(gx,0),P(gx,H)], fill=(22,38,56), width=1)
    d.text((P(gx,0)[0]+2, MY-24), str(gx), fill=(90,130,160), font=F_XS)
for gy in range(0,46,5):
    d.line([P(0,gy),P(W,gy)], fill=(22,38,56), width=1)
    d.text((MX-34, P(0,gy)[1]-8), str(gy), fill=(90,130,160), font=F_XS)
# board outline rounded rect
R=2.54
coat=(120,230,255)
def arc(cx,cy,a0,a1):
    pts=[(cx+R*math.cos(math.radians(a0+(a1-a0)*i/20)), cy+R*math.sin(math.radians(a0+(a1-a0)*i/20))) for i in range(21)]
    return [(P(x,y)) for x,y in pts]
pts=[]
pts+=arc(W-R,R,-90,0)+arc(W-R,H-R,0,90)+arc(R,H-R,90,180)+arc(R,R,180,270)
pts.append(pts[0])
d.line(pts, fill=coat, width=3)
# module outline
u1=(22.62,14.73,43.62,30.73)
d.rectangle([P(u1[0],u1[1]),P(u1[2],u1[3])], outline=(120,230,255), width=2)
d.text((P(33.1,21.0)[0]-95, P(33.1,22.0)[1]), 'U1  UM982', fill=(200,245,255), font=F_L)
d.text((P(33.1,24.2)[0]-115, P(33.1,24.2)[1]), '21.0 × 16.0 mm', fill=(120,180,210), font=F_S)
# outer holes
outer={'X1':(3.32,5.61),'X2':(67.79,5.61),'X3':(3.32,39.88),'X4':(67.79,39.88)}
inner={'X5':(10.20,4.70),'X6':(56.10,4.70),'X7':(10.20,40.40),'X8':(56.10,40.40)}
def hole(x,y,dia,col,pad=None):
    cx,cy=P(x,y)
    if pad:
        r=pad*S/2; d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=col, width=2)
    r=dia*S/2
    d.ellipse([cx-r,cy-r,cx+r,cy+r], fill=(12,22,34), outline=col, width=3)
for k,(x,y) in outer.items():
    hole(x,y,3.4,(255,205,90),5.5)
    d.text((P(x+3.6,y-1.2)[0],P(x+3.6,y-1.2)[1]), f'{k} ({x:.1f}, {y:.1f})', fill=(255,220,140), font=F_S)
for k,(x,y) in inner.items():
    hole(x,y,2.5,(120,200,255),4.0)
    ly = y-2.8 if y < 20 else y+2.0
    d.text((P(x-5.0,ly)[0],P(x-5.0,ly)[1]), f'{k} ({x:.1f}, {y:.1f})', fill=(160,220,255), font=F_XS)
# J6 header pads
for i in range(14):
    y=9.7+2.0*i
    for x in (67.0,69.0):
        cx,cy=P(x,y); r=0.55*S
        d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=(255,205,90), width=2)
d.text((P(61.2,37.2)[0],P(61.2,37.2)[1]), 'J6 2×14 2.0 mm', fill=(255,220,140), font=F_S)
# MMCX J5/J7
for k,(x,y) in {'J5':(4.33,13.48),'J7':(4.33,30.48)}.items():
    for dx,dy in [(0,0),(-1.27,-1.27),(1.27,-1.27),(-1.27,1.27),(1.27,1.27)]:
        cx,cy=P(x+dx,y+dy); r=0.55*S
        d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=(160,230,180), width=2)
    d.text((P(x+2.3,y-1.5)[0],P(x+2.3,y-1.5)[1]), k, fill=(160,230,180), font=F_S)
# overall dimensions
y_dim = MY-42
d.line([P(0,0),P(0,-2.0)], fill=(160,190,210), width=1); d.line([P(W,0),P(W,-2.0)], fill=(160,190,210), width=1)
d.line([(MX,y_dim),(MX+W*S,y_dim)], fill=(160,190,210), width=2)
d.text(((MX+MX+W*S)/2-60, y_dim-30), '71.08 mm', fill=(220,235,245), font=F_ST)
x_dim = MX+W*S+55
d.line([P(W,0),P(W+2.0,0)], fill=(160,190,210), width=1); d.line([P(W,H),P(W+2.0,H)], fill=(160,190,210), width=1)
d.line([(x_dim,MY),(x_dim,MY+H*S)], fill=(160,190,210), width=2)
d.text((x_dim+8, (MY+MY+H*S)/2-14), '45.47 mm', fill=(220,235,245), font=F_ST)
# titles
d.text((MX, 42), 'UM982eb — carrier reference (top view)', fill=(235,245,255), font=F_T)
d.text((MX, 84), 'Exact outline: 71.08 × 45.47 mm, R2.54 corners  •  origin = top-left, coordinates in mm  •  X1–X4 exact from official drawing  •  X5–X8 photo-estimated', fill=(140,185,210), font=F_S)
# footer
d.text((MX, MY+H*S+40), 'gold: outer holes X1–X4  Ø3.4 drill / Ø5.5 pad  •  blue: inner holes X5–X8  Ø2.5 drill / Ø4.0 pad (estimated)', fill=(170,205,225), font=F_S)
d.text((MX, MY+H*S+70), 'Reconstructed from Unicore UM982eb User Manual R1.2  •  verify hole diameters and J6 orientation on the physical board before fabrication', fill=(110,150,175), font=F_S)
im.save(os.path.join(OUT,'carrier_reference.png'))
print('saved reference', im.size)
