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
    if rp: r.SetPosition(V(*rp)); r.SetTextAngleDegrees(90 if 'Vertical' in name and ref[0]=='R' and ref!='RV1' else 0)
    r.SetTextSize(p.VECTOR2I(mm(1),mm(1))); r.SetTextThickness(mm(.15)); f.Value().SetVisible(False)
    return f
DO41=('Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal'); RES=('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
CP=('Capacitor_THT','CP_Radial_D8.0mm_P3.50mm'); PH='TerminalBlock_Phoenix_MKDS-1,5-%d-5.08_1x%d_P5.08mm_Horizontal'
# morsetti
J1=['IN24','GND','A1','COM','A2','COM','OUT','GND','A3','COM','A4','COM']
J2=['OUT','GND','A4','A3','A2','A1','COM','L4','L3','L2','L1','P24','SW24','IN24']  # da destra a sinistra
add('J1','Morsettiera 12 poli','TerminalBlock_Phoenix',PH%(12,12),22,83,0,{str(i+1):n for i,n in enumerate(J1)},(16.5,83))
add('J2','Morsettiera 14 poli','TerminalBlock_Phoenix',PH%(14,14),83,7,180,{str(i+1):n for i,n in enumerate(J2)},(88.5,7))
# alimentazione, a sinistra
add('F1','2 A ritardato','Fuse','Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open',7.5,20.5,270,{'1':'SW24','2':'P24'},(7.5,48.3))
add('D6','P6KE36A','Diode_THT','D_DO-15_P12.70mm_Horizontal',17,33,90,{'1':'P24','2':'GND'},(19.9,27))
add('D1','1N4007',*DO41,23,20.5,270,{'1':'VD','2':'P24'},(23,33))
add('R1','820','Resistor_THT','R_Axial_DIN0309_L9.0mm_D3.2mm_P12.70mm_Horizontal',28.5,19,270,{'1':'VD','2':'ZB'},(28.5,34))
add('Q9','TIP31C','Package_TO_SOT_THT','TO-220-3_Vertical',15.5,40.5,0,{'1':'ZB','2':'VD','3':'VR'},(24.3,38.3))
add('DZ1','1N4742A',*DO41,26,46,180,{'1':'ZB','2':'GND'},(28.2,43.6))
add('C2','100uF 50V',*CP,24,53,0,{'1':'ZB','2':'GND'},(25.7,58))
add('C1','100uF 50V',*CP,14,53,0,{'1':'VR','2':'GND'},(15.7,58))
add('R2','220',*RES,6,53,270,{'1':'VR','2':'PT'},(6,51.2))
add('RV1','5k','Potentiometer_THT','Potentiometer_Bourns_3296W_Vertical',17,66,0,{'1':'GND','2':'COM','3':'PT'},(14.5,70.7))
# quattro canali
for i in range(4):
    x=37.5+i*11.6; n=str(i+1)
    add(f'Q{2*i+2}','2N1711','Package_TO_SOT_THT','TO-39-3',x-2.54,22.5,0,{'1':'GND','2':'E'+n,'3':'L'+n},(x,18.7+3.8-2.2))
    add(f'Q{2*i+1}','2N1711','Package_TO_SOT_THT','TO-39-3',x-2.54,34,0,{'1':'E'+n,'2':'B'+n,'3':'L'+n},(x,31.8))
    add(f'D{i+2}','1N4007',*DO41,x+2.8,43.5,270,{'1':'L'+n,'2':'ORB'},(x+2.8,55.9))
    add(f'R{i+4}','4k7',*RES,x-2.8,43.5,270,{'1':'B'+n,'2':'A'+n},(x-2.8,55.9))
    add(f'C{i+4}','100uF 16V','Capacitor_THT','CP_Radial_D6.3mm_P2.50mm',x-3.4,61,0,{'1':'B'+n,'2':'GND'},(x-2.1,65.2))
    add(f'R{i+8}','10k','Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P5.08mm_Vertical',x+3.6,58.8,270,{'1':'B'+n,'2':'GND'},(x+3.6,66.2))
# rele'
add('K1','Finder 40.52 24 VCC','Relay_THT','Relay_DPDT_Finder_40.52',83.5,45.5,90,{'A1':'KP','A2':'ORB','11':'P24','14':'OUT'},(87.2,36))
add('R3','47',*RES,83,53,0,{'1':'P24','2':'KP'},(88,51))
add('C3','22uF 63V','Capacitor_THT','CP_Radial_D5.0mm_P2.50mm',87,58.5,0,{'1':'KP','2':'ORB'},(92.6,58.5))
add('D7','1N4007',*DO41,83,65.5,0,{'1':'OUT','2':'GND'},(88,67.8))
for i,(x,y) in enumerate([(4.5,4.5),(W-4.5,4.5),(4.5,H-4.5),(W-4.5,H-4.5)]):
    f=add(f'H{i+1}','M3','MountingHole','MountingHole_3.2mm_M3',x,y,0,{}); f.Reference().SetVisible(False)
def txt(s,x,y,size=1,rot=0,just=None):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(V(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(mm(size),mm(size)));t.SetTextThickness(mm(size*.15));t.SetTextAngleDegrees(rot);b.Add(t)
for i,s in enumerate(['+24','-','C1','com','C2','com','SIR+','SIR-','C3','com','C4','com']):
    x=22+i*5.08; txt(s,x,74.3,.9); txt(str(i+1),x,76.3,1.1)
for i,s in enumerate(['BZ+','BZ-','T4','T3','T2','T1','Tcom','LP4','LP3','LP2','LP1','LP+','S1','S1']): txt(s,83-i*5.08,14.2,.9)
txt('ALLARME 4 CELLE 24 V',50,68.6,1.5); txt('rev. 2',50,71,1)
txt('2 A T',10.5,31.8,1,90)
r=p.PCB_SHAPE(b);r.SetShape(p.SHAPE_T_RECT);r.SetStart(V(0,0));r.SetEnd(V(W,H));r.SetLayer(p.Edge_Cuts);r.SetWidth(mm(.1));b.Add(r)
p.SaveBoard('allarme.kicad_pcb',b)
b=p.LoadBoard('allarme.kicad_pcb')
print(p.ExportSpecctraDSN(b,'allarme.dsn'))
