"""Genera motore.kicad_pcb (piazzamento e reti) e motore.dsn. Uso: python3 genera_pcb.py
Poi: java -jar freerouting.jar -de motore.dsn -do motore.ses -mp 30 ; python3 finisci_pcb.py"""
import json, csv, pcbnew as p
mm=p.FromMM; V=lambda x,y:p.VECTOR2I(mm(x+50),mm(y+50))
LIB='/usr/share/kicad/footprints/'; W,H=150,100
cls=lambda n,w,c=.25,via=.9,d=.45:dict(name=n,track_width=w,clearance=c,via_diameter=via,via_drill=d,bus_width=12,
  diff_pair_gap=.25,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,
  pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',wire_width=6)
json.dump({'board':{'design_settings':{'rule_severities':{'lib_footprint_issues':'ignore'},'rules':{'min_clearance':.2,'min_track_width':.25,'min_copper_edge_clearance':.5,'min_through_hole_diameter':.3}}},
 'meta':{'filename':'motore.kicad_pro','version':1},
 'net_settings':{'classes':[cls('Default',.4),cls('Potenza',1.0,.3,1.4,.7)],'meta':{'version':3},
 'netclass_patterns':[{'netclass':'Potenza','pattern':n} for n in('IN24','F24','V24','GND','5V','NETS','N12')]}},open('motore.kicad_pro','w'),indent=1)
b=p.NewBoard('motore.kicad_pcb'); nets={}; bom=[]
def net(n):
    if n not in nets: nets[n]=p.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
def add(ref,val,lib,name,x,y,rot,pins,rp=None,ra=0,size=.9):
    f=p.FootprintLoad(LIB+lib+'.pretty',name); assert f,name
    f.SetReference(ref); f.SetValue(val); f.SetFPID(p.LIB_ID(lib,name)); b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    num={a.GetNumber() for a in f.Pads()}; assert set(pins)<=num,(ref,set(pins)-num)
    for a in f.Pads():
        if a.GetNumber() in pins: a.SetNet(net(pins[a.GetNumber()]))
    r=f.Reference(); f.Value().SetVisible(False)
    if rp: r.SetPosition(V(*rp))
    r.SetTextAngleDegrees(ra); r.SetTextSize(p.VECTOR2I(mm(size),mm(size))); r.SetTextThickness(mm(.14))
    if ref[0]!='H': bom.append((ref,val,name))
    return f
two=lambda a,z:{'1':a,'2':z}
RES=('Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal')
def rv(ref,val,x,y,top,bot): add(ref,val,*RES,x,y,270,two(top,bot),(x,y+5.08),90,.8)   # verticale, sigla sul corpo
def rh(ref,val,x,y,l,r): add(ref,val,*RES,x,y,0,two(l,r),(x+5.08,y),0,.8)
def d35(ref,val,x,y,k,a): add(ref,val,'Diode_THT','D_DO-35_SOD27_P7.62mm_Horizontal',x,y,0,two(k,a),(x+4.3,y),0,.8)
def cd(ref,val,x,y,a,c,rot=0): add(ref,val,'Capacitor_THT','C_Disc_D5.0mm_W2.5mm_P5.00mm',x,y,rot,two(a,c),(x+2.5,y) if rot==0 else (x,y+2.5),0 if rot==0 else 90,.8)
def el(ref,val,x,y,a,c,rp,d='5.0mm_P2.00',rot=0): add(ref,val,'Capacitor_THT','CP_Radial_D%smm'%d,x,y,rot,two(a,c),rp)
def ph(ref,val,n,x,y,rot,pins,rp): add(ref,val,'TerminalBlock_Phoenix',f'TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x{n:02d}_P5.08mm_Horizontal' if n>9 else f'TerminalBlock_Phoenix_MKDS-1,5-{n}-5.08_1x0{n}_P5.08mm_Horizontal',x,y,rot,{str(i+1):q for i,q in enumerate(pins) if q},rp)
hdr=lambda ref,val,n,x,y,rot,pins,rp:add(ref,val,'Connector_PinHeader_2.54mm',f'PinHeader_1x0{n}_P2.54mm_Vertical',x,y,rot,pins,rp)
# --- morsetti
ph('J1','Morsettiera 2 poli',2,82,7,180,['GND','IN24'],(87,7))
ph('J2','Morsettiera 9 poli',9,17,90,0,['W','GND']+[f'S{i}' for i in range(1,7)]+['GND'],(12.3,90))
ph('J3','Morsettiera 7 poli',7,85,90,0,[f'A{i}' for i in range(1,7)]+['GND'],(80.3,90))
ph('J4','Morsettiera 5 poli',5,136.5,7,180,['CANL','CANH','GNDN','NETS',None],(141.5,9))
# --- alimentazione 24 V -> 5 V -> 3,3 V analogici
add('F1','1 A ritardato','Fuse','Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open',68,19,0,two('IN24','F24'),(80,19))
add('D1','1N4007','Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal',69,27.5,0,two('V24','F24'),(74.6,27.5))
add('D2','P6KE36A','Diode_THT','D_DO-15_P12.70mm_Horizontal',69,33,0,two('V24','GND'),(75.8,33))
el('C1','47uF 63V',86,30,'V24','GND',(87.7,35),'8.0mm_P3.50')
add('PS1','R-78HB5.0-0.5','Converter_DCDC','Converter_DCDC_RECOM_R-78HB-0.5_THT',96,9,0,{'1':'V24','2':'GND','3':'5V'},(98.5,12.6))
el('C2','47uF 16V',97,19,'5V','GND',(101.9,19))
add('U1','LP2950ACZ-3.3','Package_TO_SOT_THT','TO-92_Inline_Wide',95.5,26,0,{'1':'3V3A','2':'GND','3':'5V'},(98,29.2))
el('C3','10uF 50V',96,33.4,'3V3A','GND',(100.6,33.4))
# --- ESP32-DevKitC V4 su due strisce femmina 19 poli (USB verso sinistra)
S='PinSocket_1x19_P2.54mm_Vertical'
add('J5','ESP32-DevKitC V4 (lato 3V3)','Connector_PinSocket_2.54mm',S,57,8,270,{'1':'3V3','5':'RPM','7':'LATO','9':'LEDT','14':'GND','19':'5V'},(61,8))
add('J6','ESP32-DevKitC V4 (lato GND)','Connector_PinSocket_2.54mm',S,57,33.4,270,{'1':'GND','2':'MOSI','3':'CTX','6':'CRX','7':'GND','8':'MISO','9':'SCK','10':'CS1','11':'CS2'},(61,33.4))
# --- convertitori A/D
def adc(ref,x,ch,cs): add(ref,'MCP3208-CI/P','Package_DIP','DIP-16_W7.62mm_Socket_LongPads',x,48,90,{**{str(i+1):n for i,n in enumerate(ch)},'9':'GND','10':cs,'11':'MOSI','12':'MISO','13':'SCK','14':'GND','15':'3V3A','16':'3V3A'},(x+8.9,44.2))
adc('U2',33,[f'D{i}' for i in range(1,7)]+['BATM','VPM'],'CS1'); adc('U3',84,[f'E{i}' for i in range(1,7)]+['GND','GND'],'CS2')
cd('C4','100nF',22.5,41.5,'3V3A','GND'); cd('C5','100nF',76,40,'3V3A','GND')
# --- 6 sensori resistivi: ponticello 1-2 = diretto, 3-4 = strumento di bordo ancora collegato
X=lambda k:18.7+k*11.2 if k<6 else 86.5+(k-6)*10.2
for i in range(1,7):
    x=X(i-1); n=str(i)
    hdr('JP'+n,'Ponticello D/S',4,x-.8,63,90,{'1':'S'+n,'2':'U'+n,'3':'L'+n,'4':'D'+n},(x+3,60.6))
    rv(f'R{i}','270 1%',x,67,'U'+n,'VP'); rv(f'R{i+10}','4k7 1%',x+3,67,'L'+n,'GND'); rv(f'R{i+20}','47k 1%',x+6,67,'D'+n,'S'+n)
    d35(f'D{i+10}','1N4148',x-.8,58.3,'3V3A','D'+n); cd(f'C{i+10}','100nF',x+.5,55,'D'+n,'GND')
# --- 6 allarmi: contatto verso massa, in parallelo alla spia esistente
for i in range(1,7):
    x=X(i+5); n=str(i)
    rv(f'R{i+30}','10k',x,67,'V24','A'+n); rv(f'R{i+40}','47k 1%',x+3,67,'E'+n,'A'+n); rv(f'R{i+50}','4k7 1%',x+6,67,'E'+n,'GND')
    d35(f'D{i+20}','1N4148',x-.8,62.5,'3V3A','E'+n); cd(f'C{i+20}','100nF',x+.5,58,'E'+n,'GND')
# --- alimentazione sensori (misurata, cosi' il rapporto e' esatto) e tensione batteria
add('D3','1N5819','Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal',54,51.7,0,two('VP','3V3A'),(59.6,51.7))
rh('R7','47k 1%',54,41,'VP','VPM'); cd('C6','100nF',68,41,'VPM','GND'); d35('D4','1N4148',68,45,'3V3A','VPM')
rh('R8','47k 1%',54,44.5,'F24','BATM'); rh('R9','4k7 1%',54,48,'BATM','GND'); d35('D5','1N4148',68,48.7,'3V3A','BATM'); cd('C7','100nF',57,37.8,'BATM','GND')
cd('C8','100nF',68,37.6,'VP','GND')
# --- contagiri: morsetto W dell'alternatore o pick-up sul volano
y=52
rh('R61','10k 0,6W',4,y,'WC','WN'); rh('R62','100k',4,y+3,'WN','VR'); d35('D6','1N4148',5,y+6,'WN','VR'); d35('D7','1N4148',5,y+9,'VR','WN')
rh('R63','10k',4,y+12,'3V3A','VR'); rh('R64','10k',4,y+15,'VR','GND'); rh('R65','22k',4,y+18,'VR','VH'); rh('R66','330k',4,y+21,'VH','RPM'); rh('R67','4k7',4,y+24,'RPM','3V3')
add('C31','1uF 100V film','Capacitor_THT','C_Rect_L7.2mm_W4.5mm_P5.00mm_FKS2_FKP2_MKS2_MKP2',5,82,0,two('W','WC'),(7.5,82))
add('U4','LM393P','Package_DIP','DIP-8_W7.62mm_Socket_LongPads',5,46,90,{'1':'RPM','2':'WN','3':'VH','4':'GND','5':'GND','6':'VR','8':'5V'},(8.8,42.2))
cd('C32','2,2nF',15.5,47.5,'WN','GND'); el('C33','10uF 50V',17,42.2,'VR','GND',(21,39.6)); cd('C34','100nF',15.5,37.3,'5V','GND')
# --- spie e scelta motore
def led(ref,val,x,y,a,rp): add(ref,val,'LED_THT','LED_D3.0mm',x,y,0,two('GND',a),rp)
led('D8','LED verde 3 mm',108,40,'LV',(109.3,43)); led('D9','LED giallo 3 mm',116,40,'LG',(117.3,43))
rh('R68','1k',106,47,'LV','3V3'); rh('R69','1k',119.5,47,'LG','LEDT')
hdr('JP7','Ponticello DX/SX',2,64,24,0,{'1':'LATO','2':'GND'},(64,21.6))
# --- lato rete NMEA 2000, isolato
add('U5','ISO1050DUB','Package_SO','SOP-8_6.62x9.15mm_P2.54mm',112,25,0,{'1':'3V3','2':'CRX','3':'CTX','4':'GND','5':'GNDN','6':'CANL','7':'CANH','8':'5VN'},(112,18.8))
cd('C40','100nF',107,13,'GND','3V3',270)
add('D40','1N5819','Diode_THT','D_DO-41_SOD81_P10.16mm_Horizontal',122,16,0,two('NA','NETS'),(127.6,16))
rh('R70','10 0,6W',135,19.3,'NA','N12'); add('D41','P6KE20A','Diode_THT','D_DO-15_P12.70mm_Horizontal',133,24,0,two('N12','GNDN'),(139.8,24))
el('C41','10uF 50V',142,29.5,'N12','GNDN',(143,33.2)); add('U6','78L05','Package_TO_SOT_THT','TO-92_Inline_Wide',132,30,0,{'1':'5VN','2':'GNDN','3':'N12'},(134.5,33))
el('C42','10uF 50V',124.5,31.5,'5VN','GNDN',(125.5,35.2)); cd('C43','100nF',121.5,20.5,'5VN','GNDN')
add('D42','PESD1CAN','Package_TO_SOT_SMD','SOT-23',124.5,25,0,{'1':'CANH','2':'CANL','3':'GNDN'},(127.8,25))
for i,(x,y) in enumerate([(4.5,4.5),(W-4.5,4.5),(4.5,H-4.5),(W-4.5,H-4.5)]):
    f=add(f'H{i+1}','M3','MountingHole','MountingHole_3.2mm_M3',x,y,0,{}); f.Reference().SetVisible(False)
def txt(s,x,y,size=1,rot=0):
    t=p.PCB_TEXT(b);t.SetText(s);t.SetPosition(V(x,y));t.SetLayer(p.F_SilkS);t.SetTextSize(p.VECTOR2I(mm(size),mm(size)));t.SetTextThickness(mm(size*.15));t.SetTextAngleDegrees(rot);b.Add(t)
for i,s in enumerate(['W','-','S1','S2','S3','S4','S5','S6','-']): txt(s,17+i*5.08,82.3,1.2)
for i,s in enumerate(['A1','A2','A3','A4','A5','A6','-']): txt(s,85+i*5.08,82.3,1.2)
txt('-',82,13,1.2); txt('+24',76.9,13,1.1)
for i,s in enumerate(['CAN L','CAN H','NET-C','NET-S','n.c.']): txt(s,136.5-i*5.08,13.3,.8)
txt('1 A T',80,22.6,1); txt('SX',64,29,1); txt('USB',7,21,1.2,90); txt('ESP32-DevKitC V4',34,20,1.5)
for i in range(6): txt('D',X(i)+.5,65.1,.8); txt('S',X(i)+5.5,65.1,.8)
txt('MOTORE -> NMEA 2000   24 V   rev. 1',76,97.4,1.2); txt('ISOLAMENTO',112,36,.8); txt('RETE 12 V',134,38,1.1); txt('5V',109.3,37.3,.8); txt('N2K',117.3,37.3,.8)
r=p.PCB_SHAPE(b);r.SetShape(p.SHAPE_T_RECT);r.SetStart(V(0,0));r.SetEnd(V(W,H));r.SetLayer(p.Edge_Cuts);r.SetWidth(mm(.1));b.Add(r)
# barriera di isolamento: niente rame tra il lato motore e il lato rete (6 mm)
def barriera(b):
    k=p.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(True); k.SetDoNotAllowVias(True); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    ls=p.LSET(); ls.AddLayer(p.F_Cu); ls.AddLayer(p.B_Cu); k.SetLayerSet(ls); o=k.Outline(); o.NewOutline()
    for x,y in((109,.0),(115,.0),(115,32),(119,36),(150,36),(150,37+1.5),(117.5,38.5),(109,30)) : o.Append(V(x,y))
    b.Add(k)
barriera(b)
p.SaveBoard('motore.kicad_pcb',b); b=p.LoadBoard('motore.kicad_pcb')
print('dsn',p.ExportSpecctraDSN(b,'motore.dsn'))
g={}
for r,v,f in bom: g.setdefault((v,f),[]).append(r)
w=csv.writer(open('componenti.csv','w')); w.writerow(['Q.ta','Valore','Sigle','Impronta']); [w.writerow([len(r),v,' '.join(r),f]) for (v,f),r in g.items()]
