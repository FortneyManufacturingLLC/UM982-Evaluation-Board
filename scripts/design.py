# Reconstructed UM982eb design data (from Unicore UM982eb User Manual R1.2, Appendix schematics & assembly drawings)
import json

COMPS = {}
def add(ref, value, fp, pins, dnp=False, desc='', kind='chip2'):
    assert ref not in COMPS, ref
    COMPS[ref] = dict(ref=ref, value=value, fp=fp, pins=pins, dnp=dnp, desc=desc, kind=kind)

def R(ref, val, n1, n2, fp=None, dnp=False):
    fp = fp or ('R_0805' if ref in ('R27','R32','R33') else ('R_0603' if ref in ('R59','R74','R78') else 'R_0402'))
    add(ref, val, fp, {'1':n1, '2':n2}, dnp=dnp, desc='Resistor')
def C(ref, val, n1, n2, dnp=False):
    fp = 'C_0603'
    add(ref, val, fp, {'1':n1, '2':n2}, dnp=dnp, desc='Capacitor')
def L(ref, val, n1, n2):
    fp = 'L_0603' if val in ('68nH',) else 'L_1206'
    add(ref, val, fp, {'1':n1, '2':n2}, desc='Inductor')
def D(ref, val, n1, n2, fp=None, dnp=False, desc='Diode'):
    # pin1 = anode / pin1 as drawn left; pin2 = cathode / right
    add(ref, val, fp or 'D_SOD123FL', {'1':n1, '2':n2}, dnp=dnp, desc=desc)

# ---------------- Interface ----------------
J6pins = {
 1:'SPIS_MOSI', 2:'SPIS_CSN', 3:'SPIS_CLK', 4:'SPIS_SDRY', 5:'LNA_PWR', 6:'VIN', 7:'SPIS_MISO',
 8:'RXD3', 9:'RSTN', 10:'RSV#12', 11:'EVENT', 12:'RSV#29', 13:'TXD3', 14:'GND',
 15:'TXD1', 16:'RXD1', 17:'GND', 18:'TXD2', 19:'RXD2', 20:'GND', 21:'PVT_STAT', 22:'GND',
 23:'PPS1_R', 24:'RSV#31_R', 25:'RTK_R', 26:'ERR_R', 27:'SDA1_R', 28:'SCL1_R'}
add('J6','CH71283V100','HDR_2x14_P2.0', {str(k):v for k,v in J6pins.items()}, desc='28-pin dual-row 2.0mm external interface connector', kind='J6')
R('R9','0','RSV#31','RSV#31_R')
R('R57','NC','ERR_STAT','ERR_R', dnp=True)
R('R85','NC','SCL','SCL1_R', dnp=True)
R('R72','0','PPS1_R','PPS')
R('R53','NC','RTK_R','RTK_STAT', dnp=True)
R('R82','NC','SDA1_R','SDA', dnp=True)

# ---------------- Power filter ----------------
add('FC1','NFM21PC104R1E3D','FC_NFM21P', {'1':'VIN','2':'GND','3':'VCC'}, desc='3-terminal feedthrough capacitor 0805', kind='FC1')
add('D20','SMF5.0A','D_SOD123FL', {'1':'GND','2':'VIN'}, desc='TVS diode on VIN', kind='tvs')
C('C10','10uF','VCC','GND'); C('C14','100nF','VCC','GND'); C('C18','100pF','VCC','GND')

# ---------------- LDO 3.3V ----------------
R('R32','0','VCC','LDO_IN')
C('C19','10uF','LDO_IN','GND'); C('C15','10uF','LDO_IN','GND')
add('U3','TPS7A8101DRB','SON8_3x3', {'7':'LDO_IN','8':'LDO_IN','5':'LDO_EN','6':'LDO_NR','1':'3.3V','2':'3.3V','3':'LDO_FB','4':'GND','9':'GND'}, desc='3.3V LDO, 1A', kind='U3')
R('R11','16K','VCC','LDO_EN'); R('R10','NC','GND','LDO_EN', dnp=True)
C('C6','100nF','LDO_NR','GND')
R('R23','16K','LDO_FB','3.3V'); R('R22','5.1k','LDO_FB','GND'); C('C12','NC','LDO_FB','3.3V', dnp=True)
C('C20','10uF','3.3V','GND'); C('C16','100nF','3.3V','GND')
R('R33','NC','VCC','3.3V', dnp=True)

# ---------------- DC/DC 5V boost ----------------
R('R59','0','VCC','DCDC_IN')
C('C29','10uF','DCDC_IN','GND'); C('C26','10uF','DCDC_IN','GND')
add('U4','LT3467AIDDB','DFN8_3x2', {'6':'DCDC_IN','8':'DCDC_IN','3':'DCDC_SW','4':'DCDC_SW','2':'GND','5':'GND','9':'GND','7':'DCDC_SS','1':'DCDC_FB'}, desc='Step-up DC/DC converter (5V for antenna LNA)', kind='U4')
L('L3','2.2uH','DCDC_IN','DCDC_SW')
add('D61','MBR120LSFT1G','D_SOD123FL', {'1':'DCDC_SW','2':'LNA_PWR'}, desc='Schottky rectifier', kind='tvs')
C('C30','10uF','LNA_PWR','GND'); C('C27','10uF','LNA_PWR','GND')
C('C31','100nF','DCDC_SS','GND')
R('R71','16K','DCDC_FB','LNA_PWR'); R('R73','5.1k','DCDC_FB','GND'); C('C28','NC','DCDC_FB','LNA_PWR', dnp=True)
R('R74','0','LNA_PWR','5V'); R('R78','NC','LNA_PWR','5V', dnp=True)

# ---------------- Backup supply ----------------
add('BT1','MS621T-FL11E','BT_MS621T', {'1':'VBAT','2':'GND'}, desc='Rechargeable lithium coin cell MS621T', kind='BT1')
D('D64','D (charging diode)','3.3V','VBAT_CHG', fp='D_SOD323')
R('R86','1k','VBAT_CHG','VBAT'); R('R87','0','VBAT','V_BCKP')
add('TP10','TP','TP_1P7', {'1':'V_BCKP'}, desc='Test point V_BCKP', kind='TP')

# ---------------- LEDs ----------------
led_defs = [
 ('D1','19-21SURC/S530-A2/TR8','FLAGB2','R12','red : Ant2 short/FLAGB2'),
 ('D2','19-21SURC/S530-A2/TR8','RSTN','R24','red : Reset'),
 ('D3','19-21SYGC/S530-E2/TR8','TXD3','R25','green : UART TXD3'),
 ('D4','19-21SYGC/S530-E2/TR8','RXD3','R26','green : UART RXD3'),
 ('D5','19-21SYGC/S530-E2/TR8','TXD2','R30','green : UART TXD2'),
 ('D6','19-21SYGC/S530-E2/TR8','RXD2','R36','green : UART RXD2'),
 ('D7','19-21SYGC/S530-E2/TR8','TXD1','R38','green : UART TXD1'),
 ('D8','19-21SYGC/S530-E2/TR8','RXD1','R41','green : UART RXD1'),
 ('D9','19-21SYGC/S530-E2/TR8','PVT_STAT','R43','green : PVT'),
 ('D10','19-21SYGC/S530-E2/TR8','RTK_STAT','R46','green : RTK'),
 ('D11','19-21SURC/S530-A2/TR8','ERR_STAT','R50','red : ERR'),
 ('D14','19-21SURC/S530-A2/TR8','FLAGB1','R61','red : Ant1 short/FLAGB1'),
]
for dref,pn,sig,rref,desc in led_defs:
    k = 'LEDK_'+dref
    add(dref, pn, 'LED_0603', {'1':sig, '2':k}, desc='LED '+desc, kind='LED')
    R(rref,'1k',k,'3.3V')
# power LEDs D12 (3.3V) & D13 (5V), anodes at supply, cathodes via resistor to GND
add('D12','19-21SYGC/S530-E2/TR8','LED_0603', {'1':'3.3V','2':'LEDK_D12'}, desc='LED green : 3.3V power', kind='LED')
R('R58','1k','LEDK_D12','GND')
add('D13','19-21SYGC/S530-E2/TR8','LED_0603', {'1':'5V','2':'LEDK_D13'}, desc='LED green : 5V power', kind='LED')
R('R60','1k','LEDK_D13','GND')

# ---------------- PPS MMCX (NC) ----------------
add('J2','MMCX (NC)','MMCX', {'1':'PPS','2':'GND'}, dnp=True, desc='MMCX connector for PPS (not populated)', kind='J2')
add('J1','MMCX (NC)','MMCX', {'1':'RSV#31','2':'GND'}, dnp=True, desc='MMCX connector for RSV#31 (not populated)', kind='J2')

# ---------------- Debug ----------------
R('R5','5.1k','3.3V','BIF#25'); R('R4','5.1k','3.3V','BIF#26')
add('TP4','TP','TP_1P7', {'1':'BIF#25'}, kind='TP'); add('TP3','TP','TP_1P7', {'1':'GND'}, kind='TP')
add('TP2','TP','TP_1P7', {'1':'BIF#26'}, kind='TP'); add('TP1','TP','TP_1P7', {'1':'VCCIN'}, kind='TP')
R('R83','5.1k','3.3V','SDA'); R('R81','5.1k','3.3V','SCL')
R('R84','100','TP9','3.3V')
add('TP9','TP','TP_1P7', {'1':'TP9'}, kind='TP'); add('TP8','TP','TP_1P7', {'1':'SDA'}, kind='TP')
add('TP7','TP','TP_1P7', {'1':'GND'}, kind='TP'); add('TP6','TP','TP_1P7', {'1':'SCL'}, kind='TP')
add('TP5','TP','TP_1P7', {'1':'RSV#12'}, kind='TP')
for j in ('J3','J4','J8','J9'):
    add(j,'NC','HDR_1x02_P2.54', {'1':None,'2':None}, dnp=True, desc='Debug port (2-pin, not populated)', kind='HDR2')

# ---------------- Ant1 bias ----------------
add('U5','FPF2004','SOT23_5', {'5':'ANT1_VIN','2':'GND','4':'ANT1_ON','1':'ANT1_VOUT','3':'FLAGB1'}, desc='Load switch / antenna short protection (100mA)', kind='U2')
R('R88','0','5V','ANT1_VIN'); C('C36','10uF','ANT1_VIN','GND'); C('C35','100nF','ANT1_VIN','GND')
R('R75','5.1k','3.3V','ANT1_ON'); R('R80','NC','GND','ANT1_ON', dnp=True)
C('C34','100nF','ANT1_VOUT','GND')
R('R77','0','ANT1_VOUT','ANT1_BIAS'); R('R79','NC','5V','ANT1_BIAS', dnp=True)
R('R76','5.1k','FLAGB1','3.3V')

# ---------------- Ant2 bias ----------------
add('U2','FPF2004','SOT23_5', {'5':'ANT2_VIN','2':'GND','4':'ANT2_ON','1':'ANT2_VOUT','3':'FLAGB2'}, desc='Load switch / antenna short protection (100mA)', kind='U2')
R('R7','0','5V','ANT2_VIN'); C('C5','10uF','ANT2_VIN','GND'); C('C2','100nF','ANT2_VIN','GND')
R('R1','5.1k','3.3V','ANT2_ON'); R('R3','NC','GND','ANT2_ON', dnp=True)
C('C1','100nF','ANT2_VOUT','GND')
R('R6','0','ANT2_VOUT','ANT2_BIAS'); R('R8','NC','5V','ANT2_BIAS', dnp=True)
R('R2','5.1k','FLAGB2','3.3V')

# ---------------- Ant1 feed ----------------
add('D62','MBR120LSFT1G','D_SOD123FL', {'1':'ANT1_BIAS','2':'ANT1_BIAS1'}, desc='Schottky anti-reverse diode Ant1', kind='tvs')
add('D63','SMF5.0A','D_SOD123FL', {'1':'GND','2':'ANT1_BIAS1'}, desc='TVS Ant1', kind='tvs')
C('C32','100nF','ANT1_BIAS1','GND'); C('C33','100pF','ANT1_BIAS1','GND')
L('L5','22uH','ANT1_BIAS1','ANT1_BIAS2'); L('L4','68nH','ANT1_BIAS2','ANT1_IN1')
add('D59','PESD5V0F1BL','D_ESD', {'1':'GND','2':'ANT1_IN1'}, desc='ESD diode Ant1 RF', kind='tvs')
C('C25','100pF','ANT1_IN1','ANT1_IN')
add('J7','MMCX','MMCX', {'1':'ANT1_IN1','2':'GND'}, desc='MMCX antenna connector Ant1', kind='J2')

# ---------------- Ant2 feed ----------------
add('D16','MBR120LSFT1G','D_SOD123FL', {'1':'ANT2_BIAS','2':'ANT2_BIAS1'}, desc='Schottky anti-reverse diode Ant2', kind='tvs')
add('D15','SMF5.0A','D_SOD123FL', {'1':'GND','2':'ANT2_BIAS1'}, desc='TVS Ant2', kind='tvs')
C('C3','100nF','ANT2_BIAS1','GND'); C('C4','100pF','ANT2_BIAS1','GND')
L('L1','22uH','ANT2_BIAS1','ANT2_BIAS2'); L('L2','68nH','ANT2_BIAS2','ANT2_IN1')
add('D19','PESD5V0F1BL','D_ESD', {'1':'GND','2':'ANT2_IN1'}, desc='ESD diode Ant2 RF', kind='tvs')
C('C11','100pF','ANT2_IN1','ANT2_IN')
add('J5','MMCX','MMCX', {'1':'ANT2_IN1','2':'GND'}, desc='MMCX antenna connector Ant2', kind='J2')

# ---------------- UM982 ----------------
u1pins = {
 '1':'GND','2':'ANT1_IN','3':'GND','4':'GND','5':'PIN05','6':'PIN06','7':'PIN07','8':'PIN08','9':'PIN09',
 '10':'PIN10','11':'PIN11','12':'PIN12','13':'PIN13','14':'PIN14','15':'PIN15','16':'PIN16','17':'PIN17',
 '18':'PIN18','19':'PIN19','20':'PIN20','21':'PIN21','22':'PIN22','23':'VCCIN','24':'VCCIN','25':'PIN25',
 '26':'PIN26','27':'PIN27','28':'PIN28','29':'PIN29','30':'PIN30','31':'PIN31','32':'PIN32','33':'PIN33',
 '34':'GND','35':'GND','36':'ANT2_IN','37':'GND','38':'PIN38','39':'PIN39','40':'PIN40','41':'GND',
 '42':'PIN42','43':'GND','44':'PIN44','45':'GND','46':'PIN46','47':'PIN47','48':'PIN48'}
add('U1','UM982','UM982_LGA48', u1pins, desc='Unicore UM982 GNSS positioning & heading module', kind='U1')

def esd(ref, net, dnp=False):
    add(ref,'ESD diode','D_ESD', {'1':'GND','2':net}, dnp=dnp, desc='ESD protection diode on '+net, kind='tvs')
# left/lower side ESD
for ref, net in [('D60','ANT1_IN'),('D54','PIN05'),('D53','PIN06'),('D52','PIN07'),('D51','PIN08'),('D50','PIN09'),
                 ('D49','PIN10'),('D48','PIN11'),('D47','PIN12'),('D46','PIN13'),('D57','PIN14'),('D55','PIN15'),
                 ('D43','PIN16'),('D42','PIN17'),('D40','PIN18'),('D39','PIN19'),('D37','PIN20'),('D36','PIN21'),('D34','PIN22')]:
    esd(ref, net, dnp=(ref=='D60'))
for ref, net in [('D41','PIN44'),('D44','PIN46'),('D56','PIN47'),('D58','PIN48'),
                 ('D32','PIN33'),('D31','PIN32'),('D30','PIN31'),('D29','PIN30'),('D28','PIN29'),('D27','PIN28'),
                 ('D26','PIN27'),('D25','PIN26'),('D24','PIN25'),('D38','PIN42'),('D35','PIN40'),('D23','PIN39'),('D21','PIN38'),('D18','ANT2_IN')]:
    esd(ref, net, dnp=(ref=='D18'))
esd('D22','VCCIN')
add('D17','SMF5.0A','D_SOD123FL', {'1':'GND','2':'VCCIN'}, desc='TVS on VCCIN', kind='tvs')

# series resistors around UM982
Rser = [
 ('R70','0','PIN05','V_BCKP'),('R69','0','PIN06','SPIS_CSN'),('R68','0','PIN07','SPIS_MOSI'),('R67','0','PIN08','SPIS_CLK'),
 ('R66','0','PIN09','SPIS_MISO'),('R65','NC','PIN10','SPIS_SDRY',True),('R64','NC','PIN11','GND',True),('R63','33','PIN12','RSV#12'),
 ('R62','NC','PIN13','GND',True),('R55','0','PIN14','ERR_STAT'),('R51','0','PIN15','PVT_STAT'),('R48','0','PIN16','RTK_STAT'),
 ('R47','0','PIN17','RXD1'),('R44','0','PIN18','TXD1'),('R42','0','PIN19','RXD2'),('R39','0','PIN20','TXD2'),
 ('R37','33','PIN21','SCL'),('R35','33','PIN22','SDA'),('R13','33','PIN25','BIF#25'),('R14','33','PIN26','BIF#26'),
 ('R15','0','PIN27','TXD3'),('R16','0','PIN28','RXD3'),('R17','0','PIN29','RSV#29'),('R18','0','PIN30','PPS'),
 ('R19','0','PIN31','RSV#31'),('R20','0','PIN32','EVENT'),('R21','0','PIN33','RSTN'),('R28','NC','PIN38','GND',True),
 ('R31','NC','PIN39','GND',True),('R34','NC','PIN40','GND',True),('R40','NC','PIN42','RSV#42',True),('R45','NC','PIN44','RSV#44',True),
 ('R49','NC','PIN46','GND',True),('R52','NC','PIN47','GND',True),('R56','NC','PIN48','GND',True)]
for it in Rser:
    ref,val,n1,n2 = it[:4]; dnp = it[4] if len(it)>4 else False
    R(ref,val,n1,n2,dnp=dnp)

# RSV#42 network
R('R29','NC','RSV#42','5V',dnp=True); C('C21','NC','RSV#42','GND',dnp=True); C('C22','NC','RSV#42','GND',dnp=True)
add('D33','TVS diode (NC)','D_SOD523', {'1':'GND','2':'RSV#42'}, dnp=True, desc='TVS on RSV#42 (not populated)', kind='tvs')
# RSV#44 network
R('R54','NC','5V','RSV#44',dnp=True); C('C23','NC','RSV#44','GND',dnp=True); C('C24','NC','RSV#44','GND',dnp=True)
add('D45','TVS diode (NC)','D_SOD523', {'1':'GND','2':'RSV#44'}, dnp=True, desc='TVS on RSV#44 (not populated)', kind='tvs')
# VCCIN network
R('R27','0','VCCIN','3.3V'); C('C17','100pF','VCCIN','GND'); C('C13','100nF','VCCIN','GND')
C('C7','10uF','VCCIN','GND'); C('C9','10uF','VCCIN','GND'); C('C8','10uF','VCCIN','GND')

# ---------------- Mounting holes (Hole block) ----------------
for i,xref in enumerate(['X1','X2','X3','X4']):
    add(xref,'MountingHole','MH_PLATED_3.4', {'1':'GND'}, desc='Corner mounting hole (plated, to GND)', kind='MH')

if __name__ == '__main__':
    print('components', len(COMPS))
    # sanity: pins/nets
    from collections import defaultdict
    netpins = defaultdict(list)
    for ref,c in COMPS.items():
        for p,n in c['pins'].items():
            netpins[n].append(f'{ref}.{p}')
    print('nets', len(netpins))
    for n,ps in sorted(netpins.items()):
        if len(ps)==1: print('  single-node net:', n, ps)
    # ref list check
    missing=[]
    for pre,rng in [('R',range(1,89)),('C',range(1,37)),('D',list(range(1,21))+list(range(21,65))),('L',range(1,6)),('TP',range(1,11))]:
        for i in rng:
            if f'{pre}{i}' not in COMPS: missing.append(f'{pre}{i}')
    print('missing refs:', missing)
