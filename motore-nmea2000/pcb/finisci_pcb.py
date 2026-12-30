"""Importa le piste da motore.ses, aggiunge i piani di massa (motore e rete, separati), controlla (DRC) ed esporta i Gerber."""
import pcbnew as p, os, re, subprocess, glob, zipfile, math
mm=p.FromMM; V=lambda x,y:p.VECTOR2I(mm(x+50),mm(y+50))
b=p.LoadBoard('motore.kicad_pcb')
for t in list(b.GetTracks()): b.Delete(t)
for z in list(b.Zones()):
    if not z.GetIsRuleArea() or z.GetDoNotAllowTracks()==False: b.Delete(z)
s=open('motore.ses').read(); res=int(re.search(r'resolution um (\d+)',s).group(1)); s=s[s.index('(network_out'):]; u=lambda v:int(round(float(v)/res*1000))
for blk in re.split(r'\(net ',s)[1:]:
    n=b.FindNet(blk.split()[0].strip('"')); assert n,blk[:40]
    for lay,w,pts in re.findall(r'\(path (\S+) (\d+)([\s\d.-]+)\)',blk):
        c=[u(v) for v in pts.split()]; P=[p.VECTOR2I(c[i],-c[i+1]) for i in range(0,len(c),2)]
        for a,z in zip(P,P[1:]):
            t=p.PCB_TRACK(b); t.SetStart(a); t.SetEnd(z); t.SetWidth(u(w)); t.SetLayer(b.GetLayerID(lay)); t.SetNet(n); b.Add(t)
    for d,h,x,y in re.findall(r'\(via "?Via\[0-1\]_(\d+):(\d+)_um"? (-?[\d.]+) (-?[\d.]+)',blk):
        t=p.PCB_VIA(b); t.SetPosition(p.VECTOR2I(u(x),-u(y))); t.SetWidth(int(d)*1000); t.SetDrill(int(h)*1000); t.SetNet(n); b.Add(t)
MOT=((.6,.6),(108.5,.6),(108.5,30.3),(117.3,39),(149.4,39),(149.4,99.4),(.6,99.4)); RETE=((115.5,.6),(149.4,.6),(149.4,35.5),(119.2,35.5),(115.5,31.8))
for n,o_ in (('GND',MOT),('GNDN',RETE)):
    for l in (p.F_Cu,p.B_Cu):
        z=p.ZONE(b); z.SetLayer(l); z.SetNet(b.FindNet(n)); z.SetLocalClearance(mm(.35)); z.SetMinThickness(mm(.3))
        z.SetThermalReliefGap(mm(.4)); z.SetThermalReliefSpokeWidth(mm(.8)); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
        o=z.Outline(); o.NewOutline(); [o.Append(V(x,y)) for x,y in o_]; b.Add(z)
for cx,cy in((4.5,4.5),(145.5,4.5),(4.5,95.5),(145.5,95.5)):  # niente rame sotto le viti
    k=p.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    ls=p.LSET(); ls.AddLayer(p.F_Cu); ls.AddLayer(p.B_Cu); k.SetLayerSet(ls); o=k.Outline(); o.NewOutline()
    for i in range(24): o.Append(V(cx+3.8*math.cos(i*math.pi/12),cy+3.8*math.sin(i*math.pi/12)))
    b.Add(k)
for r in('JP7','C15'): b.FindFootprintByReference(r).FindPadByNumber('2').SetZoneConnection(p.ZONE_CONNECTION_FULL)  # un solo raggio termico: collegate piene
p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard('motore.kicad_pcb',b)
b=p.LoadBoard('motore.kicad_pcb'); b.BuildConnectivity()
print('non collegati:',b.GetConnectivity().GetUnconnectedCount(False),'piste:',len(b.GetTracks()))
p.WriteDRCReport(b,'drc.txt',p.EDA_UNITS_MILLIMETRES,True)
os.makedirs('gerber',exist_ok=True)
for f in glob.glob('gerber/*'): os.remove(f)
subprocess.run(['kicad-cli','pcb','export','gerbers','-o','gerber/','-l','F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Paste,Edge.Cuts','--subtract-soldermask','motore.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['kicad-cli','pcb','export','drill','-o','gerber/','--excellon-separate-th','motore.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
with zipfile.ZipFile('motore-gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('gerber/*')): z.write(f,os.path.basename(f))
