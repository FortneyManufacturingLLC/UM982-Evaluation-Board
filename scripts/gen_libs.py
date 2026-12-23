import os, sys
sys.path.insert(0, r'C:\Users\killo\AppData\Local\Temp\opencode')
import gen_schematic
OUT = r'C:\dev\um982eb-kicad'
txt = '(kicad_symbol_lib (version 20241229) (generator "um982eb_gen") (generator_version "9.0")\n'
txt += '\n'.join(gen_schematic.libsym_sexp(n) for n in sorted(gen_schematic.SYMS))
txt += '\n)\n'
open(os.path.join(OUT,'um982eb.kicad_sym'),'w',encoding='utf-8').write(txt)
open(os.path.join(OUT,'sym-lib-table'),'w',encoding='utf-8').write('(sym_lib_table\n  (version 7)\n  (lib (name "um982eb")(type "KiCad")(uri "${KIPRJMOD}/um982eb.kicad_sym")(options "")(descr "UM982eb reconstructed symbols"))\n)\n')
open(os.path.join(OUT,'fp-lib-table'),'w',encoding='utf-8').write('(fp_lib_table\n  (version 7)\n  (lib (name "um982eb")(type "KiCad")(uri "${KIPRJMOD}/um982eb.pretty")(options "")(descr "UM982eb reconstructed footprints"))\n)\n')
print('libs written')
