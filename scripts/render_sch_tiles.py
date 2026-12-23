import pymupdf
d = pymupdf.open('um982eb_manual_r1_2.pdf')
tiles23 = {
 's1_interface': (70,105,360,265),
 's1_ub482_x5': (350,120,560,265),
 's1_leds': (615,112,820,262),
 's1_powerfilter': (100,285,340,372),
 's1_ldo': (340,288,565,378),
 's1_j1j2': (615,278,700,345),
 's1_vbckp': (100,390,330,445),
 's1_dcdc': (330,388,620,470),
 's1_hole': (655,420,800,465),
}
tiles24 = {
 's2_ant1bias': (100,112,360,170),
 's2_ant2bias': (100,168,360,228),
 's2_ant1feed': (365,112,640,170),
 's2_ant2feed': (365,168,640,228),
 's2_debug': (650,125,830,310),
 's2_um982_left_top': (100,238,330,355),
 's2_um982_left_bot': (100,350,330,470),
 's2_um982_center': (230,232,480,470),
 's2_um982_right_top': (460,238,640,355),
 's2_um982_right_bot': (460,350,640,470),
 's2_u1b': (600,325,720,455),
}
for pno, tiles in [(22,tiles23),(23,tiles24)]:
    p = d.load_page(pno)
    for name, box in tiles.items():
        pix = p.get_pixmap(dpi=400, clip=pymupdf.Rect(*box))
        pix.save(name+'.png')
        print(name, pix.width, pix.height)
