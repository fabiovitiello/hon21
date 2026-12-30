# Scrive ren/pads.json: posizione delle piazzole, letta dal progetto KiCad
import pcbnew as p,json,os
q=os.path.dirname(os.path.abspath(__file__));b=p.LoadBoard(q+'/../pcb/allarme.kicad_pcb');m=p.ToMM
json.dump({f.GetReference():[[a.GetNumber(),m(a.GetPosition().x)-100,95-m(a.GetPosition().y),m(min(a.GetSize())),m(a.GetDrillSize().x)] for a in f.Pads()] for f in b.GetFootprints()},open(os.environ['LAVORO']+'/ren/pads.json','w'))
