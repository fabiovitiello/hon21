"""Scheda della pulsantiera 12 V a 6 interruttori: componenti, rame, controllo regole (DRC) e Gerber.
Uso: /usr/bin/python3 genera_pcb.py   (KiCad 7). Sovrascrive pulsantiera.kicad_pcb. Il rame e' tutto a zone: niente Freerouting."""
import json, math, os, glob, subprocess, zipfile, pcbnew as p
mm=p.FromMM; V=lambda x,y:p.VECTOR2I(mm(x+50),mm(y+50)); LIB='/usr/share/kicad/footprints/'; N='pulsantiera'
W,H=160,94; X=[25+22*i for i in range(6)]   # centro di ogni circuito
json.dump({'board':{'design_settings':{'rule_severities':{'lib_footprint_issues':'ignore','lib_footprint_mismatch':'ignore'},'rules':{'min_clearance':.3,'min_track_width':.4,'min_copper_edge_clearance':.8,'min_through_hole_diameter':.3}}},
 'meta':{'filename':N+'.kicad_pro','version':1},
 'net_settings':{'classes':[dict(name='Default',track_width=.6,clearance=.3,via_diameter=1.2,via_drill=.6,bus_width=12,diff_pair_gap=.25,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,microvia_diameter=.3,microvia_drill=.1,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',wire_width=6)],'meta':{'version':3}}},open(N+'.kicad_pro','w'),indent=1)
b=p.NewBoard(N+'.kicad_pcb'); b.GetDesignSettings().SetCopperLayerCount(2); nets={}
def net(n):
    if n not in nets: nets[n]=p.NETINFO_ITEM(b,n); b.Add(nets[n])
    return nets[n]
def finisci(f,ref,val,x,y,rot,pins,rp):
    f.SetReference(ref); f.SetValue(val); b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
    for a in f.Pads():
        if a.GetNumber() in pins: a.SetNet(net(pins[a.GetNumber()]))
    r=f.Reference(); f.Value().SetVisible(False); r.SetTextSize(p.VECTOR2I(mm(1),mm(1))); r.SetTextThickness(mm(.15))
    if rp: r.SetPosition(V(*rp)); r.SetTextAngleDegrees(0)
    else: r.SetVisible(False)
    return f
def add(ref,val,lib,name,x,y,rot,pins,rp=None):
    f=p.FootprintLoad(LIB+lib+'.pretty',name); f.SetFPID(p.LIB_ID(lib,name)); return finisci(f,ref,val,x,y,rot,pins,rp)
def linea(f,pts,lay,w=.15):
    for a,z in zip(pts,pts[1:]):
        s=p.FP_SHAPE(f,p.SHAPE_T_SEGMENT); s.SetStart0(p.VECTOR2I(mm(a[0]),mm(a[1]))); s.SetEnd0(p.VECTOR2I(mm(z[0]),mm(z[1]))); s.SetLayer(lay); s.SetWidth(mm(w)); f.Add(s)
def faston(ref,x,y,n,rp):  # linguetta verticale 6,35 x 0,8 mm, due piedini a 5,08 mm (tipo Keystone 1287)
    f=p.FOOTPRINT(b); f.SetFPID(p.LIB_ID('pulsantiera','Faston_6.35x0.8_Verticale_P5.08')); f.SetAttributes(p.FP_THROUGH_HOLE)
    for s in(-1,1):
        a=p.PAD(f); a.SetNumber('1'); a.SetShape(p.PAD_SHAPE_CIRCLE); a.SetAttribute(p.PAD_ATTRIB_PTH); a.SetLayerSet(a.PTHMask()); a.SetSize(p.VECTOR2I(mm(3.2),mm(3.2))); a.SetDrillSize(p.VECTOR2I(mm(1.5),mm(1.5))); a.SetPos0(p.VECTOR2I(mm(s*2.54),0)); a.SetPosition(a.GetPos0()); f.Add(a)
    R=[(-4.4,-2),(4.4,-2),(4.4,2),(-4.4,2),(-4.4,-2)]; linea(f,R,p.F_SilkS); linea(f,[(c*1.05,d*1.1) for c,d in R],p.F_CrtYd,.05)
    return finisci(f,ref,'Faston 6,35 x 0,8',x,y,0,{'1':n},rp)
def txt(s,x,y,size=1,rot=0,lay=p.F_SilkS):
    t=p.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x,y)); t.SetLayer(lay); t.SetTextSize(p.VECTOR2I(mm(size),mm(size))); t.SetTextThickness(mm(size*.16)); t.SetTextAngleDegrees(rot); t.SetMirrored(lay==p.B_SilkS); b.Add(t)
def rett(x0,y0,x1,y1,lay,w):
    r=p.PCB_SHAPE(b); r.SetShape(p.SHAPE_T_RECT); r.SetStart(V(x0,y0)); r.SetEnd(V(x1,y1)); r.SetLayer(lay); r.SetWidth(mm(w)); b.Add(r)
# ingressi: perni M5
M5=('MountingHole','MountingHole_5.3mm_M5_Pad')
add('J1','Perno M5 +12 V',*M5,11,16,0,{'1':'+12V'}); add('J2','Perno M5 negativo',*M5,151.5,74,0,{'1':'GND'})
for i,x in enumerate(X):
    n=str(i+1); out='OUT'+n; led='LED'+n
    faston('F'+n,x,11,'+12V',(x+6.2,11)); faston('S'+n,x-5.5,29,out,(x-8.6,25.8))
    add('L'+n,'MPT 0,5/2-2,54','TerminalBlock_Phoenix','TerminalBlock_Phoenix_MPT-0,5-2-2.54_1x02_P2.54mm_Horizontal',x+7.04,29,180,{'1':'GND','2':led},(x+9.6,34.2))
    add('R'+n,'1k 0,6W','Resistor_THT','R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal',x-5.66,38,0,{'1':out,'2':led},(x+8.2,38))
    add('D'+n,'1N5408','Diode_THT','D_DO-201AD_P12.70mm_Horizontal',x-6,47,0,{'1':out,'2':'GND'},(x+.4,42.9))
    add('M'+n,'Morsetto 2 poli 9,52 mm','TerminalBlock_MetzConnect','TerminalBlock_MetzConnect_Type703_RT10N02HGLU_1x02_P9.52mm_Horizontal',x-4.76,78,0,{'1':out,'2':'GND'},(x,70.6))
    t=p.PCB_TRACK(b); t.SetStart(V(x+4.5,29)); t.SetEnd(V(x+4.5,38)); t.SetWidth(mm(.8)); t.SetLayer(p.F_Cu); t.SetNet(net(led)); b.Add(t)
    txt('AL FUSIBILE',x,14.5,.95); txt('DA INTERR.',x-5.2,32.6,.8); txt('SPIA',x+5.8,23.6,.9); txt('+',x+3.6,24.9,1); txt('-',x+8,24.9,1)
    txt(n,x-7.3,58.5,4); txt('FUSIBILE',x+2.6,55.2,1); rett(x-3,57,x+5.9 if i==2 else x+8.2,62,p.F_SilkS,.2); txt('A',x+4.4 if i==2 else x+6.6,59.6,1.6)
    txt('+',x-4.76,69.3,1.8); txt('-',x+4.76,69.3,1.8)
FORI=[(4.5,4.5),(80,7),(W-4.5,4.5),(4.5,H-4.5),(80,53),(W-4.5,H-4.5)]
for i,(x,y) in enumerate(FORI): add(f'H{i+1}','M3','MountingHole','MountingHole_3.2mm_M3',x,y,0,{})
txt('+12 V',11,8.6,1.6); txt('DAL 30 A',11,23.6,1); txt('NEG.',151.5,66.4,1.5); txt('BATTERIA',151.5,81.6,1)
txt('PULSANTIERA 12 V',152.5,40,1.5,90); txt('6 CIRCUITI  rev. 1',155.3,40,1.1,90); txt('TOTALE MAX 24 A   CIRCUITO MAX 10 A',5.5,57,1.1,90); txt('USCITE ALLE UTENZE',80,88.9,1.1)
txt('RAME 70 um - SPIE LED SENZA RESISTENZA',80,20.2,1.1)
rett(0,0,W,H,p.Edge_Cuts,.1)
def zona(n,pts,pr=0):
    for l in(p.F_Cu,p.B_Cu):
        z=p.ZONE(b); z.SetLayer(l); z.SetNet(net(n)); z.SetLocalClearance(mm(.8)); z.SetMinThickness(mm(.5)); z.SetThermalReliefGap(mm(.5)); z.SetThermalReliefSpokeWidth(mm(2.2)); z.SetAssignedPriority(pr); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
        o=z.Outline(); o.NewOutline()
        for q in pts: o.Append(V(*q))
        b.Add(z)
zona('+12V',[(1.5,1.5),(W-4,1.5),(W-4,22),(1.5,22)])
pg=[(1.5,92.5),(1.5,82.8)]
for i,x in enumerate(X):
    zona('OUT'+str(i+1),[(x-10.5,23.8),(x,23.8),(x,81.8),(x-10.5,81.8)])
    pg+=[(x+1,82.8),(x+1,23.8),(x+10.5,23.8),(x+10.5,82.8)] if i<5 else [(x+1,82.8),(x+1,23.8),(x+10.5,23.8),(x+10.5,62),(W-1.5,62),(W-1.5,92.5)]
zona('GND',pg)
for cx,cy,rr in [(*q,3.8) for q in FORI]+[(x+d,26.46,1.1) for x in X for d in(4.5,7.04)]:  # niente rame sotto le viti e attorno ai perni di plastica
    k=p.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); [getattr(k,'SetDoNotAllow'+q)(False) for q in('Tracks','Vias','Pads','Footprints')]
    ls=p.LSET(); ls.AddLayer(p.F_Cu); ls.AddLayer(p.B_Cu); k.SetLayerSet(ls); o=k.Outline(); o.NewOutline()
    for i in range(24): o.Append(V(cx+rr*math.cos(i*math.pi/12),cy+rr*math.sin(i*math.pi/12)))
    b.Add(k)
for f in b.GetFootprints():
    for a in f.Pads():
        a.SetThermalSpokeAngle(p.EDA_ANGLE(90,p.DEGREES_T))
        if f.GetReference()[0]=='M': a.SetThermalSpokeWidth(mm(1.5))
    if f.GetReference() in('J1','J2'):
        for a in f.Pads(): a.SetZoneConnection(p.ZONE_CONNECTION_FULL)
p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard(N+'.kicad_pcb',b)
b=p.LoadBoard(N+'.kicad_pcb'); b.BuildConnectivity(); print('non collegati:',b.GetConnectivity().GetUnconnectedCount(False))
p.WriteDRCReport(b,'drc.txt',p.EDA_UNITS_MILLIMETRES,True); print(open('drc.txt').read()[:3500])
os.makedirs('gerber',exist_ok=True)
for f in glob.glob('gerber/*'): os.remove(f)
q=dict(check=True,stdout=subprocess.DEVNULL)
subprocess.run(['kicad-cli','pcb','export','gerbers','-o','gerber/','-l','F.Cu,B.Cu,F.SilkS,F.Mask,B.Mask,Edge.Cuts','--subtract-soldermask',N+'.kicad_pcb'],**q)
subprocess.run(['kicad-cli','pcb','export','drill','-o','gerber/','--excellon-separate-th',N+'.kicad_pcb'],**q)
with zipfile.ZipFile(N+'-gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('gerber/*')): z.write(f,os.path.basename(f))
