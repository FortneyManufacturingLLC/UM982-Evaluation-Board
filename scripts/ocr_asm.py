import pymupdf, re, json
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

d = pymupdf.open('um982eb_manual_r1_2.pdf')
ocr = RapidOCR()
DPI = 600
specs = {
 'top': (24, (100,128,495,385), (109.7,136.1,5.2825,5.2825, False)),
 'bottom': (25, (95,160,500,430), (106.6,174.3,382.5,242.6, True)),
}
outall = {}
for name,(pno, clip, cal) in specs.items():
    p = d.load_page(pno)
    pix = p.get_pixmap(dpi=DPI, clip=pymupdf.Rect(*clip))
    fn = f'ocr_{name}.png'
    pix.save(fn)
    res, _ = ocr(fn)
    x0,y0,Wpt,Hpt,mirror = cal
    s = DPI/72.0
    print('=====', name, 'px', pix.width, pix.height, 'ocr items', 0 if res is None else len(res))
    items=[]
    for box, text, conf in res:
        xs=[pt[0]/s + clip[0] for pt in box]; ys=[pt[1]/s + clip[1] for pt in box]
        cx=sum(xs)/4; cy=sum(ys)/4
        if name=='top':
            mmx=(cx-109.7)/5.2825; mmy=(cy-136.1)/5.2825
        else:
            u=(cx-106.6)/382.5; v=(cy-174.3)/242.6
            mmx=71.08*(1-u); mmy=45.47*v
        items.append((round(mmx,1), round(mmy,1), text, round(float(conf),2)))
    items.sort(key=lambda t:(round(t[1]/2), -t[0]))
    outall[name]=items
    for it in items:
        print(f'  ({it[0]:5.1f},{it[1]:5.1f}) {it[2]}  [{it[3]}]')
json.dump(outall, open('ocr_asm_out.json','w'), indent=1)
