#!/bin/sh
# Prepara $LAVORO/ren (texture e piazzole) dal progetto KiCad. Uso: LAVORO=/cartella sh prepara.sh
set -e; Q=$(cd "$(dirname "$0")" && pwd); K=$Q/../pcb/pulsantiera.kicad_pcb; mkdir -p "$LAVORO/ren"
for l in F.Cu F.Mask F.SilkS B.Cu B.Mask; do kicad-cli pcb export svg -l $l,Edge.Cuts --black-and-white --page-size-mode 2 --exclude-drawing-sheet -o "$LAVORO/L$l.svg" "$K" >/dev/null; done
/usr/bin/python3 - "$K" <<'P'
import pcbnew as p,json,os,sys
b=p.LoadBoard(sys.argv[1]);m=p.ToMM
json.dump({f.GetReference():[[a.GetNumber(),m(a.GetPosition().x)-130,97-m(a.GetPosition().y),m(min(a.GetSize())),m(a.GetDrillSize().x)] for a in f.Pads()] for f in b.GetFootprints()},open(os.environ['LAVORO']+'/ren/pads.json','w'))
P
node "$Q/texture.js"; python3 "$Q/../../foto/texture.py"
