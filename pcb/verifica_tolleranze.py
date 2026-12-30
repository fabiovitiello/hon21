"""Prove con temperatura e tolleranze casuali (ripetibili). Usa le reti della scheda. Dura meno di un minuto."""
import re,random,subprocess,types
from concurrent.futures import ThreadPoolExecutor
import verifica_pcb as v
def sim(T,R=None,**k):
    """come v.deck, a T gradi; con R (generatore casuale) resistenze al 5%, R20 all'1%"""
    class Finto:
        def run(self,*x,**kw):
            t=kw['input']
            if R: t=re.sub(r'^(R(?:1|[4-9]|1\d|2\d)) (\S+ \S+) (\S+)$',lambda m:f'{m[1]} {m[2]} {float(m[3])*(R.uniform(.99,1.01) if m[1]=="R20" else R.uniform(.95,1.05))}',t,flags=re.M)
            r=subprocess.run(*x,**{**kw,'input':t.replace('.control\n',f'.control\nset temp={T}\n')})   # .temp verrebbe ignorato
            assert f'TEMP = {T}.0' in r.stdout,'temperatura non applicata'; return r
    return types.FunctionType(v.deck.__code__,{**v.deck.__globals__,'subprocess':Finto()},'deck',v.deck.__defaults__)(**k)
def nominale(q):
    T,(nome,attesa,guasto,k)=q; r=sim(T,**k)
    return ([i for i in range(1,5) if r[f'L{i}']>18]==attesa and [i for i in range(1,5) if r[f'F{i}']>1]==guasto
        and (r['sirena']>18)==bool(attesa) and all(r[f'U{i}']>=(2 if i in attesa else 0) for i in range(1,5)))
def casuale(q):
    tipo,T,k,n=q; R=random.Random(n)
    r=sim(T,R,vb=R.uniform(21,28.8),ri=R.uniform(.7,1.3),bf=R.uniform(32,80),eol=47e3*R.uniform(.99,1.01),tran='2m 4',**(dict(umido=k*1e3) if tipo=='umido' else dict(cella=1,rc=k*1e3)))
    return r['L1']>18,r['sirena']>18
if __name__=='__main__':
    casi=[('umido',T,k,200 if k==30 else 40) for k in (15,20,25,30,40) for T in (0,27,55)]+[('contatto',T,k,40) for k in (2,5) for T in (0,27,55)]
    with ThreadPoolExecutor(4) as e:
        A=list(e.map(nominale,[(T,q) for T in (0,55) for q in v.prove])); B=iter(list(e.map(casuale,[(t,T,k,n) for t,T,k,N in casi for n in range(N)])))
    m=len(v.prove); ok=all(A)
    for i,T in enumerate((0,55)): print(f'prove di verifica_pcb.py a {T} C: {sum(A[i*m:i*m+m])} su {m} superate')
    print('tolleranze casuali: batteria 21-28,8 V, resistenze 5% (R20 e 47 kohm nei galleggianti 1%), ingressi ULN +/-30%')
    for t,T,k,N in casi:
        x=[next(B) for _ in range(N)]; spia,sir=(sum(y[j] for y in x) for j in (0,1))
        if t=='umido': print(f'cavo umido {k} kohm a {T:2} C: falsi allarmi spia {spia}, sirena {sir} su {N}'); ok&=k<30 or spia+sir==0
        else: print(f'contatto {k} kohm a {T:2} C: spia {spia}, sirena {sir} su {N}'); ok&=spia==sir==N
    print('limite dichiarato, cavo umido da 30 kohm in su:','TUTTO OK' if ok else 'ERRORI')
