"""Confronta il programma con formule note. Esito atteso: TUTTO OK."""
import copy
import glob
import json
import math
import os
import sys
import tempfile

import numpy as np

import bobine as B

ok = True


def prova(nome, trovato, atteso, tolleranza):
    global ok
    err = abs(trovato - atteso) / (abs(atteso) or 1)
    bene = err <= tolleranza
    ok &= bene
    print(f"{'ok  ' if bene else 'ERRORE'} {nome}: {trovato:.6g}, atteso {atteso:.6g} (scarto {err:.2%})")


def conf(f=0, **b):
    b = {"forma": "solenoide", "spire": 1, "diametro_mm": 1, "isolante_mm": 0, **b}
    return dict(bobine=[b], frequenza_Hz=f, corrente_A=1, collegamento="serie")


def calcola(c):
    b = B.prepara(c)
    return b, B.elettrico(c, b)


# spira: raggio dell'asse del filo 50 mm (49,5 + 0,5)
c = conf(raggio_mm=49.5, passo_mm=1)
b, e = calcola(c)
R = 0.05
prova("spira, campo al centro", np.linalg.norm(B.campo([[0, 0, 0]], b)[0, 0]), B.MU0 / (2 * R), 2e-3)
z = 0.07
prova("spira, campo sull'asse a 70 mm", B.campo([[0, 0, z]], b)[0, 0, 2],
      B.MU0 * R**2 / (2 * (R**2 + z**2)**1.5), 2e-2 * .5)
prova("spira, induttanza in continua", e["L"][0, 0], B.MU0 * R * (math.log(8 * R / 5e-4) - 1.75), 1e-2)
prova("spira, resistenza", e["rdc"][0], B.RHO20 * 2 * math.pi * R / (math.pi * 25e-8), 3e-3)

# solenoide lungo: campo mu0 n I (con correzione delle estremità) e induttanza (Nagaoka)
c = conf(raggio_mm=9.5, spire=200, passo_mm=1)
b, e = calcola(c)
l, r = 0.2, 0.01
prova("solenoide, campo al centro", B.campo([[0, 0, 0]], b)[0, 0, 2],
      B.MU0 * 1000 * l / math.sqrt(l * l + 4 * r * r), 5e-3)
# Nagaoka vale per una lamina di corrente: per il filo tondo si toglie la correzione di Rosa
prova("solenoide, induttanza (Nagaoka e Rosa)", e["L"][0, 0], B.MU0 * 200**2 * math.pi * r * r / l * 0.9588
      - B.MU0 * r * 200 * (1.25 - math.log(2) + 0.33), 5e-3)

# solenoide a più strati: formula di Wheeler (precisa a circa 1-2 %)
c = conf(raggio_mm=20, spire=200, strati=4)
b, e = calcola(c)
a, h, s = 22, 50, 4
prova("solenoide 4 strati, induttanza (Wheeler)", e["L"][0, 0],
      31.6e-6 * 200**2 * (a / 1e3)**2 / ((6 * a + 9 * h + 10 * s) / 1e3), 3e-2)

# Helmholtz
c = json.load(open(os.path.join(B.CARTELLA, "esempi", "helmholtz.json")))
for q in c["bobine"]:
    q.update(raggio_mm=99.5, spire=1, strati=1, posizione_mm=[0, 0, math.copysign(50, q["posizione_mm"][2])],
             sezione_mm2=None, diametro_mm=1, isolante_mm=0, passo_mm=1)
b, e = calcola(c)
prova("Helmholtz, campo al centro", B.campo([[0, 0, 0]], b)[:, 0, 2].sum(), 0.8**1.5 * B.MU0 / 0.1, 2e-3)
# mutua tra due spire coassiali (Maxwell, integrale numerico)
fi = np.linspace(0, 2 * math.pi, 20001)[:-1]
M = B.MU0 / 2 * 0.01 * np.mean(np.cos(fi) / np.sqrt(0.01 + 2 * 0.01 * (1 - np.cos(fi)))) * 2 * math.pi
prova("due spire, mutua induttanza", e["L"][0, 1], M, 5e-3)

# toroide: campo mu0 N I / (2 pi r)
c = conf(forma="toroide", raggio_mm=50, raggio_sezione_mm=10, spire=200)
b, e = calcola(c)
prova("toroide, campo interno", abs(B.campo([[0.05, 0, 0]], b)[0, 0, 1]), B.MU0 * 200 / (2 * math.pi * 0.05), 1e-2)

c["bobine"][0]["strati"] = 1
prova("toroide, media dentro l'anello", B.analizza(c, 4000)["ris"]["campo"]["anello"], B.MU0 * 200 / (2 * math.pi * 0.05), 1e-2)

# bobina quadrata: campo al centro di una spira quadrata
c = conf(forma="rettangolare", lato_x_mm=99, lato_y_mm=99, raggio_angoli_mm=0, passo_mm=1)
b, e = calcola(c)
prova("spira quadrata, campo al centro", np.linalg.norm(B.campo([[0, 0, 0]], b)[0, 0]),
      2 * math.sqrt(2) * B.MU0 / (math.pi * 0.1), 5e-3)

# filo diritto: effetto pelle (rame 1 mm a 1 MHz) con le funzioni di Bessel in serie
def bessel(n, x):
    t = (x / 2)**n / math.factorial(n)
    s = t
    for k in range(1, 80):
        t = -t * (x / 2)**2 / (k * (k + n))
        s += t
    return s


c = dict(bobine=[dict(forma="punti", punti_mm=[[0, 0, i * 10] for i in range(101)], diametro_mm=1)],
         frequenza_Hz=1e6, corrente_A=1)
b, e = calcola(c)
k = np.sqrt(-2j * math.pi * 1e6 * B.MU0 / B.RHO20)
x = k * 5e-4
prova("filo diritto, resistenza a 1 MHz", e["R"][0, 0], (k * B.RHO20 / (2 * math.pi * 5e-4) * bessel(0, x) / bessel(1, x)).real, 1e-3)
prova("perdite di prossimità, J2/J0", abs((2 * B.rapporto_bessel(x) / x - 1) - bessel(2, x) / bessel(0, x)), 0, 1e-9)
prova("filo diritto 1 m, induttanza a 1 MHz (esterna + interna)", e["L"][0, 0],
      2e-7 * (math.log(2 / 5e-4) - 1) + (k * B.RHO20 / (2 * math.pi * 5e-4) * bessel(0, x) / bessel(1, x)).imag / (2 * math.pi * 1e6), 5e-3)

# prossimità: due fili paralleli, il campo dell'uno (mu0 I / 2 pi d) scalda l'altro
p = [[0, 0, i * 5] for i in range(201)]
c = dict(bobine=[dict(forma="punti", punti_mm=p, diametro_mm=1),
                 dict(forma="punti", punti_mm=[[5, 0, z] for _, _, z in p], diametro_mm=1)],
         frequenza_Hz=5e3, corrente_A=1)
b, e = calcola(c)
w = 2 * math.pi * 5e3
prova("prossimità tra due fili a 5 kHz", (e["R"] @ [1, 1]).sum() - 2 * B.matrici(b[:1], 5e3, B.RHO20)[1][0],
      2 * math.pi * w**2 * (B.MU0 / (2 * math.pi * 5e-3))**2 * 5e-4**4 / (4 * B.RHO20), 2e-2)

# campo dentro il rame: lineare col raggio
prova("campo dentro il filo a metà raggio", np.linalg.norm(B.campo([[2.5e-4, 0, 0.505]], b, np.float64)[0, 0]),
      B.MU0 / (2 * math.pi * 5e-4) / 2, 5e-3)

# circuito
c = json.load(open(os.path.join(B.CARTELLA, "esempi", "trasformatore_in_aria.json")))
b, e = calcola(c)
prova("secondario aperto, tensione indotta", abs(e["ten"][1]),
      abs(e["Z"][0, 1] * e["cor"][0]), 1e-9)
c["bobine"][1].update(aperta=False, tensione_V=0)
b, e = calcola(c)
prova("secondario in corto, tensione nulla", abs(e["ten"][1]), 0, 1e-9)
prova("potenza fornita = calore", (e["ten"] @ e["cor"].conj()).real, (e["cor"].conj() @ e["R"] @ e["cor"]).real, 1e-6)
zcc = e["cor"][1]
del c["bobine"][1]["tensione_V"]
for r in (0, 1.5, 1e9):
    c["bobine"][1]["carico_ohm"] = r
    b, e = calcola(c)
    z, i = e["Z"], e["cor"]
    prova(f"carico {r:g} ohm, impedenza riflessa sul primario", abs(e["ten"][0] / i[0]),
          abs(z[0, 0] - z[0, 1]**2 / (z[1, 1] + r)), 1e-9)
    prova(f"carico {r:g} ohm, corrente nel secondario", abs(i[1]), abs(z[0, 1] * i[0] / (z[1, 1] + r)), 1e-9)
    prova(f"carico {r:g} ohm, legge di Ohm", abs(e["ten"][1] + r * i[1]), 0, 1e-6)
    if r == 0:
        prova("carico nullo = cortocircuito", abs(i[1]), abs(zcc), 1e-9)
    t = B.riassunto(c, b, e)["totale"]
    if r == 1.5:
        prova("carico, potenza fornita dal primario", t["Pfornita"], (e["ten"][0] * i[0].conjugate()).real, 1e-6)
c = json.load(open(os.path.join(B.CARTELLA, "esempi", "helmholtz.json")))
c.update(corrente_A=None, tensione_V=10, frequenza_Hz=50, collegamento="parallelo")
b, e = calcola(c)
prova("parallelo, tensione su ogni bobina", abs(e["ten"][1]), 10, 1e-9)

if len(sys.argv) > 1 and sys.argv[1] == "formule":
    esempi = []
else:
    esempi = sorted(glob.glob(os.path.join(B.CARTELLA, "esempi", "*.json")))

# tutti gli esempi si calcolano; le linee di un campo devono avere punti validi
for n in esempi:
    d = B.analizza(json.load(open(n)), 4000)
    json.dumps(d, allow_nan=False)
    prova(f"esempio {os.path.basename(n)}: linee trovate", float(min(len(s["l"]) for s in d["linee"]) >= 6), 1, 0)

# CSV: tra due bobine opposte il campo sull'asse deve cambiare segno
with tempfile.TemporaryDirectory() as t:
    B.scrivi_csv(json.load(open(os.path.join(B.CARTELLA, "esempi", "bobine_opposte.json"))), os.path.join(t, "a.csv"), 41)
    v = np.loadtxt(os.path.join(t, "a.csv"), delimiter=",", skiprows=1)
prova("CSV bobine opposte, simmetria con segno", v[10, 6], -v[30, 6], 1e-2)

# trasformatore a lamierini
import trasformatore as T  # noqa: E402

c = json.load(open(os.path.join(B.CARTELLA, "esempi", "trasformatore_a_lamierini.json")))
t = T.Trasformatore(c)
t.g.coefficienti([np.full(t.g.forma, B.MU0)] * 3)          # senza ferro: deve tornare Biot-Savart
_, fl = t.g.risolvi(t.t[0])
prova("volumi finiti senza ferro, campo al centro", t.g.celle(fl)[2][0, 0, 0],
      B.campo([[1e-4, 1e-4, 1e-4]], t.fili[:1], np.float64)[0, 0, 2], 3e-2)
r = t.calcola()
prova("lamierini, induzione da E = 4,44 f N B A", r["b"], r["e"] / (math.sqrt(2) * math.pi * 50 * 740 * t.area), 1e-2)
p1 = (r["v1"] * r["i1"].conjugate()).real
prova("lamierini, bilancio delle potenze", p1, abs(r["i1"])**2 * r["r1"] + abs(r["i2"])**2 * (r["r2"] + t.carico)
      + r["pp"] + r["pi"], 2e-3)
v = t.avv
tra = v[1]["dentro"] - v[0]["dentro"] - v[0]["spesso"]
media = 2 * (t.c + t.pacco) + 8 * (v[0]["dentro"] + v[0]["spesso"] + tra / 2)
prova("lamierini, induttanza dispersa (formula approssimata)", r["ls"],
      B.MU0 * 740**2 * media / t.h * (v[0]["spesso"] / 3 + tra + v[1]["spesso"] / 3), 0.15)
fc = [np.abs(q).max() for q in (t.g.divergenza([a * t.g.area(k) for k, a in enumerate(t.fmain)]),)][0]
prova("lamierini, il flusso si conserva (div B = 0)", fc / (r["b"] * t.area), 0, 1e-4)

# tokamak
import tokamak  # noqa: E402

ct = json.load(open(os.path.join(B.CARTELLA, "esempi", "tokamak.json")))
k = tokamak.Tokamak(ct)
r = k.calcola()
ang = np.arange(160) * 2 * math.pi / 160
q = np.column_stack([k.R * np.cos(ang), k.R * np.sin(ang), 0 * ang])
bd = k.Id * B.campo(q, k.bobine[:1], np.float64)[0]
prova("tokamak, campo toroidale = mu0 N I / (2 pi R)",
      abs(np.mean(bd[:, 1] * np.cos(ang) - bd[:, 0] * np.sin(ang))), B.MU0 * 256 * 300 / (2 * math.pi * 0.15), 2e-3)
q = np.array([[0.1, 0.05, 0.03], [0.17, 0, -0.04], [0.01, 0, 0.02]])
for i in (1, 2):                                        # anelli ellittici contro filo elicoidale
    b = k.bobine[i]
    a1 = B.MU0 / (4 * math.pi) * b.anelli.campo(q)
    a2 = B.MU0 / (4 * math.pi) * B.Sorgente(b.punti, b.a, np.float64).campo(q)
    prova(f"tokamak, {b.nome}: anelli e filo danno lo stesso campo",
          np.abs(a1 - a2).max() / np.abs(a2).max(), 0, 2e-2)
for dove, p, tolleranza in (("fuori", (0.225, 0.05), 1e-4), ("dentro", (0.165, 0.02), 3e-3)):
    # dentro il plasma gli anelli sono smussati: il campo è esatto a meno di termini raggio dell'anello / R
    (x, y), h = np.array(p)[:, None], 1e-4
    d2 = [float(k.flusso(x + i * h, y + j * h)[0]) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    br, bz = k.poloidale(x, y)
    prova(f"tokamak, {dove} il plasma, Bz dal flusso", bz[0], (d2[0] - d2[1]) / (2 * h * x[0]), tolleranza)
    prova(f"tokamak, {dove} il plasma, Br dal flusso", br[0], -(d2[2] - d2[3]) / (2 * h * x[0]), tolleranza)
# equilibrio: campo verticale di Shafranov con beta poloidale e induttanza interna della soluzione
pl, dA = k.plasma, (k.a / 9) ** 2
fl = k.flusso(pl.r, pl.z)
norm = np.clip((k.fa - fl) / (k.fa - k.fb), 0, 1)
vol = 2 * math.pi * pl.r * dA
bp2 = np.sum((np.array(k.poloidale(pl.r, pl.z)) ** 2).sum(0) * vol)
giro = k.giro_di(0.985, 200)[1]
perim = np.linalg.norm(np.diff(giro, axis=0), axis=1).sum()
bpa = B.MU0 * k.Ip / perim
betap = 2 * B.MU0 * np.sum(k.p0 * (1 - norm) ** 2 * vol) / vol.sum() / bpa ** 2
li = bp2 / vol.sum() / bpa ** 2
ester = k.poloidale(np.array([k.Ra]), np.zeros(1))[1] - pl.brz(np.array([k.Ra]), np.zeros(1))[1] * k.Ip
prova("tokamak, campo verticale di Shafranov", abs(ester[0]), B.MU0 * k.Ip / (4 * math.pi * k.R) *
      (math.log(8 * k.R / (k.a * math.sqrt(k.kappa))) + betap + li / 2 - 1.5), 0.12)
prova("tokamak, flusso costante sul bordo voluto", k.errore_bordo, 0, 0.06)
# q seguendo in 3D una linea vera, con l'ondulazione delle bobine
veloce, x, fi, s = k.campo_veloce(), np.array([[k.fuori(0.6), 0, 0]]), 0.0, 1.5e-3
for passo in range(20000):
    m = veloce(x)
    m = veloce(x + s / 2 * m / np.linalg.norm(m))
    y = x + s * m / np.linalg.norm(m)
    fi += math.remainder(math.atan2(y[0, 1], y[0, 0]) - math.atan2(x[0, 1], x[0, 0]), 2 * math.pi)
    if passo > 50 and x[0, 2] * y[0, 2] < 0 and math.hypot(*y[0, :2]) > k.Ra:
        break
    x = y
prova("tokamak, fattore di sicurezza da una linea in 3D", abs(fi) / (2 * math.pi), k.giro_di(0.6)[0], 1e-2)
# formule del toro: induttanza e spinta verso l'asse, sul profilo medio della D
pr = k.p + k.n * k.spesso / 2
pr = np.vstack([pr, pr[:1]])
rm, dr, dz = (pr[1:, 0] + pr[:-1, 0]) / 2, np.diff(pr[:, 0]), np.diff(pr[:, 1])
zm = (pr[1:, 1] + pr[:-1, 1]) / 2
prova("tokamak, induttanza delle bobine a D", r["L"][0, 0], B.MU0 * 256 ** 2 / (2 * math.pi) * abs(np.sum(zm / rm * dr)), 0.06)


def spinta(n):
    """Spinta totale su n anelli a D di una spira sola, a pari ampere-spire: solo il campo degli altri anelli."""
    u, tot = pr[::8] if len(pr) % 8 == 1 else np.vstack([pr[:-1:8], pr[:1]]), 256 * 300
    x = np.column_stack([u[:, 0], 0 * u[:, 0], u[:, 1]])
    bb = sum(B.MU0 / (4 * math.pi) * B.Sorgente(np.column_stack([
        u[:, 0] * math.cos(t), u[:, 0] * math.sin(t), u[:, 1]]), 1e-3, np.float64).campo((x[1:] + x[:-1]) / 2)
        for t in 2 * math.pi * np.arange(1, n) / n)
    return -np.cross(np.diff(x, axis=0), bb).sum(0)[0] * tot ** 2 / n


prova("tokamak, spinta verso l'asse, 16 anelli concentrati", r["forza"] * 16, spinta(16), 2e-2)
prova("la stessa con 128 anelli tende alla formula del toro", spinta(128),
      B.MU0 * (256 * 300) ** 2 / (4 * math.pi) * abs(np.sum(dz / rm)), 2.5e-2)
for nome, cambia in (("plasma troppo largo", dict(raggio_minore_mm=90)), ("solenoide troppo grosso", dict(raggio_solenoide_mm=45)),
                     ("bobine a D che si toccano", dict(spire_d=25, strati_d=2)), ("plasma troppo alto", dict(allungamento=3)),
                     ("tokamak in alternata", dict(frequenza_Hz=50)), ("corrente non numerica", dict(corrente_d_A="tanta"))):
    try:
        tokamak.Tokamak({**ct, **cambia})
        trovato = 0.0
    except B.Errore:
        trovato = 1.0
    prova(f"tokamak, rifiuta: {nome}", trovato, 1, 0)

# configurazioni sbagliate: messaggio chiaro, non un arresto
base = conf(raggio_mm=10)
for nome, cambia in (("passo troppo piccolo", dict(spire=5, passo_mm=0.1)), ("raggio negativo", dict(raggio_mm=-1)),
                     ("carico negativo", dict(carico_ohm=-1, _ind=1)), ("carico e tensione", dict(carico_ohm=1, tensione_V=1, _ind=1)),
                     ("forma sconosciuta", dict(forma="cubo")), ("asse nullo", dict(asse=[0, 0, 0])),
                     ("spire non numeriche", dict(spire="tante")), ("troppe spire", dict(spire=1e5))):
    c = copy.deepcopy(base)
    c["bobine"][0].update(cambia)
    if "_ind" in cambia:
        c["collegamento"] = "indipendenti"
    try:
        calcola(c)
        trovato = 0.0
    except B.Errore:
        trovato = 1.0
    prova(f"rifiuta: {nome}", trovato, 1, 0)

print("\nTUTTO OK" if ok else "\nCI SONO ERRORI")
sys.exit(not ok)
