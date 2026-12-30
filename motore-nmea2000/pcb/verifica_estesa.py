"""Prove gravose sulla configurazione della barca (S1 olio, S2 acqua, A1, A3, W). Uso: python3 verifica_estesa.py > verifica_estesa.txt"""
import io, contextlib, random
src=open('verifica_pcb.py').read().split('lav=[]')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import re, subprocess
ohm0=ohm; TOL={}; R=[]
def dico(k,n,t='',nota=False): R.append(k or nota); print('OK ' if k else 'NB ' if nota else 'ERR',f'{n:62}',t)
def curva(x,xs,ys):
    for i in range(1,len(xs)):
        if x<=xs[i] or i==len(xs)-1: return ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/(xs[i]-xs[i-1])
PO=([10,48,82,116,151,184],[0,2,4,6,8,10]); TA=([22,29,38,51,69,95,134,193,287],[120,110,100,90,80,70,60,50,40])
mis={**{f'x{i}':avg(f'nd{i}') for i in(1,2)},'vp':avg('nvpm'),'bat':avg('nbatm')}
def leggi(o,w,modo,vb=26,extra=[]):
    e=[f'RS1 ns1 0 {o}',f'RS2 ns2 0 {w}']+([f'RG{i} nin24 ns{i} 200' for i in(1,2)] if modo=='S' else [])+extra
    r=sim(e,mis,modo=modo,vb=vb)
    if modo=='D': return [270*t/(1-t) for t in(adc(r[f'x{i}'])/adc(r['vp']) for i in(1,2))]
    return [200*t/(1-t) for t in(adc(r[f'x{i}'])/adc(r['bat']) for i in(1,2))]
# 1. caldo: si confronta con la lettura a 25 gradi (quella della taratura), con dispersione di 1 uA per ingresso (massimo MCP3208)
for modo in 'DS':
    for nome,isp,nb in(('dispersione tipica (1 nA)','1n',False),('dispersione massima di scheda tecnica (1 uA)','1u',True)):
        peg=[0,0]
        for o,w in((48,287),(116,95),(151,38)):
            a=leggi(o,w,modo); b=leggi(o,w,modo,extra=['.temp 85']+[f'IL{i} n3v3a nd{i} {isp}' for i in(1,2)])
            peg=[max(peg[0],abs(curva(b[0],*PO)-curva(a[0],*PO))),max(peg[1],abs(curva(b[1],*TA)-curva(a[1],*TA)))]
        dico(peg[0]<.3 and peg[1]<3,f'85 C, modo {modo}, {nome}',f'deriva olio {peg[0]:.2f} bar, acqua {peg[1]:.1f} C',nota=nb)
# 2. tolleranze dei componenti: errore PRIMA della taratura
random.seed(1); peg=[0,0]
def ohm(v): return ohm0(v)*random.uniform(.99,1.01)
for _ in range(40):
    b=leggi(82,69,'D'); peg=[max(peg[0],abs(curva(b[0],*PO)-4)),max(peg[1],abs(curva(b[1],*TA)-80))]
ohm=ohm0
dico(peg[0]<.3 and peg[1]<3,'40 schede con resistenze +-1% a caso, senza taratura',f'errore olio {peg[0]:.2f} bar, acqua {peg[1]:.1f} C')
# 3. tensione: stessa lettura da avviamento a carica
v=[leggi(82,69,'S',vb=x) for x in(12,18,24,28.8,30)]; d=max(abs(a[i]-v[2][i]) for a in v for i in(0,1))
dico(d<2,'batteria da 12 a 30 V, lancette collegate',f'scarto massimo {d:.1f} ohm')
# 4. spie della barca (24 V 2 W = 288 ohm)
al={f'e{i}':avg(f'ne{i}') for i in range(1,7)}
for n,vb,e,att in(('chiave inserita, motore fermo: olio e ricarica',24,['RP na1 0 1','RD na3 0 8'],[1,3]),('motore in moto: nessun allarme',28,['VD ndp 0 28','RD ndp na3 .1'],[]),('in moto, manca pressione olio',28,['RP na1 0 1','VD ndp 0 28','RD ndp na3 .1'],[1])):
    r=sim(['RL1 nin24 na1 288','RL3 nin24 na3 288']+e,al,vb=vb); g=[i for i in range(1,7) if r[f'e{i}']*11<vb*.3]; dico(g==att,n,f'allarmi {g}')
# 5. giri con disturbi sovrapposti: conta i fronti utili in 20 giri di segnale; il programma scarta quelli a meno di 80 us
def fronti(src,f,n=20):
    st=min(1/f/80,4e-6); t0=.05; t1=t0+n/f
    global subprocess
    cap={}
    L=[]; real=subprocess.run
    def spy(*a,**k): k['input']=k['input'].replace('quit\n',f'linearize v(nrpm)\nwrdata /tmp/w{abs(hash(src))}.txt v(nrpm)\nquit\n'); return real(*a,**k)
    subprocess.run=spy
    try: sim(src,{'a':'max v(nrpm)'},vb=28,tran=f'{st:g} {t1:g} {t0:g} {st:g}')
    finally: subprocess.run=real
    c=0; pre=9; ult=-1
    for l in open(f'/tmp/w{abs(hash(src))}.txt'):
        t,x=map(float,l.split()[:2])
        if pre<1.65<=x and t-ult>80e-6: c+=1; ult=t
        pre=x
    return c
fronti_=fronti
def fronti(src,f): return fronti_(tuple(src),f)
sim_=sim
def sim(e,*a,**k): return sim_(list(e),*a,**k)
def W(f,extra): return [f'VW nw0 0 PULSE(0 28 0 60u 60u {.5/f-6e-5:g} {1/f:g})']+extra
for n,f,x in(('segnale pulito, minimo',120,['VX nw nw0 0']),('disturbo 2 V picco 20 kHz, minimo',120,['VX nw nw0 SIN(0 2 20k)']),('disturbo 2 V picco 20 kHz, regime',520,['VX nw nw0 SIN(0 2 20k)']),('segnale pulito, massimo 1500 Hz',1500,['VX nw nw0 0']),('ondulazione 1 V picco 1 kHz, minimo',120,['VX nw nw0 SIN(0 1 1k)'])):
    c=fronti(W(f,x),f); dico(abs(c-20)<=1,f'giri: {n}',f'{c} impulsi contati su 20')
for a in(1,2,4,10): 
    c=fronti([f'VW nw 0 SIN(0 {a} 20k)'],120); dico(c==0,f'giri: motore fermo, disturbo {a} V picco 20 kHz',f'{c} impulsi falsi',nota=a>4)
# 6. sovratensioni sul 24 V: C1 regge 63 V, PS1 72 V
for u,ri,ms in((36,.05,1000),(58,2,100)):
    r=sim_([],{'v':mx('nv24'),'f':mx('nf24')},vb=f'PULSE(28 {u} 50m 1m 1m {ms/1000})',tran=f'.2m {.06+ms/1000}')
    i=max(0,(u-.8-36)/(ri+.7)); E_=i*(36+.4*i)*ms/1000
    dico(r['v']<63,f'sbalzo a {u} V per {ms} ms: tensione interna',f'{r["v"]:.1f} V'); 
    if i: dico(E_<1,f'sbalzo a {u} V per {ms} ms: energia su D2',f'{E_:.0f} J contro circa 0,9 J ammessi',nota=True)
# 7. lato rete a 12 V: da NET-S al 5 V isolato, trasmettitore a 73 mA (massimo ISO1050)
q=lambda r,k:P[r,k].lower()
assert (q('D40','2'),q('D40','1'),q('R70','1'),q('R70','2'),q('U6','3'),q('U6','1'))==('nets','na','na','n12','n12','5vn')
def rete12(v):
    vin=v-.35-10*.076; return vin,min(5,vin-1.7),(vin-5)*.076
for v in(9,12,16):
    a,b5,pd=rete12(v); dico(b5>=4.75,f'rete a {v} V',f'5 V isolati = {b5:.2f} V; 78L05 al massimo {pd:.2f} W')
i=(24-.35-20)/10; dico(False,'24 V per errore su NET-S',f'D41 conduce {i:.2f} A: R70 a {i*i*10:.1f} W, D41 a {i*20:.0f} W, si bruciano',nota=True)
# 8. consumo sul 5 V e fusibile
i5=.24+6*3.3/280+.01; i24=i5*5/.85/24; dico(i24<.5,'consumo a 24 V con ESP32 al massimo',f'{i24*1000:.0f} mA, fusibile da 1 A')
print(len(R),'prove:','NESSUN ERRORE' if all(R) else 'ERRORI','- NB = limite noto')
