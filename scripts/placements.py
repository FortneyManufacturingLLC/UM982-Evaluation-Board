import json, math
assign = json.load(open('label_assign_bottom.json'))
assign['L1']=dict(x=12.89,y=9.29); assign['L5']=dict(x=12.89,y=35.39); assign['J9']=dict(x=17.34,y=43.06)
comps = json.load(open('comps_bottom.json'))
regs = json.load(open('regions_bottom.json'))
cands=[]
for c in comps: cands.append(dict(x=c['x'],y=c['y'],kind='pair',orient=c['orient']))
for r in regs:
    if 5 <= r['wpt'] <= 12 and 5 <= r['hpt'] <= 9 and r['area'] < 70: continue
    cands.append(dict(x=r['x'],y=r['y'],kind='box',orient=('V' if r['hpt']>r['wpt'] else 'H')))

# bottom refs from design
import design
refs = [r for r in design.COMPS if r not in ('U1','X1','X2','X3','X4') and r not in ('D1','D2','D3','D4','D5','D6','D7','D8','D9','D10','D11','D12','D13','D14','J1','J2')]
# note J1,J2 top; D12,D13 top too (LEDs)
print('bottom refs', len(refs))
missing = [r for r in refs if r not in assign]
print('missing labels:', missing)
# one-to-one greedy matching to geometry candidates
pairs = assign
taken=set()
res={}
# manual overrides
override = {
 'BT1':(53.22,23.32,0), 'J5':(4.33,13.48,0), 'J7':(4.33,30.48,0), 'J3':(23.70,2.44,0), 'J4':(17.34,2.44,0),
 'J8':(23.70,43.06,0), 'J9':(17.34,43.06,0), 'J6':(69.0,9.7,0), 'FC1':(57.01,11.20,0),
 'U2':(32.4,4.0,0), 'U3':(52.4,12.8,0), 'U4':(49.8,33.9,0), 'U5':(32.7,39.9,0),
 'D15':(18.3,7.2,90), 'D17':(43.8,8.2,0), 'D20':(64.8,14.0,90), 'D63':(19.2,36.6,90),
 'D33':(15.3,18.5,90), 'D45':(15.3,26.67,90), 'D64':(40.9,40.5,90),
 'D18':(12.3,13.9,90), 'D19':(7.8,13.9,90), 'D59':(7.8,30.2,90), 'D60':(12.3,30.2,90),
 'R80':(35.2,39.3,90),
}
# compute distance pairs for non-override refs
cand_pairs=[]
for ref in refs:
    if ref in override: continue
    a=assign[ref]
    for i,c in enumerate(cands):
        d=math.hypot(c['x']-a['x'], c['y']-a['y'])
        if d<=0.85:
            cand_pairs.append((d,ref,i))
cand_pairs.sort()
matched={}
for d,ref,i in cand_pairs:
    if ref in matched or i in taken: continue
    matched[ref]=i; taken.add(i)
print('geometry-matched', len(matched))
for ref in refs:
    if ref in override:
        x,y,rot = override[ref]
        res[ref]=dict(x=x,y=y,rot=rot,src='manual')
    elif ref in matched:
        c=cands[matched[ref]]
        rot = 90 if c['orient']=='V' else 0
        res[ref]=dict(x=c['x'],y=c['y'],rot=rot,src='geom')
    else:
        a=assign[ref]
        x,y=a['x'],a['y']
        # heuristic: labels for passives usually sit ~0.6mm left of body; for vertical column cells centered
        res[ref]=dict(x=round(x,2),y=round(y,2),rot=0,src='label')
# manual orientation/label tweaks for arrays
for k in range(9):
    res['R13' if k==0 else 'R%d'%(13+k)].update(x=round(40.73-1.27*k,3), y=11.08, rot=90, src='array')
for k in range(9):
    res['R62' if k==0 else 'R%d'%(62+k)].update(x=round(40.73-1.27*k,3), y=34.40, rot=90, src='array')
for k,ref in enumerate(['D24','D25','D26','D27','D28','D29','D30','D31','D32']):
    res[ref].update(x=round(40.73-1.27*k,3), y=17.95, rot=90, src='array')
for k,ref in enumerate(['D46','D47','D48','D49','D50','D51','D52','D53','D54']):
    res[ref].update(x=round(40.73-1.27*k,3), y=27.60, rot=90, src='array')
for k,ref in enumerate(['D22','D34','D36','D37','D39','D40','D42','D43','D55','D57']):
    res[ref].update(x=44.80, y=round(17.60+1.27*k,3), rot=0, src='array')
for ref,(x,y) in {'R28':(18.2,16.98),'R31':(18.2,18.26),'R34':(18.2,19.54),'R49':(18.2,26.70),'R52':(18.2,27.98)}.items():
    res[ref].update(x=x, y=y, rot=0, src='array')
for ref,(x,y) in {'D21':(21.4,16.40),'D23':(21.4,17.67),'D35':(21.4,18.94),'D44':(21.4,26.50),'D56':(21.4,27.77),'D58':(21.4,29.04)}.items():
    res[ref].update(x=x, y=y, rot=0, src='array')
for ref in ['D38','D41']:
    res[ref].update(rot=0)
for k,ref in enumerate(['R35','R37','R39','R42','R44','R47','R48','R51','R55']):
    res[ref].update(x=46.72, y=round(19.55+1.27*k,3), rot=0, src='array')
# print table sorted
for ref in sorted(refs, key=lambda r:(res[r]['y'], -res[r]['x'])):
    a=assign[ref]; r=res[ref]
    print(f"{ref:5s} ({r['x']:5.1f},{r['y']:5.1f}) rot={r['rot']:3d} {r['src']:5s} label=({a['x']:5.1f},{a['y']:5.1f})")
json.dump(res, open('placements_bottom.json','w'), indent=1)
# min/max bounds check
xs=[v['x'] for v in res.values()]; ys=[v['y'] for v in res.values()]
print('x range', min(xs), max(xs), 'y range', min(ys), max(ys))
