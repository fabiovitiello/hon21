"""Prova statistica: 500 schede con valori a caso entro le tolleranze, da 21 a 28,8 V e da -10 a 60 gradi. Usa le reti della scheda."""
import random,re,subprocess,types
from concurrent.futures import ThreadPoolExecutor
import verifica_pcb as v
N=500; SOLO_1=('R20','R21')                                   # resistenze all'1%, le altre al 5%
def scheda(n):
    q=random.Random(n); u=q.uniform; caso={}
    vb=round(u(21,28.8),1); T=round(u(-10,60)); ri=u(.7,1.3); bf=u(32,80); f={}
    def varia(t):
        def res(m):
            k=m[1]; tol=.01 if k in SOLO_1 or k.startswith('REOL') else .05
            return f'{m[0].rsplit(" ",1)[0]} {float(m[0].rsplit(" ",1)[1])*f.setdefault(k,u(1-tol,1+tol)):.6g}'
        t=re.sub(r'^(R\d+|REOL\d) \S+ \S+ \S+$',res,t,flags=re.M)
        t=re.sub(r'^(DZ\d \S+ \S+) DZ12$',lambda m:f'{m[1]} Z{m[1][2]}',t,flags=re.M)
        z=''.join(f'\n.model Z{i} D(IS=1n N=1.5 BV={12*f.setdefault("z%d"%i,u(.95,1.05)):.3f} IBV=10m RS=5)' for i in (1,2))
        for o in (2,1,14,13): t=re.sub(rf'^(SC{o} .*) CMP$',rf'\1 CM{o}',t,flags=re.M); z+=f'\n.model CM{o} SW(VT={f.setdefault("o%d"%o,u(-.007,.007)):.4f} VH=.002 RON=60 ROFF=1e9)'
        n0=t; t=t.replace('\n.control',f'{z}\n.options temp={T}\n.control'); assert t!=n0 and 'DZ12\n' not in t.split('.model')[0]
        return t
    class Finto:
        def run(self,*x,**k): k['input']=varia(k['input']); return subprocess.run(*x,**k)
    deck=types.FunctionType(v.deck.__code__,{**v.deck.__globals__,'subprocess':Finto()},'deck',v.deck.__defaults__)
    c=n%4+1; male=[]; bob=99
    for nome,att,gu,k in (('riposo',[],[],{}),('cella',[c],[],dict(cella=c)),('quattro celle',[1,2,3,4],[],dict(cella=(1,2,3,4))),('cavo rotto',[],[c],dict(rotto=(c,))),('cavo umido 47k',[],[],dict(umido=47e3))):
        r=deck(vb,ri=ri,bf=bf,tran='2m 5',**k)
        acc=[i for i in range(1,5) if r[f'L{i}']>18]; led=[i for i in range(1,5) if r[f'F{i}']>1]
        if att: bob=min(bob,r['bobina']-24*(.74+.0028*(T-20)))      # margine sullo scatto, letto dalla curva 2 Finder S40EN
        if acc!=att or led!=gu or (r['sirena']>18)!=bool(att): male.append((nome,acc,led))
    return n,vb,T,bob,male
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e: R=list(e.map(scheda,range(N)))
    for n,vb,T,bob,male in R:
        if male: print(f'ERR scheda {n}: {vb} V, {T} gradi',male)
    print('schede sotto la curva di scatto Finder:',[(q[1],q[2]) for q in R if q[3]<0] or 'nessuna')
    m=min(R,key=lambda r:r[3])
    print(f'{N} schede, {5*N} simulazioni, {sum(1 for r in R if r[4])} schede con errori')
    print(f'margine minimo sullo scatto del rele: {m[3]:.1f} V (scheda {m[0]}: {m[1]} V, {m[2]} gradi)')
