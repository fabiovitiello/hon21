"""Genera lista-spesa.pdf. Le quantità montate vengono dai file pcb/*-componenti.json. Uso: python3 genera_lista.py (serve Playwright per Node)"""
import json, subprocess, tempfile, os, re, html
C=[(n.upper(),r,v,q) for n in('tx','rx') for r,v,q in json.load(open(f'pcb/{n}-componenti.json')) if r[0]!='H' and r[:2]!='TP' and v!='aperto']
usati=set()
def dove(sigle):
    """sigle: 'TX U1 U2, RX U1' -> controlla che esistano e le conta"""
    n=0
    for g in sigle.split(', '):
        s,*rr=g.split(); 
        for r in rr: assert (s,r) not in usati and any(c[:2]==(s,r) for c in C),(s,r); usati.add((s,r)); n+=1
    return n
def sez(t,righe):
    o=f'<section><h2>{t}</h2><table><thead><tr><th><th>Componente<th>Dove va<th>Serve<th>Compra</thead><tbody>'
    for d,w,*q in righe:
        serve,compra=(dove(w),q[0]) if len(q)==1 else q
        assert not(isinstance(serve,int) and isinstance(compra,int) and compra<serve),d
        o+=f'<tr><td><i></i><td>{d}<td>{w}<td>{serve}<td>{compra}'
    return o+'</tbody></table></section>'
K=' 0805 1%'
H=sez('1. Da trovare per primi, prima di ordinare le schede',[
 ('Laser DFB 1310 nm 2 mW <b>AOI DFB-1310-C5-2-A-SA-A-C</b>: fibra con SC/APC e <b>piedini tipo C</b> (non tipo A)','TX LD1',1),
 ('Fotodiodo analogico InGaAs <b>Lasermate R13A-PCA-1</b>: fibra con SC/APC, con flangia','RX PD1',1),
 ('Connettore F femmina 75 Ω, a bordo scheda da 1,6 mm *','TX J1, RX J2',3),
 ('Amplificatore Mini-Circuits <b>PGA-122-75+</b>, SOT-89 (versione da 75 Ω)','TX U1 U2, RX U1',4)])
H+=sez('2. Integrati, diodi e LED',[
 ('NCP1117DTADJ, regolatore regolabile, DPAK (non la versione a tensione fissa)','TX U3, RX U3',3),('78L05, regolatore 5 V, SOT-89, piedini 1 uscita, 2 massa, 3 ingresso','TX U4',2),
 ('MCP6002, SOIC-8 (MCP6002-I/SN)','TX U5',2),('LM321, SOT-23-5','RX U4',2),('BC817-40, SOT-23','TX Q1',3),('SS14, Schottky, SMA','TX D3, RX D3',4),('PESD5V0F1BL, protezione scariche, SOD-882','TX D1, RX D1',5),
 ('LED verde 0805','TX LED1, RX LED1 LED2',6),('LED rosso 0805','TX LED2',3)])
H+=sez('3. Bobine',[('560 nH 0603, almeno 200 mA, efficace fino a 700 MHz *','TX L2 L3 L4, RX L1 L2',8),('47 nH 0603, per alta frequenza','TX L1',3)])
H+=sez('4. Condensatori ceramici',[
 ('15 pF C0G 0603','TX C1 C2',5),('100 pF C0G 0603','TX C6 C10 C12, RX C6 C10',10),('1 nF 0603, 50 V','TX C3 C4 C5, RX C1 C2',10),('10 nF X7R 0603, 50 V','TX C7 C11 C13, RX C7 C8 C11',10),
 ('10 nF X7R 0805, 50 V','TX C14',3),('100 nF X7R 0805, 50 V','TX C15 C17 C24, RX C9 C23',10),('10 µF X7R 1206, 25 V','TX C16 C20 C23, RX C20',6),('22 µF 1206, 16 V o più, X7R o X5R','TX C21, RX C21',4)])
H+=sez('5. Resistenze',[
 ('0 Ω 0603','TX R3',5),('100 kΩ 0603','TX R1',5),('110 Ω 0603 1%','RX R2',5),('150 Ω 0603 1%','RX R1 R3',10),
 ('20 Ω'+K,'TX R14',5),('68 Ω'+K,'TX R5',5),('120 Ω'+K,'TX R20, RX R20',5),('750 Ω'+K,'TX R21, RX R21',5),('1 kΩ'+K,'TX R13 R25, RX R6 R7',10),('1,5 kΩ'+K,'TX R12',5),('3,3 kΩ'+K,'TX R22, RX R11 R22',10),
 ('4,7 kΩ'+K,'TX R10 R19',5),('10 kΩ'+K,'TX R11 R24, RX R8 R9',10),('22 kΩ'+K,'TX R15 R18',5),('47 kΩ'+K,'TX R16',5),('330 kΩ'+K,'RX R10',5),('1 MΩ'+K,'TX R17',5),
 ('Trimmer 10 kΩ 25 giri Bourns 3296W-1-103','TX RV1',2),
 ('91 Ω e 374 Ω 0603 1%, solo per l\'attenuatore da 20 dB','TX R2-R4','se serve','5 + 5')])
H+=sez('6. Schede e fissaggio',[
 ('Presa 12 V da stampato, 5,5 × 2,1 mm','TX J3, RX J3',3),('Circuito stampato TX (tx-gerber.zip), FR4 1,6 mm, rame 35 µm','–',1,'minimo del produttore'),('Circuito stampato RX (rx-gerber.zip), FR4 1,6 mm, rame 35 µm','–',1,'minimo del produttore'),
 ('Distanziale M3 da 8 mm o più, con due viti M3','angoli delle schede',8,8),('Vite M2 × 8 mm con dado','flange di LD1 e PD1',4,6)])
H+=sez('7. Collegamento in casa',[
 ('Alimentatore 12 V CC stabilizzato, 1 A, spina 5,5 × 2,1 mm, positivo al centro','TX e RX',2,2),('Fibra monomodale G.657.A2 con SC/APC ai due capi','da TX a RX','a misura','a misura'),('Adattatore SC/APC femmina-femmina, monomodale','ai capi della fibra',2,2),
 ('Salviette o penna per pulire i connettori ottici','SC/APC',1,1),('Cavo coassiale 75 Ω con spine F','antenna-TX e RX-TV',2,2),('Adattatore da F a presa TV (IEC), se la TV non ha attacco F','TV',1,1)])
m=[c[:2] for c in C if c[:2] not in usati]; assert not m,m
T=f'''<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>Lista della spesa: antenna TV su fibra ottica</title><style>
*{{box-sizing:border-box}}body{{margin:0;font:9.5pt/1.35 Arial,"Liberation Sans",sans-serif;color:#15202c}}h1{{font-size:24pt;line-height:1.1;margin:0 0 2mm;color:#0b4f9e}}h2{{font-size:11.5pt;margin:5mm 0 1mm;break-after:avoid}}p{{margin:0 0 2mm}}
table{{border-collapse:collapse;width:100%;table-layout:fixed}}th,td{{text-align:left;vertical-align:top;padding:1.15mm 3mm 1.15mm 0;border-bottom:.25mm solid #cfd8e1}}th{{font-size:8.5pt;color:#536272}}tr{{break-inside:avoid}}thead{{display:table-header-group}}
th:nth-child(1){{width:7mm}}th:nth-child(3){{width:45mm}}th:nth-child(4){{width:17mm}}th:nth-child(5){{width:23mm}}i{{display:block;width:3.4mm;height:3.4mm;border:.35mm solid #15202c}}
.n{{margin-top:6mm;break-inside:avoid}}@page{{size:A4;margin:14mm 16mm 16mm}}</style></head><body><h1>Lista della spesa</h1>
<p>Antenna TV su fibra ottica: <b>una scheda TX e una RX</b>, revisione 1. «Serve» è la quantità montata; «Compra» comprende qualche ricambio.</p>
<p><b>Progetto mai costruito né collaudato, solo simulato.</b> Compra prima i pezzi del gruppo 1: se il laser non si trova o il connettore F non combacia con le piazzole, le schede vanno modificate.</p>{H}
<div class="n"><p><b>* Da confermare.</b> Connettore F: manca un disegno quotato, quindi misura il pezzo e confrontalo con la pagina in scala 1:1 di documentazione.pdf prima di ordinare le schede. Bobine da 560 nH: guarda nella scheda tecnica che la frequenza di risonanza e la corrente siano adatte.</p>
<p><b>Attenuatore di TX.</b> Con 0 dB si monta solo R3 da 0 Ω. Con 10 dB servono due resistenze da 150 Ω (R2, R4) e una da 110 Ω (R3), già comprese nei ricambi. Con 20 dB, due da 91 Ω e una da 374 Ω.</p>
<p><b>Montaggio.</b> Quasi tutti i pezzi sono a montaggio superficiale, alcuni lunghi 1 mm. Se ordini le schede già montate, il produttore può fornire i gruppi da 2 a 5: chiedi comunque a parte laser e fotodiodo, da saldare per ultimi.</p></div></body></html>'''
d=tempfile.mkdtemp(); open(d+'/l.html','w').write(T); open(d+'/p.js','w').write('''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();await p.goto('file://'+process.argv[2]);
await p.pdf({path:process.argv[3],preferCSSPageSize:true,printBackground:true,displayHeaderFooter:true,headerTemplate:'<span></span>',footerTemplate:'<div style="font:8px Arial;width:100%;padding:0 16mm;display:flex;justify-content:space-between"><span>Antenna TV su fibra ottica · revisione 1</span><span class="pageNumber"></span></div>'});await b.close()})()''')
subprocess.run(['node',d+'/p.js',d+'/l.html',os.path.abspath('lista-spesa.pdf')],check=True)
