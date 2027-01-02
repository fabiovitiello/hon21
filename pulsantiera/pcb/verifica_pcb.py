"""Legge il rame VERO da pulsantiera.kicad_pcb (zone riempite, piazzole, piste) e controlla:
1. collegamenti di ogni circuito, letti dalle reti delle piazzole;
2. corrente nel rame: griglia da 0,5 mm sulle due facce, rame 70 um, caduta di tensione, densita' e calore;
3. larghezza equivalente confrontata con IPC-2221 (stima del riscaldamento).
Uso: python3 verifica_pcb.py > verifica.txt   (serve scipy; legge il rame con /usr/bin/python3 e pcbnew)"""
import json,subprocess,sys,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
LEGGI=r'''
import pcbnew as p,json
b=p.LoadBoard('pulsantiera.kicad_pcb');h=.5;m=p.ToMM;out={'pads':{},'celle':{}}
for f in b.GetFootprints():
    for a in f.Pads():
        if a.GetNumber(): out['pads'].setdefault(f.GetReference(),[]).append([a.GetNumber(),a.GetNetname(),m(a.GetPosition().x)-50,m(a.GetPosition().y)-50,m(a.GetSize().x),m(a.GetDrillSize().x)])
for l,L in(('F',p.F_Cu),('B',p.B_Cu)):
    for z in b.Zones():
        if z.GetIsRuleArea() or z.GetLayer()!=L: continue
        ps=z.GetFilledPolysList(L);bb=z.GetBoundingBox();c=[]
        x0,y0=int((m(bb.GetLeft())-50)/h)-1,int((m(bb.GetTop())-50)/h)-1;x1,y1=int((m(bb.GetRight())-50)/h)+1,int((m(bb.GetBottom())-50)/h)+1
        for i in range(max(0,x0),x1+1):
            for j in range(max(0,y0),y1+1):
                if ps.Contains(p.VECTOR2I(p.FromMM((i+.5)*h+50),p.FromMM((j+.5)*h+50))): c.append([i,j])
        out['celle'].setdefault(z.GetNetname(),{})[l]=c
print(json.dumps(out))
'''
D=json.loads(subprocess.run(['/usr/bin/python3','-c',LEGGI],capture_output=True,text=True,check=True).stdout)
P=D['pads'];h=.5;RS=1.72e-8*(1+.00393*40)/70e-6   # ohm/quadro a 60 gradi
ok=True
def dice(c,s):
    global ok; ok&=bool(c); print(('OK   ' if c else 'ERRORE ')+s)
r=lambda ref,n:{q[1] for q in P[ref] if q[0]==n}
print('1) COLLEGAMENTI')
dice(r('J1','1')=={'+12V'} and r('J2','1')=={'GND'},'perni: J1 = +12 V, J2 = negativo')
for n in '123456':
    o={'OUT'+n};l={'LED'+n}
    dice(r('F'+n,'1')=={'+12V'} and r('S'+n,'1')==o and r('M'+n,'1')==o and r('M'+n,'2')=={'GND'} and r('R'+n,'1')==o and r('R'+n,'2')==l and r('L'+n,'2')==l and r('L'+n,'1')=={'GND'} and r('D'+n,'1')==o and r('D'+n,'2')=={'GND'},f'circuito {n}: +12 V al fusibile, ritorno dall\'interruttore, morsetto, spia con resistenza, diodo con catodo sul positivo')
def risolvi(net,fonte,pozzi):  # fonte: piazzole a 0 V; pozzi: {(x,y):A}
    idx={}; lati='FB'
    pads=[q for v in P.values() for q in v if q[1]==net]
    for l in lati:
        for i,j in D['celle'][net][l]: idx[l,i,j]=len(idx)
    for q in pads:  # il metallo della piazzola chiude il foro: celle piene sulle due facce
        R=q[4]/2
        for i in range(int((q[2]-R)/h),int((q[2]+R)/h)+1):
            for j in range(int((q[3]-R)/h),int((q[3]+R)/h)+1):
                if np.hypot((i+.5)*h-q[2],(j+.5)*h-q[3])<=R:
                    for l in lati: idx.setdefault((l,i,j),len(idx))
    N=len(idx);I=[];J=[];G=[];g=1/RS
    def c(a,b,y): I.extend((a,b,a,b));J.extend((b,a,a,b));G.extend((-y,-y,y,y))
    for (l,i,j),a in idx.items():
        for k in((l,i+1,j),(l,i,j+1)):
            if k in idx: c(a,idx[k],g)
    cel=lambda q:[(i,j) for i in range(int((q[2]-q[4]/2)/h),int((q[2]+q[4]/2)/h)+1) for j in range(int((q[3]-q[4]/2)/h),int((q[3]+q[4]/2)/h)+1) if np.hypot((i+.5)*h-q[2],(j+.5)*h-q[3])<=q[4]/2]
    for q in pads:
        for i,j in cel(q): c(idx['F',i,j],idx['B',i,j],1e4)   # foro metallizzato e saldato
    b=np.zeros(N);terra=set()
    for q in pads:
        C=cel(q)
        for (ref,x,y),A in pozzi.items():
            if abs(q[2]-x)<.1 and abs(q[3]-y)<.1:
                for i,j in C: b[idx['F',i,j]]-=A/len(C)
        if any(abs(q[2]-f[2])<.1 and abs(q[3]-f[3])<.1 for f in fonte):
            for i,j in C: terra.add(idx['F',i,j])
    for t in terra: I.append(t);J.append(t);G.append(1e7)
    M=coo_matrix((G,(I,J)),(N,N)).tocsr();v=spsolve(M,b)
    Pw=0;dm=0
    for (l,i,j),a in idx.items():
        s=[0,0]
        for d,k in enumerate(((l,i+1,j),(l,i,j+1))):
            if k in idx: s[d]=(v[a]-v[idx[k]])*g;Pw+=s[d]*(v[a]-v[idx[k]])
        dm=max(dm,np.hypot(*s)/h)       # A per mm di larghezza, una faccia
    return -v.min()*1e3,Pw,dm
print('\n2) CORRENTE NEL RAME (70 um, 60 gradi)')
AMP=dict(zip('123456',(5,3,10,5,8,10)));k=24/sum(AMP.values())
def sink(pref,num,a):
    o={}
    for n,A in a.items():
        q=[z for z in P[pref+n] if z[0]==num]
        for z in q:o[pref,z[2],z[3]]=A/len(q)
    return o
def prova(nome,net,fonte,poz,lim):
    mv,w,d=risolvi(net,fonte,poz);dice(mv<lim,f'{nome}: caduta {mv:.1f} mV, calore {w:.2f} W, densita\' massima {d:.1f} A/mm per faccia');return d
tot={n:A*k for n,A in AMP.items()}
prova('positivo, 24 A divisi in proporzione ai fusibili','+12V',P['J1'],sink('F','1',tot),60)
prova('negativo, 24 A divisi in proporzione ai fusibili','GND',P['J2'],sink('M','2',tot),60)
prova('positivo, caso peggiore: 24 A tutti negli ultimi circuiti (4 + 10 + 10 A su 4, 5, 6)','+12V',P['J1'],sink('F','1',{'4':4,'5':10,'6':10}),60)
prova('negativo, caso peggiore: 24 A nei primi circuiti (10 + 10 + 4 A su 1, 2, 3)','GND',P['J2'],sink('M','2',{'1':10,'2':10,'3':4}),60)
for n in '16': prova(f'uscita {n} a 10 A','OUT'+n,P['S'+n],sink('M','1',{n:10}),60)
print('\n3) SEZIONE MINIMA secondo IPC-2221 (rame esterno 70 um, +20 gradi)')
mm=lambda A:(A/(.048*20*1.8**0 and .048*20**.44))**(1/.725)*.0254**2/.070
def stretta(net,asse,da,a):  # larghezza totale di rame, due facce, nella sezione piu' stretta
    S={}
    for l in 'FB':
        for q in D['celle'][net][l]:
            if da<=(q[asse]+.5)*h<=a: S[q[asse]]=S.get(q[asse],0)+h
    return min(S.values())
for nome,net,asse,da,a,A in(('barra positiva','+12V',0,18,137,24),('barra negativa','GND',0,33,147,24),('uscita 3','OUT3',1,32,75,10)):
    w=stretta(net,asse,da,a);dice(w>=mm(A),f'{nome}: {w:.1f} mm in tutto, ne servono {mm(A):.1f} per {A} A')
print('\n4) SPIE');
i=(12.6-2.1)/1000;print(f'     1 kohm con LED verde da 2,1 V: {i*1e3:.1f} mA a 12,6 V, {(14.8-2.1):.1f} mA a 14,8 V; filo della spia in corto: {14.8**2/1000:.2f} W sulla resistenza da 0,6 W')
dice(14.8**2/1000<.3,'resistenza sotto meta\' della potenza anche con il filo della spia in corto')
print('\nDRC:',[l.strip() for l in open('drc.txt') if 'Found' in l]);ok&='Found 0 DRC' in open('drc.txt').read() and 'Found 0 unconnected' in open('drc.txt').read()
print('\nTUTTO OK' if ok else '\nCI SONO ERRORI')
