"""Prove con galleggianti: sciacquio (contatto breve), umidita' nei cavi, rilascio. Usa le reti della scheda."""
import re,subprocess
src=open('verifica_pcb.py').read(); exec(src[:src.index('ok=True')])
vero=subprocess.run
def sim(dur=None,rc=100):
    cap={}
    def f(*a,**k):
        t=k['input']; sw=g('J1',3,4)
        if dur: t=t.replace(f'RC {sw} {rc}',f'SC {sw} ct 0 SC\nVT ct 0 PULSE(0 1 .5 1u 1u {dur} 100)\n.model SC SW(VT=.5 RON=100 ROFF=1e9)')
        fine=.5+(dur or 1)+12
        o=P['J1','7']
        t=t.replace('tran .5m 1.5',f'tran 2m {fine}').replace('quit\n',f'meas tran vmax max v({o})\nmeas tran ton when v({o})=12 rise=1\nmeas tran toff when v({o})=12 fall=1\nquit\n')
        r=vero(['ngspice','-b','/dev/stdin'],input=t,capture_output=True,text=True); cap['o']=r.stdout; return r
    subprocess.run=f; deck(24,1,rc=rc); subprocess.run=vero
    v={n:float(x) for n,x in re.findall(r'(vmax|ton|toff)\s+=\s+([-\d.e+]+)',cap['o'])}
    return v
v=sim(3); print(f'contatto stabile: scatta dopo {1000*(v["ton"]-.5):.0f} ms, rilascia dopo {1000*(v["toff"]-3.5):.0f} ms')
for d in (.05,.1,.15,.3): print(f'contatto di {1000*d:.0f} ms:','allarme' if sim(d)['vmax']>12 else 'ignorato')
for k in (2000,5000,10000,15000,20000,47000): print(f'resistenza cavo/contatto {k/1000:.0f} kohm:','allarme' if sim(None,k)['vmax']>12 else 'nessun allarme')
