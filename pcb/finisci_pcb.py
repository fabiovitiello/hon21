"""Importa le piste, aggiunge il piano di massa, controlla (DRC) ed esporta i Gerber."""
import pcbnew as p, os, re, subprocess, glob, zipfile
mm=p.FromMM; V=lambda x,y:p.VECTOR2I(mm(x+50),mm(y+50))
b=p.LoadBoard('allarme.kicad_pcb')
for t in list(b.GetTracks()): b.Delete(t)
for z in list(b.Zones()): b.Delete(z)
ses=open('allarme.ses').read(); ses=ses[ses.index('(network_out'):]
res=int(re.search(r'resolution um (\d+)',open('allarme.ses').read()).group(1)); u=lambda v:int(round(float(v)/res*1000))
for blk in re.split(r'\(net ',ses)[1:]:
    n=b.FindNet(blk.split()[0].strip('"')); assert n,blk[:40]
    for lay,w,pts in re.findall(r'\(path (\S+) (\d+)([\s\d.-]+)\)',blk):
        c=[u(v) for v in pts.split()]; P=[p.VECTOR2I(c[i],-c[i+1]) for i in range(0,len(c),2)]
        for a,z in zip(P,P[1:]):
            t=p.PCB_TRACK(b); t.SetStart(a); t.SetEnd(z); t.SetWidth(u(w)); t.SetLayer(b.GetLayerID(lay)); t.SetNet(n); b.Add(t)
    for d,h,x,y in re.findall(r'\(via "?Via\[0-1\]_(\d+):(\d+)_um"? (-?[\d.]+) (-?[\d.]+)',blk):
        t=p.PCB_VIA(b); t.SetPosition(p.VECTOR2I(u(x),-u(y))); t.SetWidth(int(d)*1000); t.SetDrill(int(h)*1000); t.SetNet(n); b.Add(t)
for l in (p.F_Cu,p.B_Cu):
    z=p.ZONE(b); z.SetLayer(l); z.SetNet(b.FindNet('GND')); z.SetLocalClearance(mm(.4)); z.SetMinThickness(mm(.3))
    z.SetThermalReliefGap(mm(.4)); z.SetThermalReliefSpokeWidth(mm(.8)); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
    o=z.Outline(); o.NewOutline()
    for x,y in((.6,.6),(99.4,.6),(99.4,89.4),(.6,89.4)): o.Append(V(x,y))
    b.Add(z)
import math
for cx,cy in((4.5,4.5),(95.5,4.5),(4.5,85.5),(95.5,85.5)):  # niente rame sotto le viti
    k=p.ZONE(b); k.SetIsRuleArea(True); k.SetDoNotAllowCopperPour(True); k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    ls=p.LSET(); ls.AddLayer(p.F_Cu); ls.AddLayer(p.B_Cu); k.SetLayerSet(ls); o=k.Outline(); o.NewOutline()
    for i in range(24): o.Append(V(cx+3.8*math.cos(i*math.pi/12),cy+3.8*math.sin(i*math.pi/12)))
    b.Add(k)
p.ZONE_FILLER(b).Fill(b.Zones()); p.SaveBoard('allarme.kicad_pcb',b)
b=p.LoadBoard('allarme.kicad_pcb'); b.BuildConnectivity()
print('non collegati:',b.GetConnectivity().GetUnconnectedCount(False),'piste:',len(b.GetTracks()))
p.WriteDRCReport(b,'drc.txt',p.EDA_UNITS_MILLIMETRES,True)
os.makedirs('gerber',exist_ok=True)
for f in glob.glob('gerber/*'): os.remove(f)
subprocess.run(['kicad-cli','pcb','export','gerbers','-o','gerber/','-l','F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts','--subtract-soldermask','allarme.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['kicad-cli','pcb','export','drill','-o','gerber/','--excellon-separate-th','allarme.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
with zipfile.ZipFile('allarme-gerber.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(glob.glob('gerber/*')): z.write(f,os.path.basename(f))
