"""Legge le reti dalle piazzole di allarme.kicad_pcb, collega ai morsetti pannello e celle, simula con ngspice."""
import pcbnew as p, subprocess, re
b=p.LoadBoard('allarme.kicad_pcb'); P={}
for f in b.GetFootprints():
    for a in f.Pads():
        n=a.GetNetname(); P[f.GetReference(),a.GetNumber()]='0' if n=='GND' else n or f'nc_{f.GetReference()}_{a.GetNumber()}'
g=lambda r,*k:' '.join(P[r,str(i)] for i in k)
def deck(vb,cella=None,test=None,pos=.5,s1=1,rc=100):
    L=['scheda allarme','* da pcb',f'VB {g("J1",1)} 0 {vb}',f'RS {g("J2",14,13)} {.02 if s1 else 1e9}',f'RF {g("F1",1,2)} .1']
    assert P['J1','2']=='0' and P['J1','8']=='0'
    for r,v in dict(R1=820,R2=220,R3=47,R4=4700,R5=4700,R6=4700,R7=4700,R8=10000,R9=10000,R10=10000,R11=10000).items(): L.append(f'{r} {g(r,1,2)} {v}')
    for r,v in dict(C1='100u',C2='100u',C3='22u',C4='100u',C5='100u',C6='100u',C7='100u').items(): L.append(f'{r} {g(r,1,2)} {v}')
    for i in(1,2,3,4,5,7): L.append(f'D{i} {g(f"D{i}",2,1)} D4007')           # piazzola 1 = catodo
    L+=[f'D6 {g("D6",2,1)} DTVS',f'DZ1 {g("DZ1",2,1)} DZ12']
    for i in range(1,9): L.append(f'Q{i} {g(f"Q{i}",3,2,1)} QN')               # 2N1711: 1 E, 2 B, 3 C
    L.append(f'Q9 {g("Q9",2,1,3)} QP')                                         # TIP31C: 1 B, 2 C, 3 E
    L+=[f'RVA {g("RV1",3,2)} {5000*(1-pos)+1}',f'RVB {g("RV1",2,1)} {5000*pos+1}']
    L+=[f'RK {g("K1","A1","A2")} 900',f'SK {g("K1",11,14)} {g("K1","A1","A2")} SW',f'RBZ {g("J2",1,2)} 2k',f'RSIR {g("J1",7,8)} 100']
    for i in range(4): L.append(f'RL{i} {g("J2",12)} {g("J2",11-i)} 192')      # LP+, LP1..LP4
    for c in ([cella] if isinstance(cella,int) else cella or []): L.append(f'RC{"" if c==1 else c} {g("J1",*[(3,4),(5,6),(9,10),(11,12)][c-1])} {rc}')
    if test: L.append(f'RT {g("J2",7,7-test)} 1')                              # Tcom, T1..T4
    L+=['.model D4007 D(IS=7n N=1.8 RS=.034 BV=1000)','.model DTVS D(IS=1n BV=36 IBV=1m)','.model DZ12 D(IS=1n N=1.5 BV=12 IBV=10m RS=5)',
        '.model QN NPN(IS=1e-14 BF=100 VAF=100 IKF=.5 RB=5 RC=.8)','.model QP NPN(IS=1e-12 BF=60 VAF=100 IKF=4)','.model SW SW(VT=10 VH=7.5 RON=.05 ROFF=1e9)',
        '.control','tran .5m 1.5','let i=length(time)-1']
    k=g('K1','A1','A2').split()
    q={**{f'L{i+1}':f'v({P["J2","12"]})-v({P["J2",str(11-i)]})' for i in range(4)},'bobina':f'v({k[0]})-v({k[1]})','sirena':f'v({P["J1","7"]})','v11':f'v({g("Q9",3)})'}
    q={n:e.replace('v(0)','0') for n,e in q.items()}
    L+=[f'let x_{n}={e}\necho RIS {n} $&x_{n}[i]' .replace(f'$&x_{n}[i]',f'"$&r_{n}"').replace(f'\necho',f'\nlet r_{n}=x_{n}[i]\necho') for n,e in q.items()]
    L+=['quit','.endc','.end']; o=subprocess.run(['ngspice','-b','/dev/stdin'],input='\n'.join(L),capture_output=True,text=True).stdout
    r={n:float(v) for n,v in re.findall(r'RIS (\w+) (\S+)',o)}
    assert len(r)==7,o[-1500:]
    return r
ok=True
def prova(nome,attesa,**k):
    global ok; r=deck(**k); acc=[i for i in range(1,5) if r[f'L{i}']>18]; buono=acc==attesa and (r['sirena']>18)==bool(attesa); ok&=buono
    print('OK ' if buono else 'ERR',f'{nome:22} spie {acc!s:5} bobina {r["bobina"]:5.1f} V  sirena {r["sirena"]:4.1f} V  stabilizzata {r["v11"]:4.1f} V')
prova('riposo',[],vb=24)
for i in 1,2,3,4: prova(f'cella {i}',[i],vb=24,cella=i); prova(f'TEST {i}',[i],vb=24,test=i)
for v in 21,28.8: prova(f'cella 1 a {v} V',[1],vb=v,cella=1); prova(f'riposo a {v} V',[],vb=v)
prova('contatto 5 kohm',[1],vb=24,cella=1,rc=5e3); prova('cavo umido 47 kohm',[],vb=24,cella=1,rc=47e3)
prova('quattro celle',[1,2,3,4],vb=24,cella=(1,2,3,4))
prova('trimmer 1,1 V, cella 1',[],vb=24,cella=1,pos=.1); prova('trimmer 2,8 V, cella 1',[1],vb=24,cella=1,pos=.25)
prova('S1 aperto, cella 1',[],vb=24,cella=1,s1=0)
prova('due celle',[2,4],vb=24,cella=2,test=4)
def tempi():
    s0=subprocess.run
    cap={}
    def spia(*a,**k):
        t=k['input'].replace(f'RC {g("J1",3,4)} 100',f'SC {g("J1",3,4)} ct 0 SC\nVT ct 0 PULSE(1 0 1 1u 1u 5 10)\n.model SC SW(VT=.5 RON=100 ROFF=1e9)')
        t=t.replace('quit\n',f"meas tran toff when v({P['J1','7']})=12 fall=1\nmeas tran iall find i(vb) at=.9\nmeas tran irip find i(vb) at=1.45\nquit\n")
        r=s0(['ngspice','-b','/dev/stdin'],input=t,capture_output=True,text=True); cap['o']=r.stdout; return r
    subprocess.run=spia; deck(24,1); subprocess.run=s0
    v={n:float(x) for n,x in re.findall(r'(toff|iall|irip)\s+=\s+(\S+)',cap['o'])}
    print(f'rilascio rele {1000*(v["toff"]-1):.0f} ms; allarme {-1000*v["iall"]:.0f} mA (di cui 240 mA per la sirena di prova da 100 ohm); riposo {-1000*v["irip"]:.1f} mA')
tempi()
print('TUTTO OK' if ok else 'ERRORI')
