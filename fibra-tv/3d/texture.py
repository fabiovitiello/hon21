"""Dalle schede KiCad ricava posizioni dei componenti e immagini delle due facce. Uso: python3 texture.py CARTELLA_LAVORO"""
import sys, json, subprocess, os, re
import pcbnew as p
D=sys.argv[1]; Q=os.path.dirname(os.path.abspath(__file__)); K=40   # punti per mm
for n in('tx','rx'):
    b=p.LoadBoard(f'{Q}/../pcb/{n}.kicad_pcb'); o=[]
    for f in b.GetFootprints():
        c=f.GetPosition(); o.append(dict(ref=f.GetReference(),val=f.GetValue(),fp=f.GetFPIDAsString().split(':')[1],x=c.x/1e6-50,y=c.y/1e6-50,rot=f.GetOrientationDegrees(),
          pads=[[a.GetNumber(),a.GetPosition().x/1e6-50,a.GetPosition().y/1e6-50,a.GetDrillSize().x/1e6] for a in f.Pads()]))
    json.dump(o,open(f'{D}/{n}.json','w'))
    fori=[[t.GetPosition().x/1e6-50,t.GetPosition().y/1e6-50,t.GetDrill()/1e6] for t in b.GetTracks() if t.GetClass()=='PCB_VIA']+[q[1:] for f in o for q in f['pads'] if q[3]]
    json.dump(fori,open(f'{D}/{n}-fori.json','w'))
    for l in('F.Cu','F.Mask','F.SilkS','B.Cu','B.Mask','B.SilkS'):
        subprocess.run(['kicad-cli','pcb','export','svg','-l',l,'--black-and-white','--page-size-mode','2','--exclude-drawing-sheet','-o',f'{D}/{n}-{l}.svg',f'{Q}/../pcb/{n}.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
open(D+'/r.js','w').write('''const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();await Promise.all(process.argv.slice(3).map(async k=>{const p=await b.newPage({viewport:{width:3600,height:2000}});
await p.setContent('<body style="margin:0;background:#fff">'+fs.readFileSync(process.argv[2]+'/'+k+'.svg','utf8').replace(/^[^]*?<svg/,'<svg').replace(/width="[^"]*"/,'width="3600"').replace(/height="[^"]*"/,'height="2000"').replace(/viewBox="[^"]*"/,'viewBox="0 0 90 50"'));await p.screenshot({path:process.argv[2]+'/'+k+'.png'});await p.close()}));await b.close()})()''')
subprocess.run(['node',D+'/r.js',D]+[f'{n}-{l}' for n in('tx','rx') for l in('F.Cu','F.Mask','F.SilkS','B.Cu','B.Mask','B.SilkS')],check=True)
