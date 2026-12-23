import os
for fn,model in [('UM982_LGA48','${KIPRJMOD}/3d/UM982.step'),('FC_NFM21P','${KIPRJMOD}/3d/NFM21P.step')]:
    p=os.path.join(r'C:\dev\um982eb-kicad\um982eb.pretty', fn+'.kicad_mod')
    s=open(p,encoding='utf-8').read()
    if '(model ' not in s:
        idx=s.rfind(')')
        add=f'\n  (model "{model}"\n    (offset (xyz 0 0 0))\n    (scale (xyz 1 1 1))\n    (rotate (xyz 0 0 0))\n  )\n'
        s=s[:idx]+add+s[idx:]
        open(p,'w',encoding='utf-8').write(s)
        print('model added to',fn)
    else:
        print('model already in',fn)
