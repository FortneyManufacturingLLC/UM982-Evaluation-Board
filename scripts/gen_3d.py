import cadquery as cq, os
OUT = r'C:\dev\um982eb-kicad\3d'
os.makedirs(OUT, exist_ok=True)
# UM982 module: substrate 21 x 16 x 0.75, shield 18.4 x 13.6 x 1.85 on top
sub = cq.Workplane("XY").box(21.0, 16.0, 0.75, centered=(True, True, False))
shield = cq.Workplane("XY").box(18.4, 13.6, 1.85, centered=(True, True, False)).translate((0, 0, 0.75))
# small pin-1 marker pad (bottom-left corner) raised slightly
mark = cq.Workplane("XY").cylinder(0.08, 0.45).translate((-6.0, -6.0, 0.75))
assy = cq.Assembly().add(sub, name='substrate', color=cq.Color(0.05,0.05,0.05)).add(shield, name='shield', color=cq.Color(0.12,0.12,0.12)).add(mark, name='pin1', color=cq.Color(0.85,0.85,0.85))
assy.save(os.path.join(OUT, 'UM982.step'))
# FC1 3-terminal feedthrough capacitor body
fc = cq.Workplane("XY").box(2.0, 1.25, 0.85, centered=(True, True, False))
fc.edges("|Z").fillet(0.12)
fc.val().exportStep(os.path.join(OUT, 'NFM21P.step'))
print('models written')
