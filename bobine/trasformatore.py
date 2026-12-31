"""Trasformatore classico a lamierini E-I: campo nel ferro e attorno, circuito, perdite.

Si usa da bobine.py con una configurazione che contiene "tipo": "trasformatore".

Metodo: volumi finiti 3D su un ottavo del trasformatore (è simmetrico). H = T - grad(Omega),
dove T descrive le correnti degli avvolgimenti; si impone div B = 0 in ogni cella.
Il ferro satura (curva B-H) e conduce il flusso molto meglio lungo i lamierini che attraverso.
Assi: z lungo la colonna centrale, x verso le colonne laterali, y nello spessore del pacco.
"""
import math

import numpy as np

import bobine as B

MU0 = B.MU0
# Lamierino al silicio a grani non orientati da 0,5 mm (tipo M530-50A), valori indicativi: T, A/m
CURVA_B = np.array([0, .25, .5, .8, 1.0, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 2.0])
CURVA_H = np.array([0, 55, 85, 125, 165, 260, 380, 680, 1500, 3500, 7000, 13000, 45000.])
RHO_FERRO = 4e-7            # ohm m
DENSITA = 7700.0            # kg/m3
K_ISTERESI = 0.0404         # W/kg per Hz T^2: con le correnti parassite dà 5,3 W/kg a 1,5 T e 50 Hz


def h_di_b(b):
    b = np.abs(b)
    return np.where(b <= 2, np.interp(b, CURVA_B, CURVA_H), 45000 + (b - 2) / MU0)


def b_di_h(h):
    return np.where(h <= 45000, np.interp(h, CURVA_H, CURVA_B), 2 + MU0 * (h - 45000))


def perdite_parassite(b, f, d, mu=None):
    """W/kg per correnti parassite in una lastra spessa d (con mu: tiene conto dell'effetto pelle)."""
    p = math.pi ** 2 * b ** 2 * f ** 2 * d ** 2 / (6 * RHO_FERRO * DENSITA)
    if mu:
        x = d * math.sqrt(math.pi * f * mu / RHO_FERRO)
        if x > 30:
            p *= 3 / x
        elif x > 0.1:
            p *= 3 / x * (math.sinh(x) - math.sin(x)) / (math.cosh(x) - math.cos(x))
    return p


def assi(tagli, passo, lontano, passo_max=0.02):
    """Bordi delle celle: allineati ai tagli, poi sempre più larghi fino a lontano."""
    bordi = [0.0]
    for t in sorted(set(round(x, 9) for x in tagli)):
        if t - bordi[-1] > 1e-6:
            bordi += list(np.linspace(bordi[-1], t, max(1, math.ceil((t - bordi[-1]) / passo - 1e-6)) + 1)[1:])
    q = passo
    while bordi[-1] < lontano:
        q = min(q * 1.35, passo_max)
        bordi.append(bordi[-1] + q)
    return np.array(bordi)


class Griglia:
    """Volumi finiti sull'ottavo x, y, z > 0. In z = 0 il campo è perpendicolare al piano."""

    def __init__(self, x, y, z):
        self.e = (x, y, z)
        self.d = [np.diff(a) for a in self.e]
        self.c = [(a[1:] + a[:-1]) / 2 for a in self.e]
        self.forma = tuple(len(a) for a in self.d)

    def area(self, k):
        i, j = [q for q in range(3) if q != k]
        return np.expand_dims(np.multiply.outer(self.d[i], self.d[j]), k)

    def largo(self, k):
        s = [1, 1, 1]
        s[k] = -1
        return self.d[k].reshape(s)

    def coefficienti(self, mu):
        """mu: tre campi (x, y, z). Permeanza di ogni faccia, bordi compresi."""
        self.g = []
        for k in range(3):
            r = self.largo(k) / 2 / mu[k]
            zero = np.zeros_like(np.take(r, [0], k))
            tot = np.concatenate([zero, r], k) + np.concatenate([r, zero], k)
            g = self.area(k) / tot
            if k < 2:                       # x = 0 e y = 0: nessun flusso attraversa il piano
                g[(slice(None),) * k + (0,)] = 0
            self.g.append(g)
        self.diag = sum(np.take(g, range(1, g.shape[k]), k) + np.take(g, range(g.shape[k] - 1), k)
                        for k, g in enumerate(self.g))

    def gradiente(self, u):
        """Differenze di u attraverso le facce; fuori e su z = 0 il potenziale è nullo."""
        ris = []
        for k in range(3):
            zero = np.zeros_like(np.take(u, [0], k))
            ris.append(np.diff(np.concatenate([zero, u, zero], k), axis=k))
        return ris

    def divergenza(self, f):
        return sum(np.diff(a, axis=k) for k, a in enumerate(f))

    def risolvi(self, tz, u=None, tol=1e-7, massimo=6000):
        """tz: integrale di T lungo z tra i centri delle celle. Restituisce potenziale e flussi."""
        rhs = -np.diff(self.g[2] * tz, axis=2)
        u = np.zeros(self.forma) if u is None else u.copy()

        def appl(v):
            return -self.divergenza([g * d for g, d in zip(self.g, self.gradiente(v))])
        r = rhs - appl(u)
        z = r / self.diag
        p, rz = z.copy(), float((r * z).sum())
        rif = float((rhs * rhs / self.diag).sum())
        for _ in range(massimo):
            if rz <= tol * tol * rif:
                break
            q = appl(p)
            a = rz / float((p * q).sum())
            u += a * p
            r -= a * q
            z = r / self.diag
            nuovo = float((r * z).sum())
            p = z + nuovo / rz * p
            rz = nuovo
        else:
            raise B.Errore("Il calcolo del campo non converge con queste misure.")
        gr = self.gradiente(u)
        fl = [-self.g[0] * gr[0], -self.g[1] * gr[1], self.g[2] * (tz - gr[2])]
        return u, fl

    def celle(self, fl):
        """Induzione media in ogni cella."""
        return [(np.take(f, range(1, f.shape[k]), k) + np.take(f, range(f.shape[k] - 1), k)) / 2 / self.area(k)
                for k, f in enumerate(fl)]

    def leggi(self, densita, x):
        """Campo nei punti x: lineare in ogni cella tra le sue facce, quindi a divergenza nulla.
        densita: per ogni asse, campi (qualunque, nx, ny, nz) sulle facce."""
        a = np.abs(x)
        idx, fr = [], []
        for k in range(3):
            i = np.clip(np.searchsorted(self.e[k], a[:, k], "right") - 1, 0, self.forma[k] - 1)
            idx.append(i)
            fr.append(np.clip((a[:, k] - self.e[k][i]) / self.d[k][i], 0, 1))
        s = np.where(x < 0, -1.0, 1.0)
        segno = [s[:, 0] * s[:, 2], s[:, 1] * s[:, 2], 1.0]
        ris = []
        for k in range(3):
            j = list(idx)
            j[k] = idx[k] + 1
            f0, f1 = densita[k][(slice(None), *idx)], densita[k][(slice(None), *j)]
            ris.append((f0 + (f1 - f0) * fr[k]) * segno[k])
        return np.stack(ris, -1)              # (qualunque, m, 3)


class Trasformatore:
    def __init__(self, conf):
        n = B.numero
        self.conf = conf
        self.v1 = n(conf, "tensione_V", minimo=0)
        self.f = n(conf, "frequenza_Hz", 50, minimo=0)
        if self.v1 <= 0 or self.f <= 0:
            raise B.Errore("Un trasformatore ha bisogno di tensione e frequenza maggiori di zero: "
                           "in continua il primario sarebbe solo una resistenza.")
        self.temp = n(conf, "temperatura_C", 60, minimo=-100)
        self.carico = B.facoltativo(conf, "carico_ohm", positivo=True)
        self.c = n(conf, "colonna_mm", positivo=True) * 1e-3
        self.fl = n(conf, "finestra_larga_mm", positivo=True) * 1e-3
        self.fa = n(conf, "finestra_alta_mm", positivo=True) * 1e-3
        self.pacco = n(conf, "pacco_mm", positivo=True) * 1e-3
        self.lam = n(conf, "lamierino_mm", 0.5, positivo=True) * 1e-3
        self.k = n(conf, "riempimento", 0.96, positivo=True)
        self.gap = n(conf, "traferro_mm", 0.03, minimo=0) * 1e-3
        if not 0.5 <= self.k < 1:
            raise B.Errore("«riempimento» deve stare tra 0,5 e 0,99.")
        roc, iso = n(conf, "rocchetto_mm", 1.5, minimo=0) * 1e-3, n(conf, "isolamento_mm", 1, minimo=0) * 1e-3
        self.roc = roc
        self.h = self.fa - 2 * roc                       # altezza utile per gli avvolgimenti
        if self.h <= 0:
            raise B.Errore("La finestra è troppo bassa per il rocchetto.")
        self.avv, scarto = [], roc
        for nome, s in (("Primario", "primario"), ("Secondario", "secondario")):
            spire = n(conf, "spire_" + s, positivo=True)
            sez = n(conf, f"sezione_{s}_mm2", positivo=True)
            ddd = 2 * math.sqrt(sez / math.pi) + 2 * n(conf, "isolante_mm", 0.03, minimo=0)
            per = math.floor(self.h * 1e3 / ddd)
            if per < 1:
                raise B.Errore(f"{nome}: il filo è più grosso della finestra.")
            strati = math.ceil(spire / per - 1e-9)
            spesso = strati * ddd * 1e-3
            self.avv.append(dict(nome=nome, N=spire, sez=sez, strati=strati, dentro=scarto, spesso=spesso, dex=ddd))
            scarto += spesso + iso
        self.ingombro = scarto - iso
        if self.ingombro > self.fl:
            raise B.Errore(f"Gli avvolgimenti sono spessi {self.ingombro*1e3:.1f} mm ma la finestra è larga "
                           f"{self.fl*1e3:g} mm: ridurre spire o sezione, o scegliere un nucleo più grande.")
        if sum(a["N"] for a in self.avv) > 2500:
            raise B.Errore("Troppe spire: massimo 2500 in totale.")
        self.fili = []
        for a in self.avv:
            d = dict(nome=a["nome"], forma="rettangolare", spire=a["N"], strati=a["strati"], sezione_mm2=a["sez"],
                     lato_x_mm=(self.c + 2 * a["dentro"]) * 1e3, lato_y_mm=(self.pacco + 2 * a["dentro"]) * 1e3,
                     raggio_angoli_mm=1, isolante_mm=n(conf, "isolante_mm", 0.03, minimo=0))
            passo = self.h * 1e3 / math.ceil(a["N"] / a["strati"])     # spire distese su tutta l'altezza
            d["passo_mm"] = max(passo, a["dex"] * 1.0005) if a["N"] > a["strati"] else a["dex"] * 1.0005
            self.fili.append(B.Bobina(d, 0, 12))
        self.larga, self.alta = 2 * self.c + 2 * self.fl, self.c + self.fa
        self.area = self.c * self.pacco * self.k
        self.volume = (self.larga * self.alta - 2 * self.fl * self.fa) * self.pacco * self.k
        self.massa = self.volume * DENSITA
        self.percorso = 2 * (self.fa + self.fl) + math.pi * self.c / 4
        self.reticolo()

    def reticolo(self):
        c, p = self.c / 2, self.pacco / 2
        t = [q for a in self.avv for q in (a["dentro"], a["dentro"] + a["spesso"])]
        passo = max(self.larga, self.alta, self.pacco) / 64
        lontano = 1.6 * max(self.larga, self.alta, self.pacco)
        x = assi([c] + [c + q for q in t] + [c + self.fl, self.larga / 2], passo, lontano)
        y = assi([p] + [p + q for q in t], passo, lontano)
        z = assi([self.h / 2, self.fa / 2, self.alta / 2], passo, lontano)
        self.g = g = Griglia(x, y, z)
        X, Y, Z = np.meshgrid(*g.c, indexing="ij")
        fin = (X > c) & (X < c + self.fl) & (Z < self.fa / 2)
        self.ferro = (X < self.larga / 2) & (Z < self.alta / 2) & (Y < p) & ~fin
        # T per 1 A: N/h dentro l'avvolgimento, scende a zero nel suo spessore
        q = np.maximum(X - c, Y - p)[:, :, 0]
        zb = np.concatenate([[0], g.c[2], [g.e[2][-1]]])          # estremi dei tratti tra i centri
        dentro = np.diff(np.minimum(zb, self.h / 2))
        self.t = [a["N"] / self.h * np.clip(1 - (q - a["dentro"]) / a["spesso"], 0, 1)[..., None] * dentro
                  for a in self.avv]

    def mu(self, bcelle=None, m=None):
        """Permeabilità del lamierino. Si aggiorna passando per H: passando per B, vicino alla
        saturazione, celle affiancate si scambierebbero il flusso a ogni giro senza fermarsi."""
        if bcelle is None:
            return np.full(self.g.forma, 1 / float(h_di_b(1.0)))
        h = np.maximum(np.sqrt(bcelle[0] ** 2 + bcelle[2] ** 2) / self.k / m, 5.0)
        return b_di_h(h) / h

    def imposta(self, m):
        inv = 1 / m + self.gap / (self.percorso * MU0)            # giunti E-I distribuiti nel percorso
        piano = self.k / inv + (1 - self.k) * MU0
        attraverso = 1 / (self.k / m + (1 - self.k) / MU0)
        aria = np.full(self.g.forma, MU0)
        p = np.where(self.ferro, piano, aria)
        self.g.coefficienti([p, np.where(self.ferro, attraverso, aria), p])

    def concatenato(self, k, fl):
        """Flusso concatenato con l'avvolgimento k (tutto il trasformatore: 4 quarti, 2 metà in z)."""
        return 8 * float((self.t[k] * fl[2]).sum())

    def dispersione(self, u=None):
        """Correnti opposte che si compensano: 1 A nel secondario."""
        n1, n2 = (a["N"] for a in self.avv)
        t = self.t[1] - n2 / n1 * self.t[0]
        u, fl = self.g.risolvi(t, u)
        energia = (self.concatenato(1, fl) - n2 / n1 * self.concatenato(0, fl)) / 2
        return u, fl, 2 * energia * (n1 / n2) ** 2                 # induttanza vista dal primario

    def magnetizza(self, lam, m, u=None):
        """Campo al picco del flusso: corrente nel solo primario che dà il flusso concatenato lam."""
        i = None
        for giro in range(40):
            self.imposta(m)
            u, fl = self.g.risolvi(self.t[0], u, tol=1e-6 if giro > 3 else 1e-4)
            nuovo = lam / self.concatenato(0, fl)
            b = [q * nuovo for q in self.g.celle(fl)]
            m2 = self.mu(b, m)
            scarto = float(np.quantile(np.abs(np.log(m2 / m))[self.ferro], 0.99))
            fermo = i is not None and abs(nuovo - i) < 1e-3 * nuovo and scarto < 0.03 and giro > 4
            i = nuovo
            if fermo:
                break
            m = np.exp(0.35 * np.log(m) + 0.65 * np.log(m2))
        self.giri, self.scarto = giro + 1, scarto
        return u, [q * i for q in fl], b, i, m

    def calcola(self):
        w = 2 * math.pi * self.f
        rho = B.RHO20 * (1 + B.ALFA * (self.temp - 20))
        n1, n2 = (a["N"] for a in self.avv)
        a = n1 / n2
        r = []
        for q in self.fili:
            x = np.sqrt(-1j * w * MU0 / rho) * q.a
            r.append(rho * q.lunghezza / q.sez * (max(1.0, (x / 2 / B.rapporto_bessel(x)).real) if abs(x) > .05 else 1.0))
        r1, r2 = r
        m = self.mu()
        self.imposta(m)
        ud, _, ls = self.dispersione()
        e, um = self.v1, None
        for _ in range(8):
            um, fm, bc, ipk, m = self.magnetizza(math.sqrt(2) * e / w, m, um)
            bfe = np.sqrt(bc[0] ** 2 + bc[2] ** 2) / self.k * self.ferro
            vol = self.g.d[0][:, None, None] * self.g.d[1][None, :, None] * self.g.d[2] * self.ferro * self.k * 8
            pp = float((vol * DENSITA * perdite_parassite(bfe, self.f, self.lam)).sum())
            pi = float((vol * DENSITA * K_ISTERESI * self.f * bfe ** 2).sum())
            # forma della corrente a vuoto, deformata dalla saturazione, a partire dal suo picco
            seno = np.sin(np.linspace(0, math.pi / 2, 400))
            bp = float((bfe * vol).sum() / vol.sum())
            forma = h_di_b(bp * seno) / 1.0 + bp * seno * self.gap / (self.percorso * MU0)
            im = ipk * float(np.sqrt(np.mean((forma / forma[-1]) ** 2)))
            # E1 come riferimento di fase
            i2 = 0 if self.carico is None else -e / a / (r2 + self.carico)
            i1 = -1j * im + (pp + pi) / e - i2 / a
            nuovo = e * self.v1 / abs(e + i1 * (r1 + 1j * w * ls))
            fatto = abs(nuovo - e) < 1e-3 * e
            e = nuovo
            if fatto:
                break
        ud, fd, ls = self.dispersione(ud)
        self.ris = dict(e=e, i1=i1, i2=i2, im=im, ipk=ipk, ife=(pp + pi) / e, ls=ls, r1=r1, r2=r2, pp=pp, pi=pi,
                        v1=e + i1 * (r1 + 1j * w * ls), v2=e / a + i2 * r2, a=a,
                        lm=self.concatenato(0, fm) / ipk)
        lim = self.g.c[0] < self.c / 2
        spk = self.g.c[1] < self.pacco / 2
        self.ris["b"] = float(fm[2][:, :, 0][np.ix_(lim, spk)].sum() * 4 / self.area)     # nel ferro della colonna
        # nucleo massiccio, stessa induzione: solo per confronto
        bm = float(np.sqrt((bfe ** 2 * vol).sum() / vol.sum()))
        self.ris["massiccio"] = self.massa * perdite_parassite(bm, self.f, self.pacco, bm / float(h_di_b(bm)))
        # facce: parte in fase con il flusso e parte in fase con la corrente di carico
        area = [self.g.area(k) for k in range(3)]
        rot = np.exp(-1j * np.angle(self.ris["v1"]))              # tensione di rete a fase zero
        self.fmain = [q / s for q, s in zip(fm, area)]
        self.fdisp = [q / s * math.sqrt(2) for q, s in zip(fd, area)]
        self.fasi = (-1j * rot, i2 * rot)
        for q in ("i1", "i2", "v1", "v2"):
            self.ris[q] = self.ris[q] * rot
        self.facce = [np.stack([p, d]) for p, d in zip(self.fmain, self.fdisp)]
        return self.ris


def it(v, unita, c=3):
    if v:
        v = float(f"%.{c}g" % v)
    return B.si(v, unita, max(c, 4)).replace(".", ",").replace("ohm", "Ω")


def analizza(conf, punti_griglia=130000, solo_testo=False):
    t = Trasformatore(conf)
    r = t.calcola()
    f, w = t.f, 2 * math.pi * t.f
    p1 = float((r["v1"] * np.conj(r["i1"])).real)
    p2 = 0 if t.carico is None else abs(r["i2"]) ** 2 * t.carico
    cu1, cu2 = abs(r["i1"]) ** 2 * r["r1"], abs(r["i2"]) ** 2 * r["r2"]
    note = []
    if r["b"] > 1.55:
        note.append(f"Il ferro è saturo ({r['b']:.2f} T): la corrente a vuoto cresce molto. "
                    "Servono più spire al primario o un nucleo più grande.".replace(".", ",", 1))
    righe, fili = [], []
    for q, a, i, v, rr, pcu in zip(t.fili, t.avv, (r["i1"], r["i2"]), (r["v1"], r["v2"]), (r["r1"], r["r2"]), (cu1, cu2)):
        j = abs(i) / a["sez"]
        rdc = B.RHO20 * (1 + B.ALFA * (t.temp - 20)) * q.lunghezza / q.sez
        righe.append(dict(nome=a["nome"], lunghezza=q.lunghezza, sezione=a["sez"], diametro=2e3 * q.a,
                          peso=q.lunghezza * q.sez * 8960, Rdc=rdc, Rac=rr,
                          L=r["lm"] * (1 if a is t.avv[0] else 1 / r["a"] ** 2), I=B.fasore(i), V=B.fasore(v),
                          P=float((v * np.conj(i)).real), J=j, spire=a["N"], strati=a["strati"],
                          carico=t.carico if a is t.avv[1] else None, Pcarico=p2 if a is t.avv[1] else 0.0))
        if j > 4:
            note.append(f"{a['nome']}: {j:.1f} A/mm² sono molti per un trasformatore chiuso, il filo scalda."
                        .replace(".", ",", 1))
    extra = [["Induzione nella colonna (picco)", r["b"], "T"], ["Corrente a vuoto", abs(-1j * r["im"] + r["ife"]), "A"],
             ["Perdite nel ferro", r["pp"] + r["pi"], "W"], ["di cui correnti parassite", r["pp"], "W"],
             ["Stesse parassite in un nucleo massiccio (stima)", r["massiccio"], "W"],
             ["Induttanza dispersa (vista dal primario)", r["ls"], "H"],
             ["Peso del ferro", t.massa * 1e3, "g"]]
    tot = dict(modo="trasformatore", P=cu1 + cu2, V=abs(r["v1"]), I=abs(r["i1"]), cosfi=p1 / abs(r["v1"]) / abs(r["i1"]),
               energia=None)
    if t.carico is not None:
        tot.update(Pfornita=p1, Pcarico=p2, rendimento=p2 / p1)
    ris = dict(f=f, temp=t.temp, delta=None, bobine=righe, accoppiamenti=[], totale=tot, note=note, extra=extra)
    dati = dict(ris=ris, conf=conf)
    if solo_testo:
        return dati

    centro = np.zeros(3)
    margine = 0.22 * max(t.larga, t.alta)
    mezzi = np.array([t.larga / 2, t.pacco / 2 + t.ingombro, t.alta / 2]) + margine
    fasi = np.array(t.fasi)

    def campo(x):                                      # fasore di picco (m, 3)
        return np.einsum("k,kij->ij", fasi, t.g.leggi(t.facce, x))
    dim = np.round(2 * mezzi * (punti_griglia / np.prod(2 * mezzi)) ** (1 / 3)).astype(int)
    linspazi = [np.linspace(-m, m, k) for m, k in zip(mezzi, dim)]
    zz, yy, xx = np.meshgrid(linspazi[2], linspazi[1], linspazi[0], indexing="ij")
    bg = campo(np.stack([xx, yy, zz], -1).reshape(-1, 3))
    massimo = np.sqrt((np.sum(np.abs(bg) ** 2, 1) + np.abs(np.sum(bg * bg, 1))) / 2)
    scala = float(np.quantile(massimo, 0.998))
    # linee: nella colonna vicino al piano di mezzo, più quelle disperse tra i due avvolgimenti
    p = [[s * t.c * q, y, 0] for q in (.06, .19, .32, .44) for s in (1, -1) for y in (.05 * t.pacco, -.05 * t.pacco)]
    p += [[s * t.c * q, y, 0] for q in (.12, .38) for s in (1, -1) for y in (.36 * t.pacco, -.36 * t.pacco)]
    tra = (t.avv[0]["dentro"] + t.avv[0]["spesso"] + t.avv[1]["dentro"]) / 2
    if t.carico is not None:
        p += [[s * (t.c / 2 + tra), y, 0] for s in (1, -1) for y in (.05 * t.pacco, -.05 * t.pacco)]
        p += [[x, s * (t.pacco / 2 + tra), 0] for s in (1, -1) for x in (.25 * t.c, -.25 * t.c)]
    p = np.array(p)
    ang = math.pi * np.arange(12) / 12
    pesi = (fasi[None] * np.exp(1j * ang[:, None])).real              # istanti x 2

    def fonte(x, quali):
        b = t.g.leggi(t.facce, x)
        return np.einsum("ik,kij->ij", np.tile(np.repeat(pesi, len(p), 0), (2, 1))[quali], b)
    linee = B.traccia(p, None, pesi, centro, mezzi, 330, fonte=fonte)
    ip = [r["i1"] * math.sqrt(2), r["i2"] * math.sqrt(2)]
    bc = campo(np.zeros((1, 3)) + 1e-6)[0]
    ris["campo"] = dict(centro=float(np.linalg.norm(np.abs(bc))), massimo=float(massimo.max()), minore=0.0, piano=1)
    # campo disperso massimo tra gli avvolgimenti
    disp = float(np.abs(campo(np.array([[t.c / 2 + tra, 0, 0]]))[0]).max())
    fisso = "" if t.carico is None else f" e {it(abs(r['i2']), 'A')} nel secondario"
    testi = dict(
        lamierini=f"Nucleo: {round(t.pacco * t.k / t.lam)} lamierini a E e a I da {t.lam * 1e3:g} mm, ".replace(".", ",") +
                  "montati alternati",
        corrente=f"Corrente: {it(abs(r['i1']), 'A')} nel primario{fisso}, a {it(f, 'Hz')}",
        linee="Il flusso corre nel ferro: sale nella colonna centrale e torna dalle due laterali",
        nebbia=f"Nel ferro l'induzione arriva a {it(r['b'], 'T')}, tra gli avvolgimenti a {it(disp, 'T', 2)}",
        sezione=f"Correnti parassite: {it(r['pp'], 'W', 2)} con i lamierini, circa {it(float('%.1g' % r['massiccio']), 'W')} "
                "con un nucleo massiccio",
        fine=(f"A vuoto: {it(abs(r['v2']), 'V')} al secondario, {it(p1, 'W', 2)} persi" if t.carico is None else
              f"Il carico riceve {it(p2, 'W')} a {it(abs(r['v2']), 'V')}, rendimento {100 * p2 / p1:.0f} %"))
    dati.update(
        centro=[0, 0, 0], mezzi=mezzi.tolist(), dim=dim.tolist(), scala=scala, fase0=float(-np.angle(fasi[0])),
        re=B.b64(np.column_stack([bg.real / scala, np.zeros(len(bg))]), "<f2"),
        im=B.b64(np.column_stack([bg.imag / scala, np.zeros(len(bg))]), "<f2"),
        fili=[dict(p=B.b64(q.punti, "<f4"), a=q.a, nome=q.nome, c=[0, 0, 0], asse=[0, 0, 1], carico=None,
                   I=[float(i.real), float(i.imag)]) for q, i in zip(t.fili, ip)],
        linee=[dict(fase=a, l=[dict(p=B.b64(l["p"], "<f4"), b=B.b64(l["b"] / scala, "<f4"), c=l["chiusa"]) for l in s])
               for a, s in zip(ang.tolist(), linee)],
        testi=testi,
        nucleo=dict(colonna=t.c, larga=t.fl, alta=t.fa, pacco=t.pacco, n=round(t.pacco * t.k / t.lam), k=t.k,
                    ingombro=t.ingombro, rocchetto=t.roc))
    return dati


def testo(r):
    t, s = r["totale"], [f"Trasformatore a lamierini, {B.si(r['f'], 'Hz')}, rame a {r['temp']:g} °C"]
    for b in r["bobine"]:
        s += [f"\n{b['nome']}: {b['spire']:g} spire in {b['strati']} strati, {b['lunghezza']:.1f} m da {b['sezione']:g} mm²",
              f"  {B.si(b['V']['m'], 'V')}, {B.si(b['I']['m'], 'A')} ({b['I']['f']:.0f}°), {b['J']:.2g} A/mm², "
              f"resistenza {B.si(b['Rac'], 'ohm')}"]
    s += [""] + [f"{n}: {B.si(v, u)}" for n, v, u in r["extra"]] + [f"Calore nel rame: {B.si(t['P'], 'W')}"]
    if "rendimento" in t:
        s.append(f"Al carico {B.si(t['Pcarico'], 'W')}, rendimento {t['rendimento']:.1%}")
    return "\n".join(s + [f"\nATTENZIONE: {n}" for n in r["note"]])
