"""Tempi di intervento, umidita' nei cavi e consumi. Usa le reti della scheda."""
import re,subprocess,types
from concurrent.futures import ThreadPoolExecutor
import verifica_pcb as v
g,P=v.g,v.P; o=P['J1','7']; sw=g('J1',3,4)
def sim(da,a,fine,cosa,rc=100):
    """contatto della cella 1 (o cavo 1) chiuso tra da e a"""
    T=[]
    class Finto:
        def run(self,*x,**kw):
            t=kw['input']; n0=t
            pul=f'VT ct 0 PULSE({1 if da==0 else 0} {0 if da==0 else 1} {a if da==0 else da} 1u 1u {1000 if da==0 else a-da} 5000)\n.model SC SW(VT=.5 RON={rc} ROFF=1e9)'
            if cosa=='contatto': t=t.replace(f'REOL1 {sw}',f'SC {sw} ct 0 SC\n{pul}\nREOL1 {sw}')
            else: t=t.replace(f'REOL1 {sw}',f'SC {P["J1","3"]} fx ct 0 SC\n{pul}\nREOL1 fx {P["J1","4"]}')
            assert t!=n0
            u=P['U2','2']
            m=[f'meas tran vmax max v({o}) from=2',f'meas tran ton when v({o})=12 rise=last',f'meas tran toff when v({o})=12 fall=last',f'meas tran gon when v({u})=5 fall=last',f'meas tran goff when v({u})=5 rise=last',f'meas tran i find i(vb) at={fine-.1}']
            r=subprocess.run(*x,input=t.replace('quit\n','\n'.join(m)+'\nquit\n'),capture_output=True,text=True); T.append(r.stdout); return r
    types.FunctionType(v.deck.__code__,{**v.deck.__globals__,'subprocess':Finto()},'deck',v.deck.__defaults__)(24,tran=f'2m {fine}')
    return {n:float(x) for n,x in re.findall(r'^(vmax|ton|toff|gon|goff|i)\s+=\s+([-\d.e+]+)',T[0],re.M)}
K=(2,5,8,10,12,15,20,33); D=(50,100,300)
lav=[(5,8,14,'contatto')]+[(5,5+d/1000,8,'contatto') for d in D]+[(5,20,12,'contatto',k*1e3) for k in K]+[(0,8,16,'cavo'),(5,20,12,'cavo'),(5,20,12,'contatto')]
with ThreadPoolExecutor(4) as e: R=list(e.map(lambda q:sim(*q),lav))
print(f'contatto stabile: scatta dopo {1000*(R[0]["ton"]-5):.0f} ms, rilascia dopo {1000*(R[0]["toff"]-8):.0f} ms; riposo {-1000*R[0]["i"]:.0f} mA')
for d,r in zip(D,R[1:4]): print(f'contatto di {d} ms:','allarme' if r['vmax']>12 else 'ignorato')
for k,r in zip(K,R[4:12]): print(f'resistenza cavo/contatto {k} kohm (in parallelo ai 47 kohm):','allarme' if r['vmax']>12 else 'nessun allarme')
print('cavo tagliato: acceso dopo %.1f s; cavo ricollegato: spento dopo %.1f s'%(R[12].get('gon',-1)-8,R[13].get('goff',-1)-5))
print(f'una cella in allarme: {-1000*R[14]["i"]:.0f} mA, di cui 240 mA per la sirena di prova da 100 ohm')
