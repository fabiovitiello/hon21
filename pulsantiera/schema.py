R='#c62828';N='#1a1a1a';o=[]
def l(x1,y1,x2,y2,c=R,w=3):o.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" fill="none"/>')
def t(x,y,s,z=17,a='middle',c=N,w=400):o.append(f'<text x="{x}" y="{y}" font-size="{z}" text-anchor="{a}" fill="{c}" font-weight="{w}">{s}</text>')
def dot(x,y,c=R):o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>')
def fuse(x,y,s):o.append(f'<rect x="{x-32}" y="{y-12}" width="64" height="24" fill="#fff" stroke="{R}" stroke-width="2.5"/>');l(x-32,y,x+32,y,R,2);t(x,y-20,s,17,w=700)
t(50,48,'Pulsantiera barca 12 V: schema di cablaggio con la scheda',28,'start',w=700)
t(50,76,'Interruttori disegnati su OFF. Un portafusibile per ogni interruttore, sempre prima della levetta. Le zone verdi sono sulla scheda.',17,'start')
X=340;Z=1190;ys=[190+i*105 for i in range(6)]
fine=[]
def ling(x,y,s,c=R):fine.append(f'<rect x="{x-15}" y="{y-9}" width="30" height="18" rx="3" fill="#fff" stroke="{c}" stroke-width="2"/>');fine.append(f'<text x="{x}" y="{y+5}" font-size="12" text-anchor="middle" font-weight="700">{s}</text>')
o.append('<rect x="326" y="130" width="68" height="620" rx="8" fill="#d9efdf"/><rect x="728" y="130" width="224" height="650" rx="8" fill="#d9efdf"/><rect x="1106" y="130" width="98" height="650" rx="8" fill="#d9efdf"/>')
# batteria
o.append(f'<rect x="50" y="330" width="110" height="150" rx="6" fill="#f1f1f1" stroke="{N}" stroke-width="2.5"/>')
t(105,395,'Batteria',18,w=700);t(105,418,'12 V',18);t(105,356,'+',26,c=R,w=700);t(105,470,'−',26,w=700)
l(105,330,105,190);l(105,190,X,190,R,5);l(105,330,105,190,R,5);fuse(175,190,'30 A');o.append(f'<rect x="238" y="176" width="60" height="28" fill="#fff"/>');dot(238,190);l(238,190,290,166);o.append(f'<circle cx="298" cy="190" r="5" fill="#fff" stroke="{R}" stroke-width="2.5"/>');t(262,152,'Staccabatteria',14,w=700)
t(215,225,'generale, entro',14);t(215,243,'20 cm dal polo +',14);t(215,268,'rosso 6 mm²',14,c=R)
l(105,480,105,840,N,5);l(105,840,Z,840,N,5);l(Z,840,Z,715,N,5);t(215,830,'nero 6 mm²',14)
l(X,140,X,740,R,11);l(Z,165,Z,740,N,11)
t(X,118,'Perno +12 V (J1)',17,c=R,w=700);t(Z-22,150,'Perno − (J2)',17,w=700)
D=[('LUCI DI VIA','5 A'),('FONDA','3 A'),('SENTINA','valore di targa della pompa'),('CABINA','5 A'),('VHF-GPS','8 A'),('PRESA 12 V','10 A')]
for (n,a),y in zip(D,ys):
 dot(X,y);l(X,y,640,y);fuse(480,y,a);t(430,y+24,'punta',13);t(532,y+24,'lato',13);ling(X+32,y,'F');ling(752,y,'S');ling(930,y,'M+');ling(1128,y,'M−',N)
 dot(640,y);l(640,y,692,y-26);o.append(f'<circle cx="700" cy="{y}" r="5" fill="#fff" stroke="{R}" stroke-width="2.5"/>')
 t(636,y+24,'basso',13);t(704,y+24,'alto',13)
 l(705,y,960,y);l(1100,y,Z,y,N);dot(Z,y,N);dot(790,y)
 o.append(f'<rect x="960" y="{y-22}" width="140" height="44" rx="4" fill="#fff" stroke="{N}" stroke-width="2.5"/>');t(1030,y+6,n,17,w=700)
 v=y+46;l(790,y,790,v,R,2);l(790,v,885,v,R,2);l(905,v,1160,v,N,2);l(1160,v,1160,y,N,2);dot(1160,y,N);o.append(f'<rect x="800" y="{v-8}" width="46" height="16" fill="#fff" stroke="{R}" stroke-width="2"/>');t(823,v+5,'1k',13)
 o.append(f'<rect x="870" y="{v-15}" width="50" height="30" rx="4" fill="#fff" stroke="#888" stroke-width="1.5"/><path d="M870 {v}H885" stroke="{R}" stroke-width="2"/><path d="M905 {v}H920" stroke="{N}" stroke-width="2"/>')
 o.append(f'<path d="M885 {v-11}L905 {v}L885 {v+11}Z" fill="#2e9e4f"/><path d="M905 {v-11}V{v+11}" stroke="{N}" stroke-width="2.5"/>');t(926,v+17,'spia LED 2 V, sul pannello',12,'start')
t(480,118,'Portafusibile',17,w=700);t(670,118,'Interruttore',17,w=700);t(1030,118,'Utenza',17,w=700)
for i,s in enumerate(['Utenze: positivo e negativo 2,5 mm². Spie: 0,5 mm², due fili fino al morsetto L, LED senza resistenza interna. Con tutto acceso, totale sotto 24 A.','Fusibili ipotizzati: vanno verificati sulle utenze vere. Il generale deve poter interrompere la corrente di corto della batteria (tipo MRBF).',
 'Non disegnati: i diodi D1-D6 (1N5408) sulla scheda, in parallelo a ogni uscita, fascia bianca verso il +.','L’alimentazione arriva sempre al contatto in punta del portafusibile, mai a quello laterale.',
 'Un eventuale galleggiante automatico di sentina va su una linea a parte dalla batteria, con il suo fusibile: non passa da questa pulsantiera.']):t(50,885+i*26,s,16,'start')
o+=fine
open('schema.html','w').write('<meta charset=utf-8><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1270" height="1015" font-family="Arial,sans-serif"><rect width="100%" height="100%" fill="#fff"/>'+''.join(o)+'</svg>')
