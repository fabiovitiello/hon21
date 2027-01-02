"""Genera index.html: schemi, componenti (dai file pcb/*-componenti.json) e risultati (da pcb/verifica.txt). Uso: python3 genera_pagina.py"""
import json, re, html, collections
# ---------------------------------------------------------------- disegno degli schemi
class S:
    def __init__(s,w,h): s.w,s.h,s.o=w,h,[]
    def w_(s,*p): s.o.append('<polyline class="w" points="'+' '.join(f'{x},{y}' for x,y in p)+'"/>')
    def dot(s,*p): [s.o.append(f'<circle class="d" cx="{x}" cy="{y}" r="3.2"/>') for x,y in p]
    def t(s,x,y,a,an='middle',c=''): s.o.append(f'<text x="{x}" y="{y}" text-anchor="{an}" class="{c}">{html.escape(a)}</text>')
    def p(s,d,c='c'): s.o.append(f'<path class="{c}" d="{d}"/>')
    def gnd(s,x,y): s.p(f'M{x-9} {y}H{x+9}M{x-5.5} {y+4}H{x+5.5}M{x-2} {y+8}H{x+2}')
    def due(s,k,x,y,v,ref,val,L=46,lato=1):
        """bipolo lungo L a partire da x,y; v=verticale"""
        a=(L-26)/2; T=f'transform="translate({x},{y})'+(' rotate(90)"' if v else '"')
        d={'R':f'M0 0H{a}M{a} -6H{a+26}V6H{a}ZM{a+26} 0H{L}','C':f'M0 0H{L/2-3}M{L/2-3} -9V9M{L/2+3} -9V9M{L/2+3} 0H{L}','L':f'M0 0H{a-1}'+'a3.5 5 0 0 1 7 0'*4+f'H{L}',
           'D':f'M0 0H{a+5}M{a+5} -8V8L{a+20} 0ZM{a+20} -8V8M{a+20} 0H{L}','K':f'M0 0H{a+5}M{a+20} -8V8L{a+5} 0ZM{a+5} -8V8M{a+20} 0H{L}'}[k]
        s.o.append(f'<path class="c" {T} d="{d}"/>')
        if v: s.t(x+12*lato,y+L/2-1,ref,'start' if lato>0 else 'end','b'); s.t(x+12*lato,y+L/2+12,val,'start' if lato>0 else 'end')
        else: s.t(x+L/2,y-25,ref,'middle','b'); s.t(x+L/2,y-13,val)
    def sh(s,k,x,y,ref,val,lato=1): s.due(k,x,y,1,ref,val,lato=lato); s.gnd(x,y+46); s.dot((x,y))
    def amp(s,x,y,ref): s.p(f'M{x} {y-24}L{x+44} {y}L{x} {y+24}Z','c f'); s.t(x+15,y+4,ref,c='b'); s.t(x+16,y+40,'PGA-122-75+'); return x+44
    def op(s,x,y,ref,su='−',giu='+'): s.p(f'M{x} {y-30}L{x+54} {y}L{x} {y+30}Z','c f'); s.t(x+9,y-11,su); s.t(x+9,y+19,giu); s.t(x+26,y+4,ref,c='b')
    def alim(s,x,y,t): s.p(f'M{x-8} {y}H{x+8}'); s.t(x,y-5,t,c='b')
    def choke(s,x,y,l,ca,cb):
        s.w_((x,y),(x,y-22)); s.due('L',x,y-68,1,l,'560n',lato=-1); s.w_((x,y-68),(x,y-86)); s.alim(x,y-86,'+9 V'); s.dot((x,y),(x,y-76)); s.w_((x,y-76),(x+34,y-76),(x+34,y-68))
        s.p(f'M{x+34} {y-68}V{y-60}M{x+25} {y-60}H{x+43}M{x+25} {y-54}H{x+43}M{x+34} {y-54}V{y-46}'); s.gnd(x+34,y-46); s.t(x+48,y-60,ca,'start','b'); s.t(x+48,y-48,cb,'start')
    def con(s,x,y,a,b,d=1): s.o.append(f'<circle class="c f" cx="{x}" cy="{y}" r="9"/><circle class="d" cx="{x}" cy="{y}" r="2.5"/>'); s.p(f'M{x} {y+9}V{y+20}'); s.gnd(x,y+20); s.t(x,y-28,a,c='b'); s.t(x,y-15,b)
    def svg(s,t): return f'<div class="scorri"><svg class="sch" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{t}">'+''.join(s.o)+'</svg></div>'
def alimenta(a,y,tx):
    a.con(40,y,'J3','12 V CC'); a.w_((49,y),(70,y)); a.due('D',70,y,0,'D3','SS14'); a.w_((116,y),(190,y)); a.sh('C',140,y,'C20','10u'); a.p(f'M190 {y-22}H270V{y+26}H190Z','c f'); a.t(230,y-4,'U3',c='b'); a.t(230,y+10,'NCP1117 ADJ')
    a.w_((270,y),(470,y)); a.due('R',300,y,1,'R20','120'); a.dot((300,y),(300,y+46)); a.w_((300,y+46),(230,y+46),(230,y+26)); a.due('R',300,y+46,1,'R21','750'); a.gnd(300,y+92); a.sh('C',370,y,'C21','22u'); a.due('R',440,y,1,'R22','3k3'); a.dot((440,y)); a.due('D',440,y+46,1,'LED1','verde'); a.gnd(440,y+92); a.alim(470,y,'+9 V')
    if tx: a.w_((470,y),(530,y)); a.p(f'M530 {y-22}H600V{y+26}H530Z','c f'); a.t(565,y-4,'U4',c='b'); a.t(565,y+10,'78L05'); a.w_((565,y+26),(565,y+40)); a.gnd(565,y+40); a.w_((600,y),(700,y)); a.sh('C',640,y,'C23','10u'); a.alim(700,y,'+5 V')
Y=130
t=S(1240,660); t.con(40,Y,'J1','ANTENNA'); t.w_((49,Y),(150,Y)); t.sh('R',80,Y,'R1','100k'); t.sh('K',125,Y,'D1','ESD'); t.due('C',150,Y,0,'C1','15p'); t.w_((196,Y),(215,Y)); t.sh('L',205,Y,'L1','47n'); t.due('C',215,Y,0,'C2','15p'); t.w_((261,Y),(285,Y)); x=t.amp(285,Y,'U1'); t.w_((x,Y),(390,Y)); t.choke(355,Y,'L2','C10 C11','100p+10n')
t.due('C',390,Y,0,'C3','1n'); t.w_((436,Y),(470,Y)); t.sh('R',455,Y,'R2','aperto',-1); t.due('R',470,Y,0,'R3','0 ohm'); t.w_((516,Y),(550,Y)); t.sh('R',530,Y,'R4','aperto'); t.due('C',550,Y,0,'C4','1n'); t.w_((596,Y),(620,Y)); x=t.amp(620,Y,'U2'); t.w_((x,Y),(730,Y)); t.choke(690,Y,'L3','C12 C13','100p+10n')
t.due('C',730,Y,0,'C5','1n'); t.w_((776,Y),(790,Y)); t.due('R',790,Y,0,'R5','68'); t.w_((836,Y),(960,Y)); t.dot((890,Y))
# laser
t.p('M925 40H1085V215H925Z','c tr'); t.t(980,34,'LD1  laser DFB 1310 nm','start','b'); t.w_((960,Y),(960,Y-14)); t.due('K',960,Y-60,1,'','',lato=1) if 0 else t.p(f'M960 {Y-14}V{Y-25}M951 {Y-25}H969M951 {Y-42}H969L960 {Y-25}ZM960 {Y-42}V60'); t.t(976,Y-30,'laser','start'); t.p(f'M1000 {Y-30}l16 -8m0 0l-5 -1m5 1l-3 4')
t.w_((960,60),(1045,60),(1045,Y-5)); t.dot((960,60)); t.p(f'M1045 {Y-5}V{Y+5}M1036 {Y+5}H1054M1036 {Y+22}H1054L1045 {Y+5}ZM1045 {Y+22}V{Y+110}'); t.t(1060,Y+18,'PD','start'); t.p('M1085 90C1120 90 1120 130 1160 130','w fi'); t.t(1162,134,'FIBRA SC/APC','start','b') if 0 else t.t(1165,114,'FIBRA SC/APC',c='b')
t.w_((960,60),(960,22)); t.dot((960,48)); t.alim(960,18,'+5 V'); t.w_((960,48),(905,48)); t.p('M905 48V56M896 56H914M896 62H914M905 62V70'); t.gnd(905,70); t.t(890,58,'C6 C7','end','b'); t.t(890,70,'100p+10n','end')
t.t(951,Y+14,'4'); t.t(951,54,'2','end'); t.t(1036,Y+45,'1')
# polarizzazione
t.due('L',890,Y,1,'L4','560n',lato=-1); t.w_((890,Y+46),(890,232)); t.p('M868 240V268M868 246L890 232M868 262L890 276M890 276l-9 -1m9 1l-4 -8'); t.t(900,250,'Q1','start','b'); t.t(900,262,'BC817-40','start'); t.w_((890,276),(890,300)); t.sh('R',890,300,'R14','20'); t.w_((868,254),(790,254)); t.dot((820,254)); t.due('R',820,254,1,'R13','1k'); t.gnd(820,300); t.due('R',744,254,0,'R12','1k5')
# potenza: PD, integratore
t.w_((1045,240),(1045,262)); t.dot((1045,262)); t.sh('R',1045,262,'R10','4k7'); t.w_((1045,262),(1110,262)); t.sh('C',1110,262,'C14','10n'); t.t(1165,258,'TP2 · PD',c='b'); t.w_((1110,262),(1140,262))
t.t(430,321,'PD',c='b'); t.w_((445,317),(460,317)); t.due('R',460,317,0,'R11','10k'); t.w_((506,317),(600,317)); t.op(600,328,'U5A'); t.w_((654,328),(700,328),(700,254),(744,254)); t.dot((700,254),(560,317)); t.w_((560,317),(560,254),(610,254)); t.due('C',610,254,0,'C15','100n'); t.w_((656,254),(700,254))
t.w_((600,347),(560,347),(560,372),(420,372));  t.sh('C',540,372,'C16','10u'); t.due('R',374,372,0,'R16','47k'); t.w_((374,372),(330,372)); t.sh('R',355,372,'R17','1M')
t.due('R',300,300,1,'R15','22k',lato=-1); t.alim(300,300,'+5 V'); t.p('M294 352H306V392H294ZM300 346V352M300 392V398M330 372H308M308 372l6 -4m-6 4l6 4','c f'); t.gnd(300,398); t.t(286,368,'RV1','end','b'); t.t(286,381,'10k potenza','end')
# guasto
t.w_((890,300),(960,300),(960,395)) ; t.t(968,345,'TP1','start','b'); t.w_((960,395),(960,437),(980,437)) ; t.due('R',980,437,0,'R24','10k'); t.w_((1026,437),(1080,437)); t.sh('C',1045,437,'C17','100n',-1); t.op(1080,426,'U5B'); 
t.w_((1080,415),(1060,415),(1060,395),(1120,395)); t.due('R',1120,349,1,'R18','22k'); t.alim(1120,349,'+5 V'); t.dot((1120,395)); t.w_((1120,395),(1185,395)); t.due('R',1185,395,1,'R19','4k7',lato=-1) if 0 else t.sh('R',1185,395,'R19','4k7')
t.w_((1134,426),(1150,426),(1150,470)); t.due('R',1150,470,1,'R25','1k'); t.due('D',1150,516,1,'LED2','rosso'); t.gnd(1150,562)
alimenta(t,530,True)
r=S(960,430); r.p('M30 40H215V215H30Z','c tr'); r.t(36,206,'PD1  fotodiodo InGaAs','start','b'); r.p('M30 90C10 90 10 60 2 60','w fi'); r.t(36,232,'FIBRA SC/APC','start','b'); r.p(f'M160 60V85M151 85H169M151 102H169L160 85ZM160 102V{Y}'); r.t(150,98,'luce','end'); r.p('M110 76l26 10m0 0l-6 -5m6 5l-7 1')
r.w_((160,60),(160,22),(255,22)); r.due('R',209,22+0,0,'','') if 0 else None; r.t(172,Y-4,'2','start'); r.t(172,58,'3','start')
r.w_((160,22),(270,22)); r.dot((245,22)); r.p('M245 22V34M236 34H254M236 40H254M245 40V50'); r.gnd(245,50); r.t(262,40,'C6 C7','start','b'); r.t(262,52,'100p+10n','start'); r.p('M270 22H280M280 16H306V28H280ZM306 22H330'); r.t(293,11,'R6  1k',c='b'); r.alim(330,22,'+9 V')
r.w_((160,Y),(300,Y)); r.dot((260,Y)); r.due('L',260,Y,1,'L1','560n',lato=-1); r.w_((260,176),(260,200),(330,200)); r.dot((260,200)); r.sh('R',260,200,'R7','1k',-1); r.sh('C',300,200,'C8','10n'); r.t(360,204,'TP1 · SE',c='b')
r.due('C',300,Y,0,'C1','1n'); r.w_((346,Y),(390,Y)); x=r.amp(390,Y,'U1'); r.w_((x,Y),(500,Y)); r.choke(465,Y,'L2','C10 C11','100p+10n'); r.due('C',500,Y,0,'C2','1n'); r.w_((546,Y),(620,Y)); r.sh('R',590,Y,'R1','150'); r.due('R',620,Y,0,'R2','110'); r.w_((666,Y),(900,Y)); r.sh('R',690,Y,'R3','150'); r.sh('K',800,Y,'D1','ESD'); r.con(909,Y,'J2','TV')
r.t(580,301,'SE',c='b'); r.w_((592,297),(610,297)); r.due('R',610,297,0,'R8','10k'); r.w_((656,297),(740,297)); r.sh('C',685,297,'C9','100n',-1); r.op(740,308,'U4','+','−'); r.w_((794,308),(830,308)); r.due('R',830,308,0,'R11','3k3'); r.due('D',876,308,0,'LED2','luce OK'); r.w_((922,308),(940,308),(940,318)); r.gnd(940,318)
r.w_((740,319),(725,319),(725,365),(775,365)); r.dot((775,365)); r.w_((775,365),(840,365)); r.due('R',840,365,0,'R10','330k'); r.w_((886,365),(910,365)); r.alim(910,365,'+9 V'); r.due('R',775,365,1,'R9','10k'); r.gnd(775,411)
alimenta(r,310,False)
# ---------------------------------------------------------------- tabelle
def bom(n):
    g=collections.OrderedDict()
    for ref,val,nota in sorted(json.load(open(f'pcb/{n}-componenti.json')),key=lambda q:(re.sub(r'\d','',q[0]),int(re.sub(r'\D','',q[0])))):
        if ref[0]=='H' or ref[:2]=='TP': continue
        g.setdefault((val,nota),[]).append(ref)
    return '<div class="scorri"><table><thead><tr><th>Sigle<th>Pz<th>Valore<th>Tipo</thead><tbody>'+''.join(f'<tr><td>{", ".join(r)}<td>{len(r)}<td>{html.escape(v)}<td>{html.escape(q) or "–"}' for (v,q),r in g.items())+'</tbody></table></div>'
V=open('pcb/verifica.txt').read(); righe=re.findall(r'^\s+(\d+) \|\s+(\d+) dB \|\s+(\d+) - (\d+)\s+\|\s+(\d+) \|\s+(\d+)%',V,re.M); tot=re.search(r'TUTTO OK \((\d+) su',V)[1]
liv='<div class="scorri"><table><thead><tr><th>Antenna, dBµV<th>Attenuatore TX<th>Presa TV, dBµV<th>C/N, dB</thead><tbody>'+''.join(f'<tr><td>{a}<td>{b} dB<td>{c}–{d}<td>{e}' for a,b,c,d,e,_ in righe)+'</tbody></table></div>'
T=open('pagina.html').read()
for k,v in {'SCH_TX':t.svg('Schema del trasmettitore'),'SCH_RX':r.svg('Schema del ricevitore'),'BOM_TX':bom('tx'),'BOM_RX':bom('rx'),'LIVELLI':liv,'PROVE':tot}.items(): T=T.replace('{{'+k+'}}',v)
assert '{{' not in T; open('index.html','w').write(T)
