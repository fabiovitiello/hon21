"""Verifica elettrica. Legge i componenti e le reti dalle piazzole delle due schede e li simula con ngspice.
Uso: python3 verifica.py > verifica.txt   (i modelli sono semplificati: vedi le note in fondo al risultato)"""
import pcbnew as p, subprocess, re, math, tempfile, os
from concurrent.futures import ThreadPoolExecutor
MULT={'p':'p','n':'n','u':'u','k':'k','M':'Meg'}
def leggi(n):
    b=p.LoadBoard(n+'.kicad_pcb'); d={}
    for f in b.GetFootprints(): d[f.GetReference()]=(f.GetValue(),{a.GetNumber():a.GetNetname() for a in f.Pads() if a.GetNumber()})
    return d
B={n:leggi(n) for n in('tx','rx')}
def val(v):
    if v=='aperto': return '1G'
    v=v.split()[0]; m=re.match(r'([\d.]+)(?:k(\d))?([pnukM]?)',v)
    return f'{m[1]}.{m[2]}k' if m[2] else m[1]+MULT.get(m[3],'')
N=lambda x,n:'0' if n=='GND' else f'{x}_{n}'
def passivi(x,imp={}):
    """Resistenze, condensatori e induttori con i parassiti tipici del contenitore."""
    o=[]
    for r,(v,pin) in B[x].items():
        v=imp.get((x,r),v)
        if r[0] not in 'RCL' or r[:2] in('RV','LD','LE'): continue
        a,z=N(x,pin['1']),N(x,pin['2']); i=f'{x}{r}'
        if r[0]=='R': o.append(f'R{i} {a} {z} {max(float(val(v)),.01) if val(v)[-1].isdigit() else val(v)}')
        if r[0]=='C': o.append(f'C{i} {a} m{i} {val(v)}\nLs{i} m{i} n{i} .6n\nRs{i} n{i} {z} .05')
        if r[0]=='L': o.append(f'L{i} {a} m{i} {val(v)}\nRs{i} m{i} {z} {2 if val(v)=="560n" else .3}\nCp{i} {a} {z} .12p')
    return '\n'.join(o)
def sim(t):
    d=tempfile.mkdtemp(); open(d+'/a.cir','w').write(t); r=subprocess.run(['ngspice','-b',d+'/a.cir'],capture_output=True,text=True,cwd=d); return r.stdout+r.stderr
def mis(o,k):
    m=re.search(rf'^{k}\s*=\s*([-\d.e+]+)',o,re.M|re.I); return float(m[1]) if m else float('nan')
ES=[]
def prova(t,ok,det): ES.append(ok); print(('OK     ' if ok else 'ERRORE ')+t+': '+det)
# ------------------------------------------------ polarita' e piedini
T,R=B['tx'],B['rx']; P=lambda b,r,k:b[r][1][k]
def piedini():
    ok=[P(T,'LD1','1')=='PD',P(T,'LD1','2')=='V5',P(T,'LD1','3')=='GND',P(T,'LD1','4')=='LK',P(R,'PD1','1')=='GND',P(R,'PD1','2')=='AN',P(R,'PD1','3')=='KA',
        P(T,'D3','1')=='P12',P(T,'U3','3')=='P12',P(T,'U3','2')=='P9',P(T,'U4','3')=='P9',P(T,'U4','1')=='V5',P(T,'U5','8')=='V5',P(T,'U5','4')=='GND',P(R,'U4','5')=='P9',P(R,'U4','2')=='GND',
        *[P(b,u,'2')=='GND' for b,u in((T,'U1'),(T,'U2'),(R,'U1'))],P(T,'LED1','1')=='GND',P(T,'LED2','1')=='GND',P(R,'LED2','1')=='GND']
    prova('Piedini di laser, fotodiodo, diodi e integrati',all(ok),f'{sum(ok)} su {len(ok)}')
    for b,n in((T,'TX'),(R,'RX')):
        v=1.25*(1+float(val(b['R21'][0]))/float(val(b['R20'][0])))+52e-6*float(val(b['R21'][0])); prova(f'Regolatore {n}',8.5<=v<=9.5,f'{v:.2f} V (ammessi 8,5-9,5 V)')
# ------------------------------------------------ controllo di potenza del laser
def apc(ith,se,imon,setp,stop=4,pot=None):
    """ith in mA, se in mW/mA, imon in uA/mW; setp = posizione del trimmer 0-1"""
    a=lambda k:N('tx',k); q=lambda r,k:a(P(T,r,k)); rv=1e4
    t='apc\n'+passivi('tx')+f'''
V9 {a('P9')} 0 9
V5 {a('V5')} 0 pwl(0 0 2m 5)
RVa {q('RV1','1')} {q('RV1','2')} {max(rv*setp,1)}
RVb {q('RV1','2')} {q('RV1','3')} {max(rv*(1-setp),1)}
.model BC NPN(IS=3e-14 BF=300 VAF=100 IKF=.5 CJE=40p CJC=10p TF=.6n)
Q1 {q('Q1','3')} {q('Q1','1')} {q('Q1','2')} BC
Vl {a('V5')} ld1 0
Rl ld1 ld2 5
.model DL D(IS=1e-18 N=1.15)
Dl ld2 {a('LK')} DL
Bp pot 0 v=max(0,(i(Vl)*1000-{ith})*{se})
Bm {q('LD1','2')} {q('LD1','1')} i=v(pot)*{imon}e-6
* MCP6002: 1 MHz, uscita 0-5 V
Ea g1 0 {q('U5','3')} {q('U5','2')} 1e5
Ra g1 g2 1k
Ca g2 0 15.9u
Ba o1 0 v=min(max(v(g2),0.01),max(v({a('V5')})-.02,0.01))
Roa o1 {q('U5','1')} 50
Bb o2 0 v=(v({q('U5','5')})>v({q('U5','6')}))*4.9
Rob o2 {q('U5','7')} 50
Dr {a('LR')} 0 DR
.model DR D(IS=1e-20 N=1.8)
.options gmin=1e-10 reltol=.003
.tran 200u {stop} 0 200u uic
.meas tran pmax max v(pot)
.meas tran pfin find v(pot) at={stop*.99}
.meas tran ifin find i(Vl) at={stop*.99}
.meas tran imax max i(Vl)
.meas tran gua find v(o2) at={stop*.99}
.end
'''
    return sim(t.replace('Ca g2 0 15.9u','Ca g2 0 1.59u\nDc1 g2 cc DI\nVc cc 0 5\nDc2 0 g2 DI\n.model DI D(N=.05)').replace('Ra g1 g2 1k','Ga 0 g2 g1 0 1e-4\nRa g2 0 1e4'))
def cerca(ith,se,imon):
    """Il trimmer giusto per 0,8 mW, calcolato dalle resistenze della scheda."""
    rs=float(val(T['R10'][0])[:-1])*1e3; v=.8*imon*1e-6*rs; lo,hi=0,1
    for _ in range(50):
        x=(lo+hi)/2; wd=1/(1/max(x*1e4,1e-3)+1/1e6) ; vw=5*wd/(wd+(1-x)*1e4+22e3)
        lo,hi=(x,hi) if vw<v else (lo,x)
    return lo
def prove_apc():
    casi=[('Laser tipico (8 mA, 0,10 mW/mA, 150 uA/mW)',8,.1,150),('Laser al limite, 25 C (20 mA, 0,08 mW/mA)',20,.08,150),('Fotodiodo interno poco sensibile (25 uA/mW)',10,.1,25),('Fotodiodo interno molto sensibile (375 uA/mW)',10,.1,375)]
    L=[lambda c=c:apc(c[1],c[2],c[3],cerca(*c[1:])) for c in casi]+[lambda:apc(8,.1,150,0),lambda:apc(50,.08,150,cerca(50,.08,150)),lambda:apc(8,.1,0,.5)]
    with ThreadPoolExecutor(4) as e: O=list(e.map(lambda f:f(),L))
    for c,o in zip(casi,O):
        pf,pm,i,g=(mis(o,k) for k in('pfin','pmax','ifin','gua')); prova(c[0],abs(pf-.8)<.06 and pm<.9 and g<1,f'{pf:.2f} mW a {i*1e3:.0f} mA, picco all\'accensione {pm:.2f} mW, spia guasto spenta')
    o=O[4]; prova('Trimmer al minimo',mis(o,'pfin')<.02,f"{mis(o,'pfin'):.3f} mW")
    o=O[5]; prova('Laser invecchiato o rovente (soglia 50 mA)',mis(o,'imax')<.065 and mis(o,'gua')>4,f"corrente limitata a {mis(o,'imax')*1e3:.0f} mA, spia guasto accesa")
    o=O[6]; prova('Fotodiodo interno staccato',mis(o,'imax')<.065 and mis(o,'gua')>4,f"corrente limitata a {mis(o,'imax')*1e3:.0f} mA ({mis(o,'pmax'):.1f} mW), spia guasto accesa")
# ------------------------------------------------ catena radio, da antenna a presa TV
FREQ=[98,177.5,226.5,474,578,690]; SE,RESP,PERD=.08,.8,10**(-.5/10)
def catena(imp={}):
    a=lambda k:N('tx',k); r=lambda k:N('rx',k); amp=[]
    for x,u in(('tx','U1'),('tx','U2'),('rx','U1')):
        i,o=(N(x,B[x][u][1][k]) for k in('1','3')); g=10**(15.6/20)*2
        amp.append(f'Ri{x}{u} {i} 0 80\nCi{x}{u} {i} 0 .3p\nE{x}{u} e{x}{u} 0 {i} 0 {-g*.97}\nRo{x}{u} e{x}{u} {o} 70')
    t='rf\nVs s 0 ac 2\nRs s '+a('RFI')+' 75\n'+passivi('tx',imp)+'\n'+passivi('rx',imp)+'\n'+'\n'.join(amp)+f'''
Cd1 {a('RFI')} 0 .25p
Cd2 {r('RFO')} 0 .25p
V9t {a('P9')} 0 0
V5t {a('V5')} 0 0
V9r {r('P9')} 0 0
Rcq {a('CQ')} 0 10k
Ll1 {a('V5')} ll1 4n
Vl ll1 ll2 0
Rl ll2 ll3 5
Cl ll2 ll3 5p
Ll2 ll3 {a('LK')} 4n
Fpd {r('KA')} {r('AN')} Vl {SE*RESP*PERD}
Cpd {r('KA')} {r('AN')} 1p
Cpp {r('AN')} 0 1p
Rtv {r('RFO')} 0 75
.ac lin 750 1meg 750meg
.control
run
wrdata out.txt v({r('RFO')}) i(Vl) v({a('RFI')})
.endc
.end
'''
    nodi={N(x,n) for x in B for _,pin in B[x].values() for n in pin.values() if n and n!='GND'}   # ritorno in continua per i nodi isolati
    t=t.replace('.ac lin','\n'.join(f'Rq{i} {n} 0 10Meg' for i,n in enumerate(sorted(nodi)))+'\n.ac lin'); d=tempfile.mkdtemp(); open(d+'/a.cir','w').write(t); q=subprocess.run(['ngspice','-b','a.cir'],capture_output=True,text=True,cwd=d)
    if not os.path.exists(d+'/out.txt'): raise SystemExit(q.stdout[-1500:]+q.stderr[-1500:])
    L=[[float(v) for v in l.split()] for l in open(d+'/out.txt')]; o={}
    for l in L: f=l[0]/1e6; o[f]=(abs(complex(l[1],l[2])),abs(complex(l[4],l[5])),complex(l[7],l[8]))
    return o
db=lambda x:20*math.log10(x)
def bilancio(o,f,liv,mux=10,ibth=10,pad=0,att=0):
    """Livello in dBuV per multiplex all'antenna -> livello alla TV, rapporto portante/rumore, modulazione totale del laser."""
    g,i,_=o[round(f)]; v=10**(liv/20)*1e-6; B_=7.6e6; q=1.6e-19; k4=4*1.38e-23*290
    il=v*i; I0=ibth*1e-3; omi=il/I0; ip=.8e-3*RESP*PERD; isg=omi*ip
    # rumori al fotodiodo: RIN -145 dB/Hz, granulare, primo stadio di RX (F 2,9 dB su 75 ohm), ingresso TX (F 2,9 dB + filtro + attenuatore)
    n_rin=10**(-14.5)*ip**2*B_; n_sh=2*q*ip*B_; n_rx=k4/75*10**.29*B_
    en=k4*75*.25*B_*10**((2.9+1.5)/10); n_tx=en*(i*SE*RESP*PERD)**2*10**(att/10)
    # distorsione del laser: IMD3 -55 dBc a OMI 0,1 per tono, due toni; stima prudente con 10 multiplex in somma di potenza
    tot=omi*math.sqrt(mux); d3=10**(-5.5)*(omi*math.sqrt(2)/.1)**4*mux**2; clip=1/math.sqrt(2*math.pi)*tot**3/(1+6*tot**2)*math.exp(-1/(2*tot**2)) if tot>.05 else 0
    cn=-10*math.log10((n_rin+n_sh+n_rx+n_tx)/isg**2+d3+clip/ (tot**2/2) if tot else 1)
    return liv+db(g),cn,tot*100
def prove_rf():
    casi={0:{},10:{('tx','R2'):'150',('tx','R3'):'110',('tx','R4'):'150'},20:{('tx','R2'):'91',('tx','R3'):'374',('tx','R4'):'91'}}
    with ThreadPoolExecutor(3) as e: O=dict(zip(casi,e.map(catena,casi.values())))
    o=O[0]; print('\nGuadagno antenna -> TV, attenuatore TX 0 dB:'); print('  '+'  '.join(f'{f} MHz {db(o[round(f)][0]):+.1f} dB' for f in FREQ))
    u=[db(o[f][0]) for f in range(470,695)]; v=[db(o[f][0]) for f in range(174,231)]
    prova('Banda III VHF, 174-230 MHz',min(v)>5,f'da {min(v):+.1f} a {max(v):+.1f} dB'); prova('Banda UHF, 470-694 MHz',max(u)-min(u)<4,f'da {min(u):+.1f} a {max(u):+.1f} dB')
    fm=db(o[98][0]/o[200][0]); prova('Radio FM attenuata dal filtro',fm<-5,f'{fm:.1f} dB a 98 MHz rispetto a 200 MHz')
    z=[abs(o[f][2]-1) for f in range(470,695)]; prova('Adattamento ingresso UHF',-db(max(z))>10,f'perdita di ritorno almeno {-db(max(z)):.0f} dB')
    print('\nLivelli per multiplex, 10 multiplex uguali, caso peggiore tra 177,5 e 690 MHz:'); print('  antenna dBuV | attenuatore TX | presa TV dBuV | C/N dB | modulazione laser')
    for att,liv in [(0,45),(0,50),(0,55),(0,60),(10,60),(10,65),(10,70),(20,75),(20,80)]:
        r=[bilancio(O[att],f,liv,att=att) for f in FREQ[1:]]; lo,hi,cn,om=min(x[0] for x in r),max(x[0] for x in r),min(x[1] for x in r),max(x[2] for x in r)
        ok=cn>=25 and hi<=75 and om<25; ES.append(ok); print(f"  {liv:>12} | {att:>11} dB | {lo:>5.0f} - {hi:<5.0f} | {cn:>6.0f} | {om:>4.0f}%   {'OK' if ok else 'ERRORE'}")
piedini(); prove_apc(); prove_rf()
ip=.8*RESP*PERD; rr=float(val(R['R7'][0])[:-1])*1e3; so=9.05*10/340; prova('\nSpia LUCE OK del ricevitore',0<so<ip*rr*1e-3,f'si accende sopra {so/rr*1e3:.2f} mA; con 0,8 mW in partenza arrivano {ip:.2f} mA, cioe\' {ip*rr*1e-3:.2f} V su TP1')
print('\n'+('TUTTO OK' if all(ES) else 'CI SONO ERRORI'),f'({sum(ES)} su {len(ES)})')
print('''
Note. Laser: soglia, pendenza minima 0,08 mW/mA, RIN -145 dB/Hz e IMD3 dalla scheda tecnica AOI DFB-1xxx-C5-2-A. Il RIN li' e' garantito solo
fino a 300 MHz. Fotodiodo: 0,8 A/W da Lasermate R13A. Amplificatore: 15,6 dB e F 2,9 dB da Mini-Circuits PGA-122-75+, modellato come
guadagno piatto. Perdita ottica assunta 0,5 dB. Le piste a 75 ohm sono considerate ideali. C/N minimo richiesto qui: 25 dB (scelta di progetto).''')
