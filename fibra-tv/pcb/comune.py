"""Funzioni comuni alle due schede: impronte, reti, piste RF, piano di massa, controlli, Gerber."""
import json, math, os, re, glob, subprocess, zipfile, pcbnew as p
mm=p.FromMM; OX=OY=50; V=lambda x,y:p.VECTOR2I(mm(x+OX),mm(y+OY)); LIB='/usr/share/kicad/footprints/'
W,H=90,50; RFY=17; WRF=.9; GAP=.6   # pista 75 ohm: 0,9 mm con massa a 0,6 mm su FR4 da 1,6 mm
FP={'R6':('Resistor_SMD','R_0603_1608Metric'),'C6':('Capacitor_SMD','C_0603_1608Metric'),'L6':('Inductor_SMD','L_0603_1608Metric'),
 'R8':('Resistor_SMD','R_0805_2012Metric'),'C8':('Capacitor_SMD','C_0805_2012Metric'),'C12':('Capacitor_SMD','C_1206_3216Metric'),
 'S89':('Package_TO_SOT_SMD','SOT-89-3'),'DPAK':('Package_TO_SOT_SMD','TO-252-2'),'S23':('Package_TO_SOT_SMD','SOT-23'),'S235':('Package_TO_SOT_SMD','SOT-23-5'),
 'SO8':('Package_SO','SOIC-8_3.9x4.9mm_P1.27mm'),'JACK':('Connector_BarrelJack','BarrelJack_Horizontal'),'SMA':('Diode_SMD','D_SMA'),'ESD':('Diode_SMD','D_SOD-882'),
 'TRIM':('Potentiometer_THT','Potentiometer_Bourns_3296W_Vertical'),'LED':('LED_SMD','LED_0805_2012Metric'),'TP':('TestPoint','TestPoint_Pad_D1.5mm'),'M3':('MountingHole','MountingHole_3.2mm_M3')}
class Scheda:
    def __init__(s,nome,rf):
        s.nome=nome; s.rf=set(rf); s.nets={}; s.bom=[]
        cls=lambda n,w,c,via=.7,d=.35:dict(name=n,track_width=w,clearance=c,via_diameter=via,via_drill=d,bus_width=12,diff_pair_gap=.25,diff_pair_via_gap=.25,diff_pair_width=.2,line_style=0,
          microvia_diameter=.3,microvia_drill=.1,pcb_color='rgba(0, 0, 0, 0.000)',schematic_color='rgba(0, 0, 0, 0.000)',wire_width=6)
        pot=['JIN','P12','P9']
        json.dump({'board':{'design_settings':{'rule_severities':{'lib_footprint_issues':'ignore'},'rules':{'min_clearance':.2,'min_track_width':.25,'min_copper_edge_clearance':.25,'min_through_hole_diameter':.3}}},
          'meta':{'filename':nome+'.kicad_pro','version':1},'net_settings':{'classes':[cls('Default',.35,.22),cls('Potenza',.9,.25,1.,.5),cls('RF',WRF,.22)],'meta':{'version':3},
          'netclass_patterns':[{'netclass':'Potenza','pattern':n} for n in pot]+[{'netclass':'RF','pattern':n} for n in rf]}},open(nome+'.kicad_pro','w'),indent=1)
        s.b=p.NewBoard(nome+'.kicad_pcb')
        for i,(x,y) in enumerate([(4,4),(W-4,4),(4,H-4),(W-4,H-4)]): s.add(f'H{i+1}','M3','M3',x,y,0,{}).Reference().SetVisible(False)
    def net(s,n):
        if n not in s.nets: s.nets[n]=p.NETINFO_ITEM(s.b,n); s.b.Add(s.nets[n])
        return s.nets[n]
    def metti(s,f,ref,val,x,y,rot,pins,nota=''):
        f.SetReference(ref); f.SetValue(val); s.b.Add(f); f.SetPosition(V(x,y)); f.SetOrientationDegrees(rot)
        for a in f.Pads():
            if a.GetNumber() in pins: a.SetNet(s.net(pins[a.GetNumber()]))
        f.Value().SetVisible(False); r=f.Reference(); r.SetTextSize(p.VECTOR2I(mm(.8),mm(.8))); r.SetTextThickness(mm(.13)); r.SetLayer(p.F_SilkS)
        s.bom.append((ref,val,nota)); return f
    def add(s,ref,val,k,x,y,rot,pins,nota=''):
        l,n=FP[k]; f=p.FootprintLoad(LIB+l+'.pretty',n); f.SetFPID(p.LIB_ID(l,n))
        if isinstance(pins,str): pins=dict(zip('123456789',pins.split()))
        return s.metti(f,ref,val,x,y,rot,pins,nota)
    def custom(s,ref,val,nome,x,y,pads,pins,linee=(),nota=''):
        """pads: (numero,x,y,larghezza,altezza,foro o None,strato)"""
        f=p.FOOTPRINT(s.b); f.SetFPID(p.LIB_ID('fibra_tv',nome))
        for n,px,py,w,h,d,lay in pads:
            a=p.PAD(f); a.SetNumber(n); a.SetSize(p.VECTOR2I(mm(w),mm(h)))
            if d: a.SetAttribute(p.PAD_ATTRIB_PTH); a.SetShape(p.PAD_SHAPE_CIRCLE if n!='1' else p.PAD_SHAPE_RECT); a.SetDrillSize(p.VECTOR2I(mm(d),mm(d))); a.SetLayerSet(a.PTHMask())
            else:
                a.SetAttribute(p.PAD_ATTRIB_SMD); a.SetShape(p.PAD_SHAPE_RECT); ls=p.LSET()
                for l in ((p.F_Cu,p.F_Mask,p.F_Paste) if lay=='F' else (p.B_Cu,p.B_Mask)): ls.AddLayer(l)
                a.SetLayerSet(ls)
            a.SetPos0(p.VECTOR2I(mm(px),mm(py))); a.SetPosition(p.VECTOR2I(mm(px),mm(py))); f.Add(a)
        for x1,y1,x2,y2 in linee:
            g=p.FP_SHAPE(f); g.SetShape(p.SHAPE_T_SEGMENT); g.SetStart0(p.VECTOR2I(mm(x1),mm(y1))); g.SetEnd0(p.VECTOR2I(mm(x2),mm(y2))); g.SetLayer(p.F_SilkS); g.SetWidth(mm(.15)); g.SetDrawCoord(); f.Add(g)
        return s.metti(f,ref,val,x,y,0,pins,nota)
    def txt(s,t,x,y,size=1,rot=0,lay=None):
        o=p.PCB_TEXT(s.b); o.SetText(t); o.SetPosition(V(x,y)); o.SetLayer(lay or p.F_SilkS); o.SetTextSize(p.VECTOR2I(mm(size),mm(size))); o.SetTextThickness(mm(size*.15)); o.SetTextAngleDegrees(rot)
        if lay==p.B_SilkS: o.SetMirrored(True)
        s.b.Add(o)
    def pista(s,n,*pt,w=WRF):
        for a,z in zip(pt,pt[1:]):
            t=p.PCB_TRACK(s.b); t.SetStart(V(*a)); t.SetEnd(V(*z)); t.SetWidth(mm(w)); t.SetLayer(p.F_Cu); t.SetNet(s.net(n)); t.SetLocked(True); s.b.Add(t)
    def area(s,pts,cu=False,tr=True,lay=(p.B_Cu,)):
        k=p.ZONE(s.b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(cu); k.SetDoNotAllowTracks(tr); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        ls=p.LSET(); [ls.AddLayer(l) for l in lay]; k.SetLayerSet(ls); o=k.Outline(); o.NewOutline(); [o.Append(V(*q)) for q in pts]; s.b.Add(k)
    def zona(s,n,lay,pts,clr,pri=0):
        z=p.ZONE(s.b); z.SetLayer(lay); z.SetNet(s.net(n)); z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.6))
        z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS); z.SetAssignedPriority(pri); o=z.Outline(); o.NewOutline(); [o.Append(V(*q)) for q in pts]; s.b.Add(z); return z
    def scritte(s):
        """Mette ogni sigla nel posto libero piu' vicino al suo componente."""
        bb=lambda o:(lambda r:[v/1e6 for v in(r.GetLeft(),r.GetTop(),r.GetRight(),r.GetBottom())])(o.GetBoundingBox())
        occ=[bb(a) for f in s.b.GetFootprints() for a in f.Pads()]+[bb(d) for d in s.b.GetDrawings() if d.GetLayer()==p.F_SilkS]
        for f in s.b.GetFootprints():
            for g in f.GraphicalItems():
                if g.GetLayer()==p.F_SilkS and g.GetClass()!='MTEXT': occ.append(bb(g))
        for f in s.b.GetFootprints():
            r=f.Reference()
            if not r.IsVisible(): continue
            P=[bb(a) for a in f.Pads()]; x0,y0,x1,y1=min(q[0] for q in P),min(q[1] for q in P),max(q[2] for q in P),max(q[3] for q in P); cx,cy=(x0+x1)/2,(y0+y1)/2
            w=.36*len(f.GetReference())+.1; best=None
            for d in [k*.3 for k in range(0,14)]:
                for X,Y in [(cx,y0-.7-d),(cx,y1+.7+d),(x1+w+.3+d,cy),(x0-w-.3-d,cy),(x1+w+.2+d,y0-.3),(x0-w-.2-d,y0-.3),(x1+w+.2+d,y1+.3),(x0-w-.2-d,y1+.3),(cx+w,y0-.7-d),(cx-w,y0-.7-d),(cx+w,y1+.7+d),(cx-w,y1+.7+d)]:
                    q=[X-w,Y-.5,X+w,Y+.5]
                    if q[0]<OX+.6 or q[1]<OY+.6 or q[2]>OX+W-.6 or q[3]>OY+H-.6: continue
                    if all(q[2]<o[0]-.05 or q[0]>o[2]+.05 or q[3]<o[1]-.05 or q[1]>o[3]+.05 for o in occ): best=q; break
                if best: break
            if best: r.SetPosition(p.VECTOR2I(mm((best[0]+best[2])/2),mm((best[1]+best[3])/2))); r.SetTextAngleDegrees(-f.GetOrientationDegrees()); occ.append(best)
            else: print('sigla senza posto',f.GetReference()); r.SetVisible(False)
    def genera(s):
        s.scritte()
        r=p.PCB_SHAPE(s.b); r.SetShape(p.SHAPE_T_RECT); r.SetStart(V(0,0)); r.SetEnd(V(W,H)); r.SetLayer(p.Edge_Cuts); r.SetWidth(mm(.1)); s.b.Add(r)
        n=s.nome; p.SaveBoard(n+'.kicad_pcb',s.b); b=p.LoadBoard(n+'.kicad_pcb'); assert p.ExportSpecctraDSN(b,n+'.dsn')
        d=open(n+'.dsn').read()   # la massa la fa il piano di rame, le piste RF sono gia' tracciate
        for k in ['GND',*s.rf]: d=re.sub(r'\n    \(net "?%s"?\n\s+\(pins[^)]*\)\n    \)'%re.escape(k),'',d)
        open(n+'.dsn','w').write(d)
        json.dump(s.bom,open(n+'-componenti.json','w'),indent=0,ensure_ascii=False)
def finisci(n,zone=(),via=()):
    b=p.LoadBoard(n+'.kicad_pcb'); s=Scheda.__new__(Scheda); s.b=b; s.net=b.FindNet; src=open(n+'.ses').read()
    res=int(re.search(r'resolution um (\d+)',src).group(1)); u=lambda v:int(round(float(v)/res*1000)); src=src[src.index('(network_out'):]
    fissi={t.GetNetname() for t in b.GetTracks()}
    for blk in re.split(r'\(net ',src)[1:]:
        k=blk.split()[0].strip('"'); nt=b.FindNet(k); assert nt,blk[:40]
        if k in fissi: continue
        for lay,w,pts in re.findall(r'\(path (\S+) (\d+)([\s\d.-]+)\)',blk):
            c=[u(v) for v in pts.split()]; P=[p.VECTOR2I(c[i],-c[i+1]) for i in range(0,len(c),2)]
            for a,z in zip(P,P[1:]):
                t=p.PCB_TRACK(b); t.SetStart(a); t.SetEnd(z); t.SetWidth(u(w)); t.SetLayer(b.GetLayerID(lay)); t.SetNet(nt); b.Add(t)
        for d,h,x,y in re.findall(r'\(via "?Via\[0-1\]_(\d+):(\d+)_um"? (-?[\d.]+) (-?[\d.]+)',blk):
            t=p.PCB_VIA(b); t.SetPosition(p.VECTOR2I(u(x),-u(y))); t.SetWidth(int(d)*1000); t.SetDrill(int(h)*1000); t.SetNet(nt); b.Add(t)
    g=b.FindNet('GND')
    def foro(x,y,d=.6,h=.3):
        t=p.PCB_VIA(b); t.SetPosition(V(x,y)); t.SetWidth(mm(d)); t.SetDrill(mm(h)); t.SetNet(g); b.Add(t)
    for q in via: foro(*q)
    pads=list(b.GetPads()); tr=list(b.GetTracks()); nv=0
    bb=lambda o,c:(lambda r:(r.GetLeft()/1e6-OX-c,r.GetTop()/1e6-OY-c,r.GetRight()/1e6-OX+c,r.GetBottom()/1e6-OY+c))(o.GetBoundingBox())
    occ=[bb(a,.3+(GAP if a.GetNetname() in fissi else .3)) for a in pads]
    for z in zone: occ.append((min(q[0] for q in z[1])-.7,min(q[1] for q in z[1])-.7,max(q[0] for q in z[1] if q[0]<48)+.7,max(q[1] for q in z[1])+.7))
    def libero(x,y):
        if any(q[0]<x<q[2] and q[1]<y<q[3] for q in occ): return False
        for t in tr:
            a,z=t.GetStart(),t.GetEnd(); ax,ay,bx,by=a.x/1e6-OX,a.y/1e6-OY,z.x/1e6-OX,z.y/1e6-OY; L=(bx-ax)**2+(by-ay)**2
            k=0 if L==0 else max(0,min(1,((x-ax)*(bx-ax)+(y-ay)*(by-ay))/L)); dist=math.hypot(x-ax-k*(bx-ax),y-ay-k*(by-ay))
            if dist<t.GetWidth()/2e6+.3+(GAP if t.GetNetname() in fissi else .32): return False
        return True
    ys=[RFY-1.45,RFY+1.45]+[1.3+3.4*i for i in range(15)]; fatti=[]
    for y in ys:
        passo=2.4 if y<RFY+2 and y in ys[:2] else 3.6
        for i in range(int(W/passo)):
            x=1.3+passo*i
            if min(math.hypot(x-a,y-c) for a in(4,W-4) for c in(4,H-4))>6.2 and y<H-1 and x<W-1 and all(math.hypot(x-a,y-c)>1.5 for a,c in fatti) and libero(x,y): foro(x,y); fatti.append((x,y))
    for cx,cy in((4,4),(W-4,4),(4,H-4),(W-4,H-4)): s.area([(cx+3.4*math.cos(i*math.pi/12),cy+3.4*math.sin(i*math.pi/12)) for i in range(24)],True,False,(p.F_Cu,p.B_Cu))
    bordo=[(.4,.4),(W-.4,.4),(W-.4,H-.4),(.4,H-.4)]
    for l in (p.F_Cu,p.B_Cu): s.zona('GND',l,bordo,.25)
    # massa a 0,6 mm dalle piste RF, per avere 75 ohm
    for f in b.GetFootprints():
        if f.GetReference() in ('C17','LED2'): [a.SetZoneConnection(p.ZONE_CONNECTION_FULL) for a in f.Pads() if a.GetNetname()=='GND']
        if f.GetFPIDAsString().endswith('F_BordoScheda'): [a.SetZoneConnection(p.ZONE_CONNECTION_FULL) for a in f.Pads() if a.GetNumber()=='2']
    for k,pts in zone: 
        z=s.zona(k,p.F_Cu,pts,.3,1); z.SetPadConnection(p.ZONE_CONNECTION_FULL)
    for t in tr:
        if t.GetNetname() in fissi and t.GetLayer()==p.F_Cu:
            a,z=t.GetStart(),t.GetEnd(); q=WRF/2+GAP; x0,x1=sorted((a.x/1e6-OX,z.x/1e6-OX)); y0,y1=sorted((a.y/1e6-OY,z.y/1e6-OY)); w=t.GetWidth()/2e6+GAP
            ex,ey=(0,w) if y0==y1 else (w,0); s.area([(x0-ex,y0-ey),(x1+ex,y0-ey),(x1+ex,y1+ey),(x0-ex,y1+ey)],True,False,(p.F_Cu,))
    p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard(n+'.kicad_pcb',b); b=p.LoadBoard(n+'.kicad_pcb'); b.BuildConnectivity()
    p.WriteDRCReport(b,n+'-drc.txt',p.EDA_UNITS_MILLIMETRES,True)
    print(n,'non collegati:',b.GetConnectivity().GetUnconnectedCount(False),'fori di massa:',len(fatti)+len(via)); print(re.sub(r'(?m)^\s+Rule.*\n','',open(n+'-drc.txt').read())[:3500])
    o='/tmp/gerber-'+n; os.makedirs(o,exist_ok=True); [os.remove(f) for f in glob.glob(o+'/*')]; q=dict(check=True,stdout=subprocess.DEVNULL)
    subprocess.run(['kicad-cli','pcb','export','gerbers','-o',o+'/','-l','F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Paste,Edge.Cuts','--subtract-soldermask',n+'.kicad_pcb'],**q)
    subprocess.run(['kicad-cli','pcb','export','drill','-o',o+'/','--excellon-separate-th',n+'.kicad_pcb'],**q)
    subprocess.run(['kicad-cli','pcb','export','pos','-o',o+'/'+n+'-posizioni.csv','--format','csv','--units','mm',n+'.kicad_pcb'],**q)
    with zipfile.ZipFile(n+'-gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(o+'/*')): z.write(f,os.path.basename(f))
# connettore F a bordo scheda: piazzole larghe per accettare marche diverse. lato=1 a sinistra, -1 a destra
def conn_f(s,ref,val,x,lato,pin):
    P=[('1',lato*2.4,0,4,1.6,None,'F')]+[('2',lato*2.4,sy*4.6,4,3.6,None,l) for sy in(-1,1) for l in 'FB']
    return s.custom(ref,val,'F_BordoScheda',x,RFY,P,{'1':pin,'2':'GND'},nota='Connettore F femmina 75 ohm, montaggio a bordo scheda da 1,6 mm')
def modulo(s,ref,val,x,y,lato,pins,nota):
    """Modulo ottico coassiale con fibra: 4 reofori in linea e flangia con viti M2. lato=1: fibra a destra."""
    q=[(-3.81+2.54*i) for i in range(4)] if len(pins)==4 else [-2.54,0,2.54]
    P=[(n,0,py,1.5,1.5,.8,'') for (n,_),py in zip(pins,q)]+[('M',lato*6,sy*6.35,4,4,2.4,'') for sy in(-1,1)]
    a,c=sorted((lato*4,lato*8)); L=[(a,-4.1,a,4.1),(c,-4.1,c,4.1)]
    return s.custom(ref,val,'Modulo_Ottico_Flangia',x,y,P,{**dict(pins),'M':'GND'},L,nota)
def alimentazione(s,r0,c0):
    """Ingresso 12 V con protezione dall'inversione e regolatore a 9 V. Uguale sulle due schede."""
    R=lambda i:f'R{r0+i}'; C=lambda i:f'C{c0+i}'
    s.add('J3','12 V CC 1 A','JACK',14,36,0,{'1':'JIN','2':'GND','3':'GND'},'Presa 5,5 x 2,1 mm, positivo al centro')
    s.add('D3','SS14','SMA',20.8,33.6,180,'P12 JIN','Schottky 1 A, protezione da polarita\' invertita')
    s.add(C(0),'10u 25V','C12',25.5,37.5,270,'P12 GND','X7R 1206')
    s.add('U3','NCP1117DTADJ','DPAK',35,38,0,{'1':'ADJ','2':'P9','3':'P12'},'Regolatore LDO, contenitore DPAK')
    s.add(R(0),'120','R8',33,30.2,180,'P9 ADJ','1% 0805'); s.add(R(1),'750','R8',28.3,30.2,180,'ADJ GND','1% 0805')
    s.add(C(1),'22u 16V','C12',43.3,35,0,'P9 GND','X7R 1206')
    s.add('LED1','verde','LED',20.5,46,0,'GND LG','0805, alimentazione presente'); s.add(R(2),'3k3','R8',25.5,46,0,'LG P9','0805')
    s.txt('12V = 1A',13,43.2,.9); s.txt('ON',16.8,46,.9)
ZP9=('P9',[(32,33.6),(42.6,33.6),(42.6,36.6),(45.6,36.6),(45.6,39),(48.3,39),(48.3,40),(45.6,40),(45.6,48.4),(31,48.4),(31,43),(32,42)])
