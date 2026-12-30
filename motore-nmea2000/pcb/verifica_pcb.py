"""Costruisce il circuito dalle piazzole e dai valori di motore.kicad_pcb e lo simula con ngspice.
Uso: python3 verifica_pcb.py > verifica.txt"""
import pcbnew as p, subprocess, re, sys
from concurrent.futures import ThreadPoolExecutor
b=p.LoadBoard('motore.kicad_pcb'); P={}; VAL={}
for f in b.GetFootprints():
    r=f.GetReference(); VAL[r]=f.GetValue()
    for a in f.Pads():
        if a.GetNumber(): P[r,a.GetNumber()]=a.GetNetname()
ok=True
def dico(buono,nome,testo=''):
    global ok; ok&=bool(buono); print('OK ' if buono else 'ERR',f'{nome:44}',testo)
# --- 1. piedinature attese (schede tecniche; ESP32-DevKitC V4) contro le reti della scheda
att={'U2':dict(zip(map(str,range(1,17)),'D1 D2 D3 D4 D5 D6 BATM VPM GND CS1 MOSI MISO SCK GND 3V3A 3V3A'.split())),
 'U3':dict(zip(map(str,range(1,17)),'E1 E2 E3 E4 E5 E6 GND GND GND CS2 MOSI MISO SCK GND 3V3A 3V3A'.split())),
 'U4':{'1':'RPM','2':'WN','3':'VH','4':'GND','5':'GND','6':'VR','7':'','8':'5V'},
 'U5':dict(zip(map(str,range(1,9)),'3V3 CRX CTX GND GNDN CANL CANH 5VN'.split())),
 'U1':{'1':'3V3A','2':'GND','3':'5V'},'U6':{'1':'5VN','2':'GNDN','3':'N12'},'PS1':{'1':'V24','2':'GND','3':'5V'},
 'J5':{**{str(i):'' for i in range(1,20)},'1':'3V3','5':'RPM','7':'LATO','9':'LEDT','14':'GND','19':'5V'},
 'J6':{**{str(i):'' for i in range(1,20)},'1':'GND','2':'MOSI','3':'CTX','6':'CRX','7':'GND','8':'MISO','9':'SCK','10':'CS1','11':'CS2'}}
for r,m in att.items(): dico(all(P[r,k]==v for k,v in m.items()),f'piedinatura {r} {VAL[r]}')
rete={'GNDN','NETS','NA','N12','5VN','CANH','CANL'}
mist=[f.GetReference() for f in b.GetFootprints() if f.GetReference()!='U5' and len({a.GetNetname() in rete for a in f.Pads() if a.GetNetname()})>1]
dico(not mist,'solo U5 unisce lato motore e lato rete',str(mist) if mist else '')
# --- 2. simulazione
def ohm(v):
    m=re.match(r'(\d+)([k]?)(\d*)',v); return (float(m[1])+(float('.'+m[3]) if m[3] else 0))*(1e3 if m[2] else 1)
def far(v):
    m=re.match(r'([\d,]+)(n|u)F',v); return m[1].replace(',','.')+m[2]
MOD={'1N4007':'D4007','P6KE36A':'DTVS','1N5819':'DSCH','1N4148':'D4148'}
def sim(extra,mis,modo='D',vb=24,tran='1m 400m 300m'):
    """modo: una lettera per canale S1-S6 (D diretto, S strumento). mis: nomi -> espressioni."""
    m=(modo*6)[:6]; q=lambda n:'0' if n=='GND' else 'n'+n.lower()
    L=['motore','.save all',f'VB nin24 0 {vb}','V5 n5v 0 5','V33 n3v3 0 3.3','VA nreg 0 3.3','RVA nreg n3v3a .2','RWX nw 0 1meg']
    L.append(f'RF {q(P["F1","1"])} {q(P["F1","2"])} .3')
    for r,v in VAL.items():
        if (r,'1') not in P or (r,'2') not in P: continue
        a,z=P[r,'1'],P[r,'2']
        if a in rete or z in rete: continue
        if re.match(r'R\d',r): L.append(f'{r} {q(a)} {q(z)} {ohm(v)}')
        elif re.match(r'C\d',r) and a!='5V': L.append(f'{r} {q(a)} {q(z)} {far(v)}')
        elif v in MOD: L.append(f'{r} {q(z)} {q(a)} {MOD[v]}')     # piazzola 1 = catodo
    for i,k in enumerate(m,1): 
        a,z=('1','2') if k=='D' else ('3','4'); L.append(f'RJ{i} {q(P[f"JP{i}",a])} {q(P[f"JP{i}",z])} .02')
    for u in('U2','U3'):                                            # protezioni interne dell'MCP3208
        for i in range(1,9):
            n=q(P[u,str(i)])
            if n!='0': L+=[f'DP{u}{i} {n} n3v3a DBAT2',f'DN{u}{i} 0 {n} DBAT2']
    L.append('SCMP nrpm 0 nwn nvh CMP')                             # LM393: uscita a massa se IN- > IN+
    L+=extra+['RLOAD n3v3a 0 2200','.model D4007 D(IS=7n N=1.8 RS=.034 BV=1000)','.model DTVS D(IS=1n BV=36 IBV=1m RS=.4)','.model DSCH D(IS=3u N=1.05 RS=.05 BV=40)',
     '.model DBAT2 D(IS=1e-14 N=1)','.model D4148 D(IS=2.5n N=1.75 RS=.57 BV=100)','.model CMP SW(VT=0 VH=.001 RON=60 ROFF=1e9)',
     '.control',f'tran {tran}']
    for n,e in mis.items(): L.append(f'meas tran {n} {e}')
    o=subprocess.run(['ngspice','-b','/dev/stdin'],input='\n'.join(L+['quit','.endc','.end']),capture_output=True,text=True); r={}
    for n in mis:
        g=re.search(rf'^{n}\s*=\s*(\S+)',o.stdout,re.M|re.I); r[n]=float(g[1]) if g else None
    assert any(v is not None for v in r.values()),o.stdout[-1500:]+o.stderr[-800:]
    return r
avg=lambda n:f'avg v({n})'; mx=lambda n:f'max v({n})'
adc=lambda v:min(4095,max(0,round(v/3.3*4096)))
lav=[]
def caso(nome,f): lav.append((nome,f))
OHM=[10,22,38,90,184,287]
def diretto(vb,vals):
    r=sim([f'RS{i} ns{i} 0 {o}' for i,o in enumerate(vals,1)],{**{f'x{i}':avg(f'nd{i}') for i in range(1,7)},'vp':avg('nvpm')},vb=vb)
    m=[270*t/(1-t) for t in(adc(r[f'x{i}'])/adc(r['vp']) for i in range(1,7))]
    return all(abs(a-c)<=max(.6,c*.02) for a,c in zip(m,vals)),'letti '+' '.join(f'{x:.1f}' for x in m)+' ohm'
for v in(19,24,28.8): caso(f'sensori diretti, batteria {v} V',lambda v=v:diretto(v,OHM))
def strum(vb):   # strumento con bobina da 200 ohm verso il +24, sensore verso massa
    r=sim([x for i,o in enumerate(OHM,1) for x in(f'RG{i} nin24 ns{i} 200',f'RS{i} ns{i} 0 {o}')],{**{f'x{i}':avg(f'nd{i}') for i in range(1,7)},'bat':avg('nbatm'),**{f's{i}':avg(f'ns{i}') for i in range(1,7)}},modo='S',vb=vb)
    m=[adc(r[f'x{i}'])/adc(r['bat']) for i in range(1,7)]; c=[o/(200+o) for o in OHM]
    dis=max(abs(r[f's{i}']-vb*c[i-1])/(vb*c[i-1]) for i in range(1,7))
    return all(abs(a-z)<.02*z+.003 for a,z in zip(m,c)) and dis<.005,'V/Vbatt '+' '.join(f'{x:.3f}' for x in m)+f'; disturbo allo strumento {dis*100:.2f}%'
for v in(21,28.8): caso(f'strumenti di bordo collegati, {v} V',lambda v=v:strum(v))
def allarmi(vb,lamp):
    r=sim([f'RC{i} na{i} 0 .5' for i in(1,3,5)]+([f'RL{i} nin24 na{i} 200' for i in range(1,7)] if lamp else []),{f'e{i}':avg(f'ne{i}') for i in range(1,7)},vb=vb)
    att=[i in(1,3,5) for i in range(1,7)]; v=[r[f'e{i}']*11 for i in range(1,7)]
    return [x<vb*.3 for x in v]==att,'tensioni lette '+' '.join(f'{x:.1f}' for x in v)+' V'
for v,l in((19,0),(24,1),(28.8,1)): caso(f'allarmi 1,3,5 chiusi, {v} V, {"con" if l else "senza"} spie',lambda v=v,l=l:allarmi(v,l))
def giri(src,f,t=None,rumore=False):
    T=max(.06,20/f); n0=.04; t2=n0+T
    r=sim([src],{'t1':f'when v(nrpm)=1.65 rise=1 td={n0}','t2':'when v(nrpm)=1.65 rise=11 td=%g'%n0,'alto':f'max v(nwn) from={n0} to={t2}','basso':f'min v(nwn) from={n0} to={t2}'},tran=f'{min(1/f/60,2e-4):g} {t2:g} 0 {min(1/f/60,2e-4):g}')
    if rumore: return r['t1'] is None,'nessun impulso'
    if None in(r['t1'],r['t2']): return False,'nessun impulso'
    m=10/(r['t2']-r['t1']); return abs(m/f-1)<.01 and r['alto']<3 and r['basso']>0,f'{f} Hz -> {m:.1f} Hz; ingresso LM393 {r["basso"]:.2f}-{r["alto"]:.2f} V'
for f in(60,300,1500): caso(f'morsetto W 0-28 V, {f} Hz',lambda f=f:giri(f'VW nw 0 PULSE(0 28 0 20u 20u {.5/f:g} {1/f:g})',f))
for f,a in((500,.6),(6000,3),(6000,60)): caso(f'pick-up volano {a} V picco, {f} Hz',lambda f=f,a=a:giri(f'VW nw 0 SIN(0 {a} {f})',f))
caso('disturbo 60 mV su W a motore fermo',lambda:giri('VW nw 0 SIN(0 .06 1000)',1000,rumore=True))
def guasto(vb,modo):  # +batteria direttamente su tutti i sensori e gli allarmi
    r=sim([f'RX{k}{i} nin24 n{k}{i} .1' for i in range(1,7) for k in 'sa'],{**{f'x{i}':mx(f'n{k}{i}') for i in(1,6) for k in 'd'},**{f'e{i}':mx(f'ne{i}') for i in(1,6)},'vp':mx('nvpm'),'a':mx('n3v3a')},modo=modo,vb=vb)
    m=max(r.values()); return m<=r['a']+.6 and r['a']<3.9,f'massimo sugli ingressi {m:.2f} V, 3V3A {r["a"]:.2f} V'
for v,mo in((28.8,'D'),(28.8,'S'),(32,'D')): caso(f'+{v} V per errore su tutti gli ingressi ({mo})',lambda v=v,mo=mo:guasto(v,mo))
def staccato():
    r=sim(['RG nin24 ns1 100']+[f'RS{i} ns{i} 0 90' for i in range(2,7)],{'d1':mx('nd1'),'vpm':mx('nvpm'),'a':mx('n3v3a')})
    return max(r['d1'],r['vpm'])<=r['a']+.6,f'ingresso {r["d1"]:.2f} V'
caso('ponticello sbagliato: D con strumento, sensore staccato',staccato)
with ThreadPoolExecutor(4) as e:
    for (n,_),(k,t) in zip(lav,e.map(lambda c:c[1](),lav)): dico(k,n,t)
print(len(att)+1+len(lav),'prove:','TUTTO OK' if ok else 'ERRORI'); sys.exit(not ok)
