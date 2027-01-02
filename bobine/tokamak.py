"""Magneti di un piccolo tokamak: bobine a D, solenoide centrale, bobine poloidali e plasma.

Le bobine a D sono calcolate filo per filo (Biot-Savart); solenoide, bobine poloidali e plasma
come anelli coassiali (integrali ellittici). Le correnti delle bobine poloidali si ricavano
dall'equilibrio del plasma a simmetria assiale (Grad-Shafranov).
È un modello dei magneti in un istante, non una simulazione della scarica o della fusione.
"""
import math

import numpy as np

import bobine as B
from bobine import MU0, Errore, numero

FRENO = 1.0                 # quanto si evitano correnti alte nelle bobine poloidali
CALORE_RAME = 3.45e6        # J/(m3 K)


def ellittici(m):
    """K(m) ed E(m) con la media aritmetico-geometrica."""
    a, b = np.ones_like(m), np.sqrt(1 - m)
    s, p = m / 2, 0.5
    for _ in range(7):
        a, b, c = (a + b) / 2, np.sqrt(a * b), (a - b) / 2
        p *= 2
        s = s + p * c * c
    k = math.pi / (2 * a)
    return k, k * (1 - s)


class Anelli:
    """Anelli coassiali all'asse z, con correnti proporzionali ai pesi: stessa interfaccia di Sorgente."""

    def __init__(self, r, z, a, pesi=None):
        self.r, self.z = np.asarray(r, float), np.asarray(z, float)
        self.a = np.broadcast_to(np.asarray(a, float), self.r.shape)
        self.pesi = np.ones(len(self.r)) if pesi is None else np.asarray(pesi, float)

    def _m(self, r, z):
        r, dz = np.maximum(r, 1e-9)[:, None], z[:, None] - self.z
        d2 = (r - self.r) ** 2 + dz * dz
        dentro = np.minimum(1, d2 / self.a ** 2)            # corrente uniforme nel conduttore
        d2 = np.maximum(d2, self.a ** 2)
        s2 = d2 + 4 * r * self.r
        k, e = ellittici(4 * r * self.r / s2)
        return r, dz, d2, s2, k, e, dentro

    def flusso(self, r, z):
        """Flusso poloidale per radiante (Wb/rad) per 1 A: (m, anelli)."""
        r, _, _, s2, k, e, dentro = self._m(r, z)
        m = 4 * r * self.r / s2
        f = MU0 / (2 * math.pi) * np.sqrt(r * self.r) * ((2 - m) * k - 2 * e) / np.sqrt(m)
        return f + MU0 / (4 * math.pi) * self.r * (1 - dentro)     # corrente uniforme nel conduttore

    def brz(self, r, z):
        ar, az = np.zeros(len(r)), np.zeros(len(r))
        for i in range(0, len(r), 20000):
            q, dz, d2, s2, k, e, _ = self._m(r[i:i + 20000], z[i:i + 20000])
            g = MU0 / (2 * math.pi) / np.sqrt(s2)
            az[i:i + 20000] = (g * (k + (self.r ** 2 - q * q - dz * dz) / d2 * e)) @ self.pesi
            ar[i:i + 20000] = (g * dz / q * (-k + (self.r ** 2 + q * q + dz * dz) / d2 * e)) @ self.pesi
        return ar, az

    def campo(self, x):
        r = np.hypot(x[:, 0], x[:, 1])
        ar, az = self.brz(r, x[:, 2])
        q = ar / np.maximum(r, 1e-9)
        # bobine.campo moltiplica per mu0/4pi
        return np.stack([q * x[:, 0], q * x[:, 1], az], 1) * (4 * math.pi / MU0)


def profilo_d(r1, r2, fitti=4000):
    """D di Princeton: raggio di curvatura proporzionale a R, così la tensione del filo è costante.
    Punti e normali esterne dal fondo, in senso antiorario nel piano (R, z), più la mezza altezza."""
    k, r0 = math.log(r2 / r1) / 2, math.sqrt(r1 * r2)
    t = np.linspace(math.pi / 2, 1.5 * math.pi, fitti)
    r = r0 * np.exp(k * np.sin(t))
    f = r * k * np.sin(t)
    z = np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2 * np.diff(t))])
    gamba = np.linspace(1, -1, 400)[1:-1]
    p = np.vstack([np.column_stack([r, z]), np.column_stack([np.full(398, r1), gamba * z[-1]]),
                   np.column_stack([r, -z])[::-1]])[:-1]
    n = np.vstack([np.column_stack([np.sin(t), -np.cos(t)]), np.tile([-1.0, 0.0], (398, 1)),
                   np.column_stack([np.sin(t), np.cos(t)])[::-1]])[:-1]
    i = int(np.argmin(p[:, 1]))
    p, n = np.roll(p, -i, 0), np.roll(n, -i, 0)
    return p, n, float(z.max())


def dirada(p, n, quanti):
    """Meno punti dove il profilo è diritto, di più dove curva."""
    q = np.vstack([p, p[:1]])
    ds = np.linalg.norm(np.diff(q, axis=0), axis=1)
    m = np.vstack([n, n[:1]])
    curva = np.linalg.norm(np.diff(m, axis=0), axis=1) / np.maximum(ds, 1e-12)
    c = np.concatenate([[0], np.cumsum(ds * (0.35 * 2 * math.pi / ds.sum() + curva))])
    s = np.linspace(0, c[-1], quanti + 1)
    p2 = np.stack([np.interp(s, c, q[:, i]) for i in (0, 1)], 1)
    n2 = np.stack([np.interp(s, c, m[:, i]) for i in (0, 1)], 1)
    return p2, n2 / np.linalg.norm(n2, axis=1)[:, None]


class Tokamak:
    def __init__(self, c):
        m = lambda k, d: numero(c, k, d, positivo=True) * 1e-3                          # noqa: E731
        intero = lambda k, d, minimo=1: int(round(numero(c, k, d, minimo=minimo)))      # noqa: E731
        self.c = c
        if numero(c, "frequenza_Hz", 0) != 0:
            raise Errore("Il tokamak si calcola in un istante, a corrente continua: frequenza 0.")
        self.temp = numero(c, "temperatura_C", 20, minimo=-100)
        self.R, self.a = m("raggio_maggiore_mm", 150), m("raggio_minore_mm", 48)
        self.kappa = numero(c, "allungamento", 1.3, minimo=1)
        self.delta = numero(c, "triangolarita", 0.2, minimo=0)
        self.Ip = numero(c, "corrente_plasma_A", 2000, positivo=True)
        self.beta = numero(c, "quota_pressione", 0.4, minimo=0)
        if self.kappa > 2 or self.delta > 0.6 or self.beta > 1:
            raise Errore("Valori massimi: allungamento 2, triangolarità 0,6, quota di pressione 1.")
        self.nd, self.Id = intero("bobine_d", 16, 6), numero(c, "corrente_d_A", 300, positivo=True)
        self.spire_d, self.strati_d = intero("spire_d", 16), intero("strati_d", 4)
        if self.nd > 24 or self.nd * self.spire_d > 400 or self.strati_d > self.spire_d:
            raise Errore("Al massimo 24 bobine a D e 400 spire in tutto, con almeno una spira per strato.")
        iso = numero(c, "isolante_mm", 0.1, minimo=0)
        # bobine a D: il filo più interno passa a distanza «spazio» dal plasma
        d = dict(sezione_mm2=numero(c, "sezione_d_mm2", 10, positivo=True), isolante_mm=iso)
        rame, dex, sez = B.filo(d)
        self.per = math.ceil(self.spire_d / self.strati_d)
        self.spesso, self.largo = self.strati_d * dex, self.per * dex
        r1, r2 = m("gamba_interna_mm", 62), m("gamba_esterna_mm", 250)
        if not (r1 < self.R - self.a - 0.012 and r2 > self.R + self.a + 0.02):
            raise Errore("Le bobine a D devono passare attorno al plasma: servono almeno 12 mm liberi "
                         "all'interno e 20 mm all'esterno.")
        if 2 * math.pi * (r1 - self.spesso) < self.nd * self.largo * 1.04:
            raise Errore("Le bobine a D si toccano al centro: ridurre spire, bobine o sezione, "
                         "oppure aumentare il raggio della gamba interna.")
        self.p, self.n, self.h = profilo_d(r1, r2)
        if self.h < self.kappa * self.a + 0.015:
            raise Errore("Il plasma è più alto delle bobine a D: ridurre l'allungamento.")
        self.r1, self.r2 = r1, r2
        self.bobine = [self._avvolgi_d(rame, dex, sez)]
        # solenoide centrale
        s = dict(forma="solenoide", nome="Solenoide centrale", spire=intero("spire_solenoide", 280),
                 strati=intero("strati_solenoide", 4), sezione_mm2=numero(c, "sezione_solenoide_mm2", 8, positivo=True),
                 isolante_mm=iso, raggio_mm=numero(c, "raggio_solenoide_mm", 25, positivo=True))
        fuori = s["raggio_mm"] * 1e-3 + s["strati"] * B.filo(s)[1]
        if fuori > r1 - self.spesso - 0.001:
            raise Errore(f"Il solenoide centrale non entra: arriva a {fuori * 1e3:.0f} mm di raggio, "
                         f"le bobine a D cominciano a {(r1 - self.spesso) * 1e3:.0f} mm.")
        self.bobine.append(self._tonda(s, 0, numero(c, "corrente_solenoide_A", 300)))
        # bobine poloidali: tre coppie appena fuori dalle D
        s = dict(forma="solenoide", spire=intero("spire_poloidali", 32), strati=intero("strati_poloidali", 4),
                 sezione_mm2=numero(c, "sezione_poloidali_mm2", 10, positivo=True), isolante_mm=iso)
        if s["spire"] < s["strati"]:
            raise Errore("Bobine poloidali: più strati che spire.")
        dx = B.filo(s)[1]
        alta, spessa = s["spire"] / s["strati"] * dx, s["strati"] * dx
        self.coppie = []
        self.spessa, self.alta = spessa, alta
        su = self.p[:, 1] > 0
        for nome, dove in (("interne", r1 + 0.2 * (r2 - r1)), ("intermedie", r1 + 0.5 * (r2 - r1)), ("esterne", None)):
            if dove is None:
                i = np.flatnonzero(su & (self.p[:, 0] > self.R))[np.argmin(np.abs(
                    self.p[su & (self.p[:, 0] > self.R), 1] - 0.6 * self.h))]
            else:
                i = np.flatnonzero(su)[np.argmin(np.abs(self.p[su, 0] - dove) + 10 * (self.n[su, 1] < 0))]
            n = self.n[i]
            q = self.p[i] + n * (self.spesso + 0.014 + abs(n[0]) * spessa / 2 + abs(n[1]) * alta / 2)
            due = []
            for lato, segno in (("sopra", 1), ("sotto", -1)):
                b = self._tonda({**s, "nome": f"Poloidali {nome}, {lato}", "raggio_mm": (q[0] - spessa / 2) * 1e3,
                                 "posizione_mm": [0, 0, segno * q[1] * 1e3]}, segno * q[1], 0.0)
                due.append(len(self.bobine))
                self.bobine.append(b)
            self.coppie.append(due)
        self.equilibrio()

    # ------------------------------------------------------------- avvolgimenti
    def _avvolgi_d(self, rame, dex, sez):
        """Tutte le D in serie con un filo solo; il ritorno sotto le bobine annulla il giro attorno all'asse."""
        p, n = dirada(self.p, self.n, max(28, min(44, 12000 // (self.nd * self.spire_d))))
        m, N, per = len(p) - 1, self.spire_d, self.per
        i = np.arange(N * m + 1)
        g, f = np.minimum(i // m, N - 1), i - np.minimum(i // m, N - 1) * m
        g, f = np.append(g, 0)[:-1], f
        s = np.minimum(g // per, self.strati_d - 1)
        w = (g - s * per + f / m - per / 2) * dex
        w = np.where(s % 2 == 0, w, -w)
        uscita = (s + 0.5) * dex
        una = np.column_stack([p[f] + n[f] * uscita[:, None], w])          # R, z, spostamento tangenziale
        # entrata e uscita dal fianco, collegamenti sotto il fondo della D
        giu, fondo = self.spesso + 1.3 * dex, p[0]
        sotto = lambda d, w: [fondo[0], fondo[1] - d, w]                   # noqa: E731
        a = -per / 2 * dex - 1.05 * dex
        una = np.vstack([sotto(giu, a), sotto(0.5 * dex, a), una, sotto(giu, una[-1, 2])])
        pezzi = []
        fi = 2 * math.pi * np.arange(self.nd) / self.nd
        for k in fi:
            pezzi.append(np.column_stack([una[:, 0] * math.cos(k) - una[:, 2] * math.sin(k),
                                          una[:, 0] * math.sin(k) + una[:, 2] * math.cos(k), una[:, 1]]))
            self.estremi = (k + math.atan2(una[0, 2], fondo[0]), k + math.atan2(una[-1, 2], fondo[0]))
            q = np.linspace(self.estremi[1], k + 2 * math.pi / self.nd + math.atan2(una[0, 2], fondo[0]), 5)[1:-1]
            if k != fi[-1]:
                pezzi.append(np.column_stack([fondo[0] * np.cos(q), fondo[0] * np.sin(q), 0 * q + fondo[1] - giu]))
        q = np.linspace(self.estremi[1], math.atan2(una[0, 2], fondo[0]), 97)
        pezzi.append(np.column_stack([fondo[0] * np.cos(q), fondo[0] * np.sin(q), 0 * q + fondo[1] - giu - 1.1 * dex]))
        punti = np.vstack(pezzi)
        b = B.Bobina.__new__(B.Bobina)
        b.d, b.nome, b.a, b.dex, b.sez = dict(forma="punti"), f"{self.nd} bobine a D", rame, dex, sez
        b.ruota, b.pos = np.eye(3), np.zeros(3)
        b.locali = b.punti = punti
        b.p0, b.p1 = punti[:-1], punti[1:]
        b.dl, b.medi = b.p1 - b.p0, (b.p0 + b.p1) / 2
        b.l = np.linalg.norm(b.dl, axis=1)
        b.lunghezza = float(b.l.sum())
        b._s = {t: B.Sorgente(punti, rame, t) for t in (np.float32, np.float64)}
        b._s["linee"] = b._s[np.float32]
        b.corrente, b.anelli = self.Id, None
        self.sotto = float(-punti[:, 2].min() + dex / 2)
        return b

    def _tonda(self, d, z, corrente):
        b = B.Bobina(d, 0, 48)
        per = d["spire"] / d["strati"]
        i = np.arange(d["spire"])
        s = np.minimum((i / per).astype(int), d["strati"] - 1)
        j = i - s * per
        b.anelli = Anelli(d["raggio_mm"] * 1e-3 + (s + 0.5) * b.dex, z + (j + 0.5 - per / 2) * b.dex, b.a)
        b._s = dict.fromkeys(b._s, b.anelli)
        b.corrente = corrente
        return b

    # --------------------------------------------------------------- equilibrio
    def bordo(self, t):
        return (self.R + self.a * np.cos(t + self.delta * np.sin(t)), self.kappa * self.a * np.sin(t))

    def equilibrio(self):
        """Corrente nel plasma J = (b R/R0 + (1-b) R0/R) (1 - flusso normalizzato), ripartita su anelli;
        a ogni passo le bobine poloidali sono regolate perché il bordo voluto sia una superficie di flusso."""
        passo = self.a / 9
        rr, zz = np.meshgrid(np.arange(-9, 10) * passo + self.R, np.arange(-20, 21) * passo)
        t = np.linspace(0, 2 * math.pi, 361)
        br, bz = self.bordo(t)
        # dentro il bordo: regola dei raggi, sul poligono
        r, z = rr.ravel(), zz.ravel()
        dentro = np.zeros(len(r), bool)
        for i in range(360):
            c = (bz[i] > z) != (bz[i + 1] > z)
            q = np.flatnonzero(c)
            dentro[q] ^= r[q] < br[i] + (z[q] - bz[i]) * (br[i + 1] - br[i]) / (bz[i + 1] - bz[i])
        r, z = r[dentro], z[dentro]
        # specchio sopra-sotto: senza, un plasma allungato scivola in verticale già nel calcolo
        specchio = np.array([int(np.argmin(np.abs(r - u) + np.abs(z + v))) for u, v in zip(r, z)])
        pl = Anelli(r, z, passo * 0.62)                    # raggio di smussamento: la corrente è diffusa
        xb, yb = self.bordo(np.linspace(0, 2 * math.pi, 40, endpoint=False))
        cs = self.bobine[1]
        cb, cp = (cs.anelli.flusso(u, v).sum(1) * cs.corrente for u, v in ((xb, yb), (r, z)))
        gb, gp = (np.stack([sum(self.bobine[i].anelli.flusso(u, v).sum(1) for i in due) for due in self.coppie], 1)
                  for u, v in ((xb, yb), (r, z)))
        pb, pp = pl.flusso(xb, yb), pl.flusso(r, z)
        forma = self.beta * r / self.R + (1 - self.beta) * self.R / r
        w = forma / forma.sum() * self.Ip
        unita = MU0 * self.R * self.Ip / 20                # ordine di grandezza del flusso tra asse e bordo
        for giro in range(80):
            # incognite: tre correnti e il flusso al bordo; un piccolo freno evita correnti inutilmente alte
            A = np.vstack([np.column_stack([gb * 1000 / unita, -np.ones(len(xb))]),
                           np.column_stack([FRENO * np.eye(3), np.zeros(3)])])
            x = np.linalg.lstsq(A, np.concatenate([-(pb @ w + cb) / unita, np.zeros(3)]), rcond=None)[0]
            ic, fb = x[:3] * 1000, x[3] * unita
            fl = pp @ w + gp @ ic + cp
            asse = int(np.argmax(fl))
            norm = np.clip((fl[asse] - fl) / (fl[asse] - fb), 0, 1)
            nuovo = forma * (1 - norm)
            nuovo = (nuovo + nuovo[specchio]) / 2
            lam = self.Ip / nuovo.sum()
            nuovo *= lam
            scarto = np.abs(nuovo - w).max() / w.max()
            w = w + 0.7 * (nuovo - w)
            if scarto < 1e-6:
                break
        else:
            raise Errore("L'equilibrio del plasma non converge: provare un plasma meno allungato o più piccolo.")
        pl.pesi = w / self.Ip
        self.plasma, self.fb, self.ic = pl, fb, ic
        residuo = pb @ w + gb @ ic + cb - fb
        self.errore_bordo = float(np.abs(residuo).max() / (fl[asse] - fb))
        for due, i in zip(self.coppie, ic):
            for k in due:
                self.bobine[k].corrente = float(i)
        # asse magnetico e raggi esterni delle superfici, sul piano equatoriale
        x = np.linspace(self.R - 0.5 * self.a, self.R + 1.3 * self.a, 1500)
        f = self.flusso(x, 0 * x)
        i = int(np.argmax(f[:int(1500 * 1.3 / 1.8)]))
        self.Ra, self.fa = float(x[i]), float(f[i])
        self.fuori = lambda s: float(np.interp(s, (self.fa - f[i:]) / (self.fa - fb), x[i:]))
        # p' = lam b / (R0 dA) (1 - flusso normalizzato): integrale dal bordo all'asse
        self.p0 = lam / passo ** 2 * self.beta / self.R * (self.fa - fb) / 2

    def flusso(self, r, z):
        f = self.plasma.flusso(r, z) @ self.plasma.pesi * self.Ip
        for b in self.bobine[1:]:
            f = f + b.anelli.flusso(r, z).sum(1) * b.corrente
        return f

    def poloidale(self, r, z):
        ar, az = self.plasma.brz(r, z)
        ar, az = ar * self.Ip, az * self.Ip
        for b in self.bobine[1:]:
            q = b.anelli.brz(r, z)
            ar, az = ar + q[0] * b.corrente, az + q[1] * b.corrente
        return ar, az

    def giro_di(self, s, passi=400):
        """Segue una linea per un giro poloidale sulla superficie s: fattore di sicurezza e profilo."""
        F = MU0 * self.nd * self.spire_d * self.Id / (2 * math.pi)
        x = np.array([self.fuori(s), 0.0])
        perimetro = 2 * math.pi * (x[0] - self.Ra) * max(1, self.kappa)
        h = perimetro / passi
        punti, fi = [x], 0.0

        def d(x):
            u, v = self.poloidale(x[:1], x[1:])
            m = math.hypot(u[0], v[0])
            return np.array([u[0], v[0]]) / m, F / (x[0] ** 2 * m)
        for k in range(4 * passi):
            d1, f1 = d(x)
            d2, f2 = d(x + d1 * h / 2)
            d3, f3 = d(x + d2 * h / 2)
            d4, f4 = d(x + d3 * h)
            y, df = x + h * (d1 + 2 * d2 + 2 * d3 + d4) / 6, h * (f1 + 2 * f2 + 2 * f3 + f4) / 6
            if k > 10 and x[1] * y[1] <= 0 and y[0] > self.Ra:
                t = x[1] / (x[1] - y[1])
                return (fi + t * df) / (2 * math.pi), np.array(punti)
            x, fi = y, fi + df
            punti.append(x)
        raise Errore("Le superfici del plasma non si chiudono: ridurre la corrente nel plasma o l'allungamento.")

    # ------------------------------------------------------------------- campo
    def telaio(self):
        """Sagoma (r, z) delle costole isolanti che reggono le bobine poloidali: solo disegno."""
        giu = self.spesso + 0.0015
        su = self.spesso + 0.022 + np.abs(self.n[:, 0]) * self.spessa + np.abs(self.n[:, 1]) * self.alta
        interna = self.bobine[self.coppie[0][0]].anelli
        q = self.p + self.n * (su * 0.75)[:, None]
        buoni = (q[:, 0] >= interna.r.min() - 0.01) & (self.n[:, 0] > -0.9)
        i = int(np.flatnonzero(~buoni)[-1]) + 1              # si parte dal lato interno, in basso
        ordine = np.roll(np.arange(len(buoni)), -i)
        ordine = ordine[buoni[ordine]]
        ordine = ordine[np.linspace(0, len(ordine) - 1, 90).astype(int)]
        p, n = self.p[ordine], self.n[ordine]
        fuori = p + n * su[ordine, None]
        fine = np.abs(fuori[:, 1]).max() - 0.004
        fuori[:, 1] = fuori[:, 1].clip(-fine, fine)          # piedi piani, appoggiati al banco
        return np.round(np.vstack([p + n * giu, fuori[::-1]]), 5).tolist(), float(fine)
    def campo(self, x):
        """Campo di tutte le bobine e del plasma; per simmetria gli anelli si calcolano una volta per ogni (r, z)."""
        r = np.hypot(x[:, 0], x[:, 1])
        coppie, dove = np.unique(np.round(np.column_stack([r, x[:, 2]]), 9), axis=0, return_inverse=True)
        pezzi = [coppie[i:i + 400] for i in range(0, len(coppie), 400)]
        ar, az = np.hstack(list(B.ESECUTORE.map(lambda q: np.array(self.poloidale(q[:, 0], q[:, 1])), pezzi)))
        return self._insieme(x, r, ar[dove.ravel()], az[dove.ravel()], np.float32)

    def _insieme(self, x, r, ar, az, precisione):
        q = ar / np.maximum(r, 1e-9)
        return self.Id * B.campo(x, self.bobine[:1], precisione)[0] + np.stack([q * x[:, 0], q * x[:, 1], az], 1)

    def campo_veloce(self):
        """Come campo(), ma vicino al plasma interpola una tabella: serve a seguire le linee."""
        passo = 0.0025
        r = np.arange(self.R - 1.35 * self.a, self.R + 1.45 * self.a, passo)
        z = np.arange(-1.3 * self.kappa * self.a, 1.3 * self.kappa * self.a + passo, passo)
        rr, zz = np.meshgrid(r, z, indexing="ij")
        t = np.stack(self.poloidale(rr.ravel(), zz.ravel()), 1).reshape(len(r), len(z), 2)

        def pesi(u):                                   # interpolazione cubica
            return np.stack([((2 - u) * u - 1) * u, (3 * u - 5) * u * u + 2, ((4 - 3 * u) * u + 1) * u, (u - 1) * u * u], 1) / 2

        def campo(x):
            q = np.hypot(x[:, 0], x[:, 1])
            u, v = (q - r[0]) / passo, (x[:, 2] - z[0]) / passo
            if not (u.min() >= 1 and v.min() >= 1 and u.max() < len(r) - 2 and v.max() < len(z) - 2):
                return self.campo(x)
            i, j = u.astype(int), v.astype(int)
            k = np.arange(-1, 3)
            b = np.einsum("nabc,na,nb->nc", t[i[:, None, None] + k[:, None], j[:, None, None] + k],
                          pesi(u - i), pesi(v - j))
            return self._insieme(x, q, b[:, 0], b[:, 1], "linee")
        return campo

    def induttanze(self, rho):
        """Bobine a D filo per filo, le altre con la formula di Maxwell per anelli coassiali."""
        n = len(self.bobine)
        L = np.zeros((n, n))
        L[0, 0] = B.matrici(self.bobine[:1], 0, rho)[3][0, 0]
        for i in range(1, n):
            for j in range(1, n):
                p, q = self.bobine[i].anelli, self.bobine[j].anelli
                f = 2 * math.pi * p.flusso(q.r, q.z)
                if i == j:       # anello con sé stesso: raggio equivalente del filo tondo pieno
                    r = p.r
                    np.fill_diagonal(f, MU0 * r * (np.log(8 * r / self.bobine[i].a) - 1.75))
                L[i, j] = f.sum()
        return (L + L.T) / 2

    def calcola(self):
        rho = B.RHO20 * (1 + B.ALFA * (self.temp - 20))
        L = self.induttanze(rho)
        cor = np.array([b.corrente for b in self.bobine])
        f95, _ = self.giro_di(0.95)
        f0, _ = self.giro_di(0.03)
        fi = np.linspace(0, 2 * math.pi / self.nd, 9)
        b0 = MU0 * self.nd * self.spire_d * self.Id / (2 * math.pi * self.R)
        re = self.R + self.a
        x = np.column_stack([re * np.cos(fi), re * np.sin(fi), 0 * fi])
        bt = self.Id * np.sum(B.campo(x, self.bobine[:1], np.float64)[0]
                              * np.column_stack([-np.sin(fi), np.cos(fi), 0 * fi]), 1)
        # forza sulla prima D, dal campo nel mezzo di ogni tratto
        d = self.bobine[0]
        ang = np.angle(np.exp(1j * np.arctan2(d.medi[:, 1], d.medi[:, 0])))
        qui = (np.abs(ang) < math.pi / self.nd) & (d.medi[:, 2] > -self.h - self.spesso)
        forza = self.Id * np.cross(d.dl[qui], self.Id * B.campo(d.medi[qui], [d], np.float64)[0]).sum(0)
        cs = self.bobine[1]
        serve = self._autoflusso()
        return dict(rho=rho, L=L, cor=cor, q95=f95, q0=f0, b0=b0, ondula=float(np.ptp(bt) / abs(bt.max() + bt.min())),
                    forza=float(-forza[0]),
                    flusso=float(2 * math.pi * abs(cs.anelli.flusso(np.array([self.R]), np.zeros(1)).sum() * cs.corrente)),
                    serve=serve)

    def _autoflusso(self):
        """Flusso magnetico (Wb) da fornire al plasma per portarlo alla sua corrente, senza contarne la resistenza."""
        p = self.plasma
        return float(2 * math.pi * p.pesi @ (p.flusso(p.r, p.z) @ p.pesi) * self.Ip)


def analizza(conf, punti_griglia=52000, solo_testo=False):
    k = Tokamak(conf)
    r = k.calcola()
    note, righe = [], []
    for i, b in enumerate(k.bobine):
        res, j = r["rho"] * b.lunghezza / b.sez, abs(b.corrente) / (b.sez * 1e6)
        righe.append(dict(nome=b.nome, spire=b.d.get("spire", k.nd * k.spire_d), lunghezza=b.lunghezza,
                          sezione=b.sez * 1e6, diametro=2e3 * b.a, peso=b.lunghezza * b.sez * 8960, Rdc=res, Rac=res,
                          L=float(r["L"][i, i]), I=B.fasore(b.corrente), V=B.fasore(res * b.corrente),
                          P=res * b.corrente ** 2, J=j, carico=None, Pcarico=0.0))
    peggio = max(righe, key=lambda q: q["J"])
    scalda = r["rho"] * (peggio["J"] * 1e6) ** 2 / CALORE_RAME
    if peggio["J"] > 5:
        note.append(f"Correnti adatte solo a impulsi brevi: in «{peggio['nome']}» passano {peggio['J']:.0f} A/mm² "
                    f"e il rame si scalda di circa {scalda:.0f} °C ogni secondo.")
    if r["q95"] < 2:
        note.append("Fattore di sicurezza al bordo sotto 2: in un tokamak vero il plasma sarebbe instabile. "
                    "Serve meno corrente nel plasma o più campo toroidale.")
    if r["flusso"] < r["serve"]:
        note.append("Il solenoide centrale non fornisce abbastanza flusso per portare il plasma a questa corrente.")
    if k.errore_bordo > 0.06:
        note.append("Con tre coppie di bobine poloidali la forma voluta del plasma si ottiene solo in parte.")
    cor, L = r["cor"], r["L"]
    energia = 0.5 * float(cor @ L @ cor)
    ris = dict(
        f=0, temp=k.temp, delta=None, bobine=righe, accoppiamenti=[], note=note,
        totale=dict(modo="alimentatori separati", P=sum(q["P"] for q in righe), energia=energia),
        tokamak=[["Campo toroidale al centro del plasma", r["b0"], "T"],
                 ["Ondulazione del campo al bordo esterno", r["ondula"], "%"],
                 ["Corrente nel plasma", k.Ip, "A"], ["Fattore di sicurezza q al bordo", r["q95"], ""],
                 ["Fattore di sicurezza q vicino all'asse", r["q0"], ""], ["Pressione del plasma al centro", k.p0, "Pa"],
                 ["Flusso dato dal solenoide centrale", r["flusso"], "Wb"],
                 ["Flusso che serve al plasma, almeno", r["serve"], "Wb"],
                 ["Spinta verso l'asse su ogni bobina a D", r["forza"], "N"],
                 ["Riscaldamento del rame, al secondo", scalda, "°C"]])
    if solo_testo:
        return dict(ris=ris)
    # volume da mostrare
    tutti = np.vstack([b.punti for b in k.bobine])
    lo, hi = tutti.min(0), tutti.max(0)
    mezzi = np.maximum(np.abs(lo), np.abs(hi)) + 0.05
    centro = np.zeros(3)
    dim = np.maximum(8, np.round(2 * mezzi * (punti_griglia / np.prod(2 * mezzi)) ** (1 / 3))).astype(int)
    assi = [np.linspace(-m, m, q) for m, q in zip(mezzi, dim)]
    zz, yy, xx = np.meshgrid(assi[2], assi[1], assi[0], indexing="ij")
    bg = k.campo(np.stack([xx, yy, zz], -1).reshape(-1, 3))
    modulo = np.linalg.norm(bg, axis=1)
    scala = float(np.quantile(modulo, 0.998))
    # linee: partono da tre superfici annidate
    partenze = []
    for s, quante in ((0.02, 1), (0.3, 2), (0.9, 4)):
        fi = 2 * math.pi * (np.arange(quante) + 0.2) / quante
        q = k.fuori(s)
        partenze.append(np.column_stack([q * np.cos(fi), q * np.sin(fi), 0 * fi]))
    veloce = k.campo_veloce()
    linee = B.traccia(np.vstack(partenze), k.bobine, np.ones((1, 1)), centro, mezzi, 300,
                      fonte=lambda x, vive: veloce(x))[0]
    superfici = []
    for s in (0.2, 0.55, 0.985):
        q = k.giro_di(s, 120)[1]
        superfici.append(np.round(q[np.linspace(0, len(q) - 1, 64).round().astype(int)], 6).tolist())
    ris["campo"] = dict(centro=float(np.linalg.norm(k.campo(np.zeros((1, 3)))[0])), massimo=float(modulo.max()),
                        minore=0.0, piano=2)
    # le stesse linee senza plasma e senza le altre bobine: anelli attorno all'asse
    t = 2 * math.pi * np.arange(8) / 8
    giri = B.traccia(np.column_stack([k.R + 0.72 * k.a * np.cos(t), 0 * t, 0.72 * k.kappa * k.a * np.sin(t)]),
                     k.bobine, np.ones((1, 1)), centro, mezzi, 320,
                     fonte=lambda x, vive: k.Id * B.campo(x, k.bobine[:1], "linee")[0])[0]
    sagoma, fondo = k.telaio()
    cs = k.bobine[1]

    def scrivi(linee):
        return [dict(p=B.b64(q["p"], "<f4"), b=B.b64(q["b"] / scala, "<f4"), c=q["chiusa"]) for q in linee]
    return dict(
        ris=ris, conf=conf, centro=centro.tolist(), mezzi=mezzi.tolist(), dim=dim.tolist(), scala=scala, fase0=0.0,
        re=B.b64(np.column_stack([bg / scala, 0 * modulo]).clip(-6e4, 6e4), "<f2"),
        im=B.b64(np.zeros(4 * len(bg)), "<f2"),
        fili=[dict(p=B.b64(b.punti, "<f4"), a=b.a, nome=b.nome, c=b.pos.tolist(), asse=[0, 0, 1], carico=None,
                   I=[b.corrente, 0.0]) for b in k.bobine],
        linee=[dict(fase=0.0, l=scrivi(linee))],
        tokamak=dict(n=k.nd, superfici=superfici, linee=scrivi(giri), telaio=sagoma, fondo=fondo,
                     tubo=cs.d["raggio_mm"] * 1e-3, fuori=float(cs.anelli.r.max() + cs.dex / 2),
                     alto=float(cs.anelli.z.max() + cs.dex / 2)))
