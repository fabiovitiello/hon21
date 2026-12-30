"""Genera allarme.kicad_pcb (piazzamento e reti). Uso: python3 genera_pcb.py
Le piste si aggiungono poi con Freerouting (.dsn -> .ses) tramite finisci_pcb.py."""
import json, pcbnew as p
mm=p.FromMM; V=lambda x,y:p.VECTOR2I(mm(x+50),mm(y+50))
LIB='/usr/share/kicad/footprints/'
W,H=100,90
cls=lambda n,w,c=.3,via=1.0,d=.5:dict(name=n,track_width=w,clearance=c,via_diameter=via,via_drill=d,
  bus_width=12,diff_pair_gap=.25,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,
  pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',wire_width=6)
json.dump({'board':{'design_settings':{'rule_severities':{'lib_footprint_issues':'ignore'},'rules':{'min_clearance':.25,'min_track_width':.25,'min_copper_edge_clearance':.5,'min_through_hole_diameter':.3}}},
 'meta':{'filename':'allarme.kicad_pro','version':1},
 'net_settings':{'classes':[cls('Default',.5),cls('Potenza',2.0,.4,1.6,.8),cls('Spie',1.0,.35,1.2,.6)],'meta':{'version':3},
 'netclass_patterns':[{'netclass':'Potenza','pattern':n} for n in('IN24','SW24','P24','OUT')]+[{'netclass':'Spie','pattern':n} for n in('L?','GND')]}},
 open('allarme.kicad_pro','w'),indent=1)
b=p.NewBoard('allarme.kicad_pcb'); nets={}
def net(n):
    if n not in nets: nets[n]=p.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
def add(ref,val,lib,name,x,y,rot,pins,rp=None):
    f=p.FootprintLoad(LIB+lib+'.pretty',name); f.SetReference(ref); f.SetValue(val)
    f.SetFPID(p.LIB_ID(lib,name)); b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    for a in f.Pads():
        if name=='TO-39-3': a.SetSize(p.VECTOR2I(mm(1.8),mm(1.8))); a.SetShape(p.PAD_SHAPE_CIRCLE); a.SetDrillSize(p.VECTOR2I(mm(.8),mm(.8)))
        if a.GetNumber() in pins: a.SetNet(net(pins[a.GetNumber()]))
    r=f.Reference()
    if rp: r.SetPosition(V(*rp)); r.SetTextAngleDegrees(90 if 'Vertical' in name and ref[0]=='R' else 0)
    r.SetTextSize(p.VECTOR2I(mm(1),mm(1))); r.SetTextThickness(mm(.15)); f.Value().SetVisible(False)
    return f
DO41=('Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal'); RES=('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
CP=('Capacitor_THT','CP_Radial_D8.0mm_P3.50mm'); PH='TerminalBlock_Phoenix_MKDS-1,5-%d-5.08_1x%d_P5.08mm_Horizontal'
# morsetti
J1=['IN24','GND','A1','COM','A2','COM','OUT','GND','A3','COM','A4','COM']
J2=['OUT','GND','A4','A3','A2','A1','COM','L4','L3','L2','L1','P24','SW24','IN24','GK','V12']  # da destra a sinistra
add('J1','Morsettiera 12 poli','TerminalBlock_Phoenix',PH%(12,12),22,83,0,{str(i+1):n for i,n in enumerate(J1)},(16.5,83))
add('J2','Morsettiera 16 poli','TerminalBlock_Phoenix',PH%(16,16),88.1,7,180,{str(i+1):n for i,n in enumerate(J2)},(93.5,14.2))
# alimentazione, a sinistra
add('F1','2 A ritardato','Fuse','Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open',7.5,20,270,{'1':'SW24','2':'P24'},(7.5,29))
add('D6','P6KE36A','Diode_THT','D_DO-15_P12.70mm_Horizontal',17,33,90,{'1':'P24','2':'GND'},(19.9,27))
add('R1','820 1W','Resistor_THT','R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal',24,20,270,{'1':'P24','2':'COM'},(26.5,26.3))
add('DZ1','1N4742A',*DO41,25,38,180,{'1':'COM','2':'GND'},(20,35.8))
add('C1','100uF 50V',*CP,11,49.5,0,{'1':'COM','2':'GND'},(12.7,54.6))
# quattro canali: ingressi 2n-1 (spia) e 2n (rele') dell'ULN2803A in parallelo
pins={'9':'GND','10':'P24'}
for i in range(4):
    n=str(i+1); pins[str(2*i+1)]=pins[str(2*i+2)]='D'+n; pins[str(18-2*i)]='L'+n; pins[str(17-2*i)]='ORB'
    y=21+i*5.3; x=25+i*11
    add(f'R{i+4}','3k3',*RES,29,y,0,{'1':'A'+n,'2':'B'+n},(34.1,y-2.1))
    add(f'R{i+12}','3k3',*RES,41.3,y,0,{'1':'B'+n,'2':'D'+n},(46.4,y-2.1))
    add(f'C{i+4}','220uF 16V','Capacitor_THT','CP_Radial_D6.3mm_P2.50mm',x,46.5,0,{'1':'B'+n,'2':'GND'},(x+1.2,50.9))
    add(f'R{i+8}','4k7','Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P5.08mm_Vertical',x+7,43.4,270,{'1':'B'+n,'2':'GND'},(x+7,51))
add('U1','ULN2803A','Package_DIP','DIP-18_W7.62mm_Socket_LongPads',55,20,0,pins,(58.8,30))
# rele'
add('K1','Finder 40.52 24 VCC','Relay_THT','Relay_DPDT_Finder_40.52',83.5,45,90,{'A1':'KP','A2':'ORB','11':'P24','14':'OUT'},(87.2,36))
add('R3','ponticello',*RES,69,46,0,{'1':'P24','2':'KP'},(74,43.8))
add('D7','1N4007',*DO41,83,54,0,{'1':'OUT','2':'GND'},(88,51.8))
# controllo cavi: LM339 confronta ogni ingresso filtrato con 0,45 V; uscita bassa = cavo interrotto
add('R22','1k5 0,6W',*RES,8,58,0,{'1':'P24','2':'V12'},(13.1,58))
add('DZ2','1N4742A',*DO41,18.2,62,180,{'1':'V12','2':'GND'},(13.2,64.4))
add('C2','100uF 50V',*CP,8,69.5,0,{'1':'V12','2':'GND'},(9.7,74.6))
IN=[('5','2'),('7','1'),('9','14'),('11','13')]; q={'3':'V12','12':'GND','4':'REF','6':'REF','8':'REF','10':'REF'}
for i,(a,o) in enumerate(IN):
    n=str(i+1); q[a]='B'+n; q[o]='U'+n; y=57.5+i*3.8
    add(f'R{i+16}','3k3',*RES,49,y,0,{'1':'U'+n,'2':'K'+n},(54.1,y))
    add(f'D{i+8}','LED rosso 3 mm','LED_THT','LED_D3.0mm',65+i*7,68,0,{'1':'K'+n,'2':'GK'},(66.3+i*7,65))
add('U2','LM339N','Package_DIP','DIP-14_W7.62mm_Socket_LongPads',27,67.5,90,q,(34.6,63.7))
add('R20','47k',*RES,64,58.5,0,{'1':'V12','2':'REF'},(69.1,58.5))
add('R21','1k8',*RES,64,62.2,0,{'1':'REF','2':'GND'},(69.1,62.2))
for i,(x,y) in enumerate([(4.5,4.5),(W-4.5,4.5),(4.5,H-4.5),(W-4.5,H-4.5)]):
    f=add(f'H{i+1}','M3','MountingHole','MountingHole_3.2mm_M3',x,y,0,{}); f.Reference().SetVisible(False)
def txt(s,x,y,size=1,rot=0,just=None):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(V(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(mm(size),mm(size)));t.SetTextThickness(mm(size*.15));t.SetTextAngleDegrees(rot);b.Add(t)
for i,s in enumerate(['+24','-','C1','com','C2','com','SIR+','SIR-','C3','com','C4','com']):
    x=22+i*5.08; txt(s,x,74.3,.9); txt(str(i+1),x,76.3,1.1)
for i,s in enumerate(['BZ+','BZ-','T4','T3','T2','T1','Tcom','LP4','LP3','LP2','LP1','LP+','S1','S1','G-','G+']): txt(s,88.1-i*5.08,14.2,.9)
txt('ALLARME',72.8,24,1.5); txt('4 CELLE 24 V',72.8,27,1.2); txt('rev. 4',72.8,29.6,1); txt('CAVO INTERROTTO',77,72.6,.9); [txt(str(i+1),66.3+i*7,71,.9) for i in range(4)]
txt('2 A T',10.5,31.2,1,90)
r=p.PCB_SHAPE(b);r.SetShape(p.SHAPE_T_RECT);r.SetStart(V(0,0));r.SetEnd(V(W,H));r.SetLayer(p.Edge_Cuts);r.SetWidth(mm(.1));b.Add(r)
p.SaveBoard('allarme.kicad_pcb',b)
b=p.LoadBoard('allarme.kicad_pcb')
print(p.ExportSpecctraDSN(b,'allarme.dsn'))
