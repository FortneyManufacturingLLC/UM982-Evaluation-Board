import os, uuid
LIB=r'C:\dev\um982eb-kicad\um982eb.pretty'
U=lambda: str(uuid.uuid4())
# custom centered 1x02 2.54mm header, pins along X
txt=f'''(footprint "HDR_1x02_P2.54"
  (version 20241229)
  (generator "um982eb_gen")
  (generator_version "9.0")
  (layer "F.Cu")
  (descr "1x2 pin header 2.54mm, centred, pins along X")
  (tags "header debug")
  (property "Reference" "REF**" (at 0 -2.6 0) (unlocked yes) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (property "Value" "VAL**" (at 0 2.6 0) (unlocked yes) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (attr through_hole)
  (fp_line (start -2.0 -1.0) (end 2.0 -1.0) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{U()}"))
  (fp_line (start -2.0 1.0) (end 2.0 1.0) (stroke (width 0.12) (type solid)) (layer "F.SilkS") (uuid "{U()}"))
  (fp_line (start -2.7 -1.5) (end 2.7 -1.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd") (uuid "{U()}"))
  (fp_line (start 2.7 -1.5) (end 2.7 1.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd") (uuid "{U()}"))
  (fp_line (start 2.7 1.5) (end -2.7 1.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd") (uuid "{U()}"))
  (fp_line (start -2.7 1.5) (end -2.7 -1.5) (stroke (width 0.05) (type solid)) (layer "F.CrtYd") (uuid "{U()}"))
  (pad "1" thru_hole rect (at -1.27 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (uuid "{U()}"))
  (pad "2" thru_hole circle (at 1.27 0) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (uuid "{U()}"))
)
'''
open(os.path.join(LIB,'HDR_1x02_P2.54.kicad_mod'),'w',encoding='utf-8').write(txt)
print('custom HDR_1x02 written')
