"""Legge le reti dalle piazzole di allarme.kicad_pcb, collega ai morsetti pannello e celle, simula con ngspice."""
import pcbnew as p, subprocess, re
b=p.LoadBoard('allarme.kicad_pcb'); P={}
for f in b.GetFootprints():
    for a in f.Pads():
        n=a.GetNetname(); P[f.GetReference(),a.GetNumber()]='0' if n=='GND' else n or f'nc_{f.GetReference()}_{a.GetNumber()}'
g=lambda r,*k:' '.join(P[r,str(i)] for i in k)
def deck(vb,cella=None,test=None,s1=1,rc=100,bf=40,lamp=1200,rotto=(),eol=47e3,umido=None,corto=0,ri=1.0,kref=1.0,tran='.5m 6'):
    L=['scheda allarme','* da pcb',f'VB {g("J1",1)} 0 {vb}',f'RS {g("J2",14,13)} {.02 if s1 else 1e9}',f'RF {g("F1",1,2)} .1']
    assert P['J1','2']=='0' and P['J1','8']=='0'
    for r,v in dict(R1=820,R3=.01,R20=47e3*kref,R21=1800,R22=1500,**{f'R{i}':3300 for i in range(16,20)},**{f'R{i}':3300 for i in (4,5,6,7,12,13,14,15)},**{f'R{i}':4700 for i in range(8,12)}).items(): L.append(f'{r} {g(r,1,2)} {v}')
    for r,v in dict(C1='100u',C2='100u',C4='220u',C5='220u',C6='220u',C7='220u').items(): L.append(f'{r} {g(r,1,2)} {v}')
    L.append(f'D7 {g("D7",2,1)} D4007')           # piazzola 1 = catodo
    L+=[f'D6 {g("D6",2,1)} DTVS',f'DZ1 {g("DZ1",2,1)} DZ12',f'DZ2 {g("DZ2",2,1)} DZ12',f'DG {g("J2",16,15)} LEDG']
    L+=[f'D{i} {g(f"D{i}",2,1)} LEDR' for i in range(8,12)]                    # piazzola 1 = catodo
    for o,n,q in ((2,4,5),(1,6,7),(14,8,9),(13,10,11)): L.append(f'SC{o} {g("U2",o,12,n,q)} CMP')   # LM339: uscita chiusa a massa se IN- > IN+
    L.append(f'RQ {g("U2",3,12)} 8k')
    for c,q in enumerate([(3,4),(5,6),(9,10),(11,12)],1):
        if c not in rotto: L.append(f'REOL{c} {g("J1",*q)} {eol}')               # resistenza nel galleggiante
    if umido: L.append(f'RUM {g("J1",3,4)} {umido}')
    if corto: L.append(f'RCO {g("J1",4,2)} 1')
    for i in range(1,9): L.append(f'XU{i} {g("U1",i,19-i,10,9)} DARL')         # ULN2803A: ingresso n, uscita 19-n, COM 10, massa 9
    L+=['.subckt DARL i o com e',f'RI i b {2700*ri}',f'R1 b x {7200*ri}',f'R2 x e {3000*ri}','QA o b x QU','QB o x e QU','DC o com D4007','DS e o D4007','.ends',f'.model QU NPN(IS=1e-14 BF={bf} VAF=100 IKF=1 RC=.5)']
    L+=[f'RK {g("K1","A1","A2")} 900',f'SK {g("K1",11,14)} {g("K1","A1","A2")} SW',f'RBZ {g("J2",1,2)} 2k',f'RSIR {g("J1",7,8)} 100']
    for i in range(4): L.append(f'RL{i} {g("J2",12)} {g("J2",11-i)} {lamp}')      # LP+, LP1..LP4
    for c in ([cella] if isinstance(cella,int) else cella or []): L.append(f'RC{"" if c==1 else c} {g("J1",*[(3,4),(5,6),(9,10),(11,12)][c-1])} {rc}')
    if test: L.append(f'RT {g("J2",7,7-test)} 1')                              # Tcom, T1..T4
    L+=['.model D4007 D(IS=7n N=1.8 RS=.034 BV=1000)','.model DTVS D(IS=1n BV=36 IBV=1m)','.model DZ12 D(IS=1n N=1.5 BV=12 IBV=10m RS=5)','.model LEDR D(IS=1e-18 N=2 RS=5)','.model LEDG D(IS=1e-19 N=2 RS=5)','.model CMP SW(VT=0 VH=.002 RON=60 ROFF=1e9)','.model SW SW(VT=10 VH=7.5 RON=.05 ROFF=1e9)',
        '.control',f'tran {tran}','let i=length(time)-1']
    k=g('K1','A1','A2').split()
    q={**{f'L{i+1}':f'v({P["J2","12"]})-v({P["J2",str(11-i)]})' for i in range(4)},'bobina':f'v({k[0]})-v({k[1]})','sirena':f'v({P["J1","7"]})','v11':f'v({g("DZ1",1)})',**{f'U{i+1}':f'v({P["U1",str(2*i+1)]})' for i in range(4)},**{f'F{i+1}':f'(v({P["D"+str(8+i),"1"]})-v({P["U2",o]}))/3.3' for i,o in enumerate(('2','1','14','13'))}}
    q={n:e.replace('v(0)','0') for n,e in q.items()}
    L+=[f'let x_{n}={e}\necho RIS {n} $&x_{n}[i]' .replace(f'$&x_{n}[i]',f'"$&r_{n}"').replace(f'\necho',f'\nlet r_{n}=x_{n}[i]\necho') for n,e in q.items()]
    L+=['quit','.endc','.end']; o=subprocess.run(['ngspice','-b','/dev/stdin'],input='\n'.join(L),capture_output=True,text=True).stdout
    r={n:float(v) for n,v in re.findall(r'RIS (\w+) (\S+)',o)}
    assert len(r)==15,o[-1500:]
    return r
from concurrent.futures import ThreadPoolExecutor
prove=[]
def prova(nome,attesa,guasto=(),**k): prove.append((nome,attesa,list(guasto),k))
prova('riposo',[],vb=24)
for i in 1,2,3,4: prova(f'cella {i}',[i],vb=24,cella=i); prova(f'TEST {i}',[i],vb=24,test=i); prova(f'cavo {i} interrotto',[],[i],vb=24,rotto=(i,))
for v in 21,28.8: prova(f'cella 1 a {v} V',[1],vb=v,cella=1); prova(f'riposo a {v} V',[],vb=v); prova(f'cavo 1 rotto a {v} V',[],[1],vb=v,rotto=(1,))
prova('contatto 2 kohm',[1],vb=24,cella=1,rc=2e3); prova('cavo umido 47 kohm',[],vb=24,umido=47e3); prova('cavo umido 20 kohm',[],vb=24,umido=20e3)
prova('quattro celle',[1,2,3,4],vb=24,cella=(1,2,3,4))
prova('4 celle, ULN debole',[1,2,3,4],vb=24,cella=(1,2,3,4),bf=32); prova('quattro celle a 21 V',[1,2,3,4],vb=21,cella=(1,2,3,4))
prova('S1 aperto, cella 1',[],vb=24,cella=1,s1=0)
prova('due celle',[2,4],vb=24,cella=2,test=4)
prova('cavo 1 rotto, cella 3',[3],[1],vb=24,cella=3,rotto=(1,)); prova('tre cavi rotti, cella 4',[4],[1,2,3],vb=21,cella=4,rotto=(1,2,3))
prova('comune in corto a 0 V',[],[1,2,3,4],vb=24,corto=1)
prova('rotto, perdita 100k',[],[1],vb=24,rotto=(1,),umido=1e5)
prova('tolleranze sfavorevoli',[],vb=24,ri=.7,eol=48e3,kref=.9); prova('idem, cavo rotto',[],[1],vb=24,ri=1.3,kref=1.1,rotto=(1,),umido=1e5)
if __name__=='__main__':
    ok=True
    with ThreadPoolExecutor(4) as e: ris=list(e.map(lambda q:deck(**q[3]),prove))
    for (nome,attesa,guasto,k),r in zip(prove,ris):
        acc=[i for i in range(1,5) if r[f'L{i}']>18]; led=[i for i in range(1,5) if r[f'F{i}']>1]
        buono=acc==attesa and led==guasto and (r['sirena']>18)==bool(attesa) and all(r[f'U{i}']>=(2.0 if i in attesa else 0) for i in range(1,5)); ok&=buono  # carico 25 mA per canale; la scheda tecnica chiede 2,4 V a 200 mA
        print('OK ' if buono else 'ERR',f'{nome:24} spie {acc!s:12} guasto {led!s:12} bobina {r["bobina"]:4.1f} V  comune {r["v11"]:4.1f} V  ingressi U1 {"/".join("%.1f"%r[f"U{i}"] for i in range(1,5))} V  LED {"/".join("%.1f"%r[f"F{i}"] for i in range(1,5))} mA')
    print(len(prove),'prove:','TUTTO OK' if ok else 'ERRORI')
