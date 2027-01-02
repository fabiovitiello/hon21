#!/usr/bin/env python3
"""Campo magnetico delle bobine in rame: calcolo e rendering 3D.

    python3 bobine.py                           apre il programma nel browser
    python3 bobine.py esempi/helmholtz.json     lo apre con quella configurazione
    python3 bobine.py x.json --html campo.html  salva la vista 3D in un file unico
    python3 bobine.py --modelli modelli.html    tutti gli esempi in una pagina sola
    python3 bobine.py x.json --csv asse.csv     salva il campo lungo l'asse
    python3 bobine.py x.json --testo            stampa solo i risultati

Serve solo numpy (pip install numpy). Bobine in aria; il ferro è previsto solo
nel trasformatore a lamierini (trasformatore.py). I magneti di un piccolo tokamak
stanno in tokamak.py.
Tensioni e correnti sono valori efficaci (RMS); in continua coincidono col valore reale.
"""
import argparse
import base64
import gzip
import json
import math
import os
import sys
import threading
import webbrowser
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")   # i fili di calcolo li gestisce questo programma
import numpy as np  # noqa: E402

sys.modules.setdefault("bobine", sys.modules[__name__])   # anche quando è avviato come programma
CARTELLA = os.path.dirname(os.path.abspath(__file__))
MU0 = 4e-7 * math.pi
C_LUCE = 299792458.0
RHO20 = 1.7241e-8       # rame, ohm m a 20 °C
ALFA = 0.00393          # 1/°C
MAX_SEGMENTI = 14000    # oltre si usano meno lati per spira
MAX_SEGMENTI_ASSOLUTI = 24000
FORME = ("solenoide", "rettangolare", "spirale", "spirale_rettangolare",
         "conica", "toroide", "punti")


class Errore(ValueError):
    """Configurazione non valida: il messaggio va mostrato all'utente."""


def numero(d, chiave, default=None, minimo=None, positivo=False):
    v = d.get(chiave)
    if v is None or v == "":
        if default is None:
            raise Errore(f"Manca il valore «{chiave}».")
        return default
    try:
        v = float(v)
    except (TypeError, ValueError):
        raise Errore(f"«{chiave}» deve essere un numero.")
    if not math.isfinite(v):
        raise Errore(f"«{chiave}» non è un numero valido.")
    if positivo and v <= 0:
        raise Errore(f"«{chiave}» deve essere maggiore di zero.")
    if minimo is not None and v < minimo:
        raise Errore(f"«{chiave}» deve essere almeno {minimo:g}.")
    return v


def facoltativo(d, chiave, **k):
    return None if d.get(chiave) in (None, "") else numero(d, chiave, **k)


# ------------------------------------------------------------------ geometria

def contorno(forma, d, lati):
    """Una spira come centri + versori: il punto è centro + (raggio + scarto) * versore."""
    if forma in ("rettangolare", "spirale_rettangolare"):
        lx = numero(d, "lato_x_mm", positivo=True) * 5e-4     # mezzo lato in m
        ly = numero(d, "lato_y_mm", positivo=True) * 5e-4
        rc = min(numero(d, "raggio_angoli_mm", 1.0, minimo=0) * 1e-3, lx, ly)
        ad_angolo = max(2, lati // 12)
        lungo = max(3, lati // 6)
        cen, ver = [], []
        for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            c = np.array([sx * (lx - rc), sy * (ly - rc)])
            ang = np.linspace(0, math.pi / 2, ad_angolo + 1) + q * math.pi / 2
            cen += [c] * len(ang)
            ver += [np.array([math.cos(a), math.sin(a)]) for a in ang]
            sx2, sy2 = ((-1, 1), (-1, -1), (1, -1), (1, 1))[q]
            c2 = np.array([sx2 * (lx - rc), sy2 * (ly - rc)])
            for f in np.linspace(0, 1, lungo + 1)[1:-1]:
                cen.append(c + (c2 - c) * f)
                ver.append(ver[-1])
        cen, ver = np.array(cen), np.array(ver)
        p = cen + rc * ver
        passi = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
        tieni = passi > 1e-9                 # angoli vivi: punti coincidenti
        if rc < 1e-9:
            tieni[:] = True
        cen, ver = cen[tieni], ver[tieni]
        # frazione del giro presa a metà strato per restare crescente anche con rc = 0
        p = cen + (rc + 1e-4) * ver
        passi = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
        fr = np.concatenate([[0], np.cumsum(passi)]) / passi.sum()
        cen, ver = np.vstack([cen, cen[:1]]), np.vstack([ver, ver[:1]])
        return fr, cen, ver, rc
    r = numero(d, "raggio_mm", positivo=True) * 1e-3
    fr = np.arange(lati + 1) / lati
    a = 2 * math.pi * fr
    # il poligono ha la stessa area del cerchio: errore molto minore a pari lati
    k = math.sqrt((2 * math.pi / lati) / math.sin(2 * math.pi / lati))
    ver = k * np.stack([np.cos(a), np.sin(a)], 1)
    return fr, np.zeros_like(ver), ver, r


def filo(d):
    """Raggio del rame, diametro esterno con isolante, sezione (m, m, m2)."""
    sez = facoltativo(d, "sezione_mm2", positivo=True)
    dia = facoltativo(d, "diametro_mm", positivo=True)
    if sez is None and dia is None:
        raise Errore("Indicare «sezione_mm2» oppure «diametro_mm» del filo.")
    if sez is None:
        sez = math.pi * dia ** 2 / 4
    elif dia is not None and abs(math.pi * dia ** 2 / 4 - sez) > 0.03 * sez:
        raise Errore("«sezione_mm2» e «diametro_mm» non corrispondono: indicarne uno solo.")
    a = math.sqrt(sez / math.pi) * 1e-3
    return a, 2 * a + 2 * numero(d, "isolante_mm", 0.03, minimo=0) * 1e-3, sez * 1e-6


def costruisci(d, lati):
    """Punti dell'asse del filo (m) nel riferimento proprio della bobina."""
    forma = d.get("forma", "solenoide")
    if forma not in FORME:
        raise Errore(f"Forma «{forma}» sconosciuta. Forme possibili: {', '.join(FORME)}.")
    a, dex, _ = filo(d)
    if forma == "punti":
        try:
            p = np.array(d["punti_mm"], float) * 1e-3
            ok = p.ndim == 2 and p.shape[1] == 3 and len(p) >= 2 and np.isfinite(p).all()
        except (KeyError, TypeError, ValueError):
            ok = False
        if not ok:
            raise Errore("«punti_mm» deve essere un elenco di almeno due punti [x, y, z].")
        p = p[np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9])]
        if len(p) < 2:
            raise Errore("I punti della bobina coincidono tutti.")
        return p
    n = numero(d, "spire", positivo=True)
    strati = int(numero(d, "strati", 1, minimo=1))
    if n / strati < 0.5:
        raise Errore("Troppi strati per il numero di spire.")
    if n * 12 > MAX_SEGMENTI_ASSOLUTI:
        raise Errore(f"Troppe spire: massimo {MAX_SEGMENTI_ASSOLUTI // 12}.")
    npl = n / strati
    passo = facoltativo(d, "passo_mm", positivo=True)
    passo = dex if passo is None else passo * 1e-3
    if passo < dex * 0.999 and n > 1 and forma != "toroide":
        raise Errore(f"Il passo ({passo*1e3:.3g} mm) è minore del filo isolato "
                     f"({dex*1e3:.3g} mm): le spire si sovrappongono.")
    if forma == "toroide":
        rt = numero(d, "raggio_mm", positivo=True) * 1e-3            # anello
        rs = numero(d, "raggio_sezione_mm", positivo=True) * 1e-3    # tubo
        ultimo = rs + (strati - 0.5) * dex
        if ultimo + dex / 2 >= rt:
            raise Errore("Il toroide è chiuso al centro: ridurre sezione o strati.")
        posto = 2 * math.pi * (rt - ultimo)
        if npl * dex > posto:
            raise Errore(f"Nel toroide entrano al massimo {int(posto/dex)} spire per strato, "
                         f"ne servono {npl:.0f}: aumentare gli strati.")
        m = max(2, round(n * lati))
        t = np.linspace(0, n, m + 1)
        strato = np.minimum(np.floor(t / npl + 1e-9), strati - 1)
        k = math.sqrt((2 * math.pi / lati) / math.sin(2 * math.pi / lati))
        r = (rs + (strato + 0.5) * dex) * k
        fi, te = 2 * math.pi * t / npl, 2 * math.pi * t
        rr = rt + r * np.cos(te)
        return np.stack([rr * np.cos(fi), rr * np.sin(fi), r * np.sin(te)], 1)

    fr, cen, ver, r0 = contorno(forma, d, lati)
    giri = np.arange(math.ceil(n))
    t = (giri[:, None] + fr[None, :-1]).ravel()
    t = t[t < n - 1e-9]
    salti = np.arange(1, strati) * npl
    # due punti a ogni cambio di strato: fine del vecchio, inizio del nuovo
    t = np.concatenate([t[np.min(np.abs(t[:, None] - salti[None]), 1) > 1e-9]
                        if strati > 1 else t, salti, salti, [n]])
    strato = np.concatenate([np.floor(t[:len(t) - 2 * len(salti) - 1] / npl),
                             np.arange(strati - 1), np.arange(1, strati), [strati - 1]])
    ordine = np.lexsort((strato, t))
    t, strato = t[ordine], np.minimum(strato[ordine], strati - 1)
    f = t % 1
    f[(f > 1 - 1e-9)] = 0
    c = np.stack([np.interp(f, fr, cen[:, i]) for i in (0, 1)], 1)
    v = np.stack([np.interp(f, fr, ver[:, i]) for i in (0, 1)], 1)
    u = t - strato * npl                              # spire fatte in questo strato
    u = np.where(strato % 2 == 0, u, npl - u)         # avanti e indietro
    if forma.startswith("spirale"):
        scarto = dex / 2 + u * passo
        z = (strato - (strati - 1) / 2) * dex
    else:
        scarto = (strato + 0.5) * dex
        z = (u - npl / 2) * passo
        if forma == "conica":
            r1 = numero(d, "raggio_fine_mm", positivo=True) * 1e-3
            scarto = scarto + (r1 - r0) * u / npl
    xy = c + (r0 + scarto)[:, None] * v
    p = np.column_stack([xy, z])
    return p[np.concatenate([[True], np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-10])]


def terna(d, chiave, default):
    v = d.get(chiave, default)
    try:
        v = np.array(v, float)
        ok = v.shape == (3,) and np.isfinite(v).all()
    except (TypeError, ValueError):
        ok = False
    if not ok:
        raise Errore(f"«{chiave}» deve contenere tre numeri.")
    return v


def rotazione(asse):
    """Matrice che porta z sull'asse dato."""
    n = np.linalg.norm(asse)
    if n < 1e-12:
        raise Errore("«asse» non può essere nullo.")
    w = asse / n
    if w[2] < -1 + 1e-12:
        return np.diag([1.0, -1.0, -1.0])
    v = np.array([-w[1], w[0], 0.0])                  # z x w
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + w[2])


# ------------------------------------------------------------- campo e potenziale

class Sorgente:
    """Spezzata di filo preparata per il calcolo del campo."""

    def __init__(self, punti, a, tipo):
        self.o = punti.mean(0)                       # coordinate vicine a zero: meno arrotondamenti
        p = punti - self.o
        dl = np.diff(p, axis=0)
        self.p = p.astype(tipo)
        self.dl = dl.T.astype(tipo)                                  # 3 x n
        self.pdl = np.sum(p[:-1] * dl, 1).astype(tipo)
        self.l2 = np.sum(dl * dl, 1).astype(tipo)
        self.a2l2 = (a * a * np.sum(dl * dl, 1)).astype(tipo)
        self.momenti = np.hstack([dl, np.cross(dl, p[:-1])]).astype(tipo)     # n x 6
        self.tipo = tipo

    def campo(self, x):
        """Biot-Savart esatto per segmenti rettilinei, 1 A: (m,3) -> (m,3).
        Dentro il rame (distanza < a) il campo decresce fino a zero al centro."""
        x = (x - self.o).astype(self.tipo)
        d = x[:, 0:1] - self.p[None, :, 0]
        q2 = d * d
        for i in (1, 2):
            d = x[:, i:i + 1] - self.p[None, :, i]
            q2 += d * d
        q1 = np.sqrt(q2)
        m1, m2, q2 = q1[:, :-1], q1[:, 1:], q2[:, :-1]
        s = x @ self.dl - self.pdl                    # r1 . dl
        pr = q2 - s                                   # r1 . r2
        c2 = q2 * self.l2 - s * s                     # |r1 x r2|^2
        q = m1 * m2
        minuscolo = np.finfo(self.tipo).tiny
        # due forme equivalenti: di fianco al segmento e oltre le sue estremità
        num = np.where(pr < 0, q - pr, np.clip(c2 / self.a2l2, 0, 1))
        den = np.where(pr < 0, np.maximum(c2, self.a2l2), q + np.abs(pr))
        g = (m1 + m2) * num / (q * den + minuscolo)
        w = (g @ self.momenti).astype(float)          # somma di g dl  e  g (dl x p0)
        return np.cross(w[:, :3], x) - w[:, 3:]


def campo(x, bobine, precisione=np.float32):
    """Campo (T) per 1 A in ciascuna bobina: (numero bobine, m, 3).
    precisione "linee": filo descritto con meno lati, solo per disegnare le linee di campo."""
    x = np.atleast_2d(np.asarray(x, float))
    ris = np.zeros((len(bobine), len(x), 3))
    lavori = []
    for k, b in enumerate(bobine):
        blocco = max(1, 150000 // len(b.p0))
        lavori += [(k, i, i + blocco) for i in range(0, len(x), blocco)]

    def fai(l):
        k, i, j = l
        ris[k, i:j] = MU0 / (4 * math.pi) * bobine[k].sorgente(precisione).campo(x[i:j])
    list(ESECUTORE.map(fai, lavori))
    return ris


ESECUTORE = ThreadPoolExecutor(os.cpu_count() or 1)


class Bobina:
    def __init__(self, d, indice, lati):
        self.d = d
        self.nome = str(d.get("nome") or f"Bobina {indice + 1}")[:60]
        self.a, self.dex, self.sez = filo(d)
        self.ruota = rotazione(terna(d, "asse", [0, 0, 1]))
        self.pos = terna(d, "posizione_mm", [0, 0, 0]) * 1e-3
        locali = costruisci(d, lati)
        if numero(d, "verso", 1) < 0:
            locali = locali[::-1]
        self.locali = locali
        self.punti = locali @ self.ruota.T + self.pos
        self.p0, self.p1 = self.punti[:-1], self.punti[1:]
        self.dl = self.p1 - self.p0
        self.l = np.linalg.norm(self.dl, axis=1)
        self.medi = (self.p0 + self.p1) / 2
        self.lunghezza = float(self.l.sum())
        self._s = {t: Sorgente(self.punti, self.a, t) for t in (np.float32, np.float64)}
        # al massimo 2400 lati, tenendo sempre gli spigoli delle bobine rettangolari
        k = 1 if d.get("forma") in ("punti", "rettangolare", "spirale_rettangolare") else \
            max(1, min(math.ceil(len(self.p0) / 2400), lati // 16))
        self._s["linee"] = Sorgente(self.punti[np.unique(np.r_[0:len(self.punti):k, len(self.punti) - 1])],
                                    self.a, np.float32)

    def sorgente(self, tipo):
        return self._s[tipo]


def rapporto_bessel(x):
    """J1(x)/J0(x) con frazione continua, x complesso."""
    n = int(1.5 * abs(x)) + 40
    r = 0j
    for k in range(n, 0, -1):
        r = x * x / (2 * k - r)
    return r / x


def matrici(bobine, f, rho):
    """R in continua, R in alternata (con pelle e prossimità) e L tra tutte le bobine."""
    n = len(bobine)
    w = 2 * math.pi * f
    rdc = np.array([rho * b.lunghezza / b.sez for b in bobine])
    rpelle, lint, gpross = rdc.copy(), np.zeros(n), np.zeros(n)
    for i, b in enumerate(bobine):
        lint[i] = MU0 / (8 * math.pi) * b.lunghezza
        if f > 0:
            k = np.sqrt(-1j * w * MU0 / rho)
            x = k * b.a
            if abs(x) > 1e-2:
                r = rapporto_bessel(x)
                z = k * rho / (2 * math.pi * b.a) / r * b.lunghezza
                rpelle[i], lint[i] = z.real, z.imag / w
                j2 = 2 * r / x - 1
            else:
                j2 = x * x / 8
            # perdite per metro di un filo tondo in campo trasversale: P = g |B|^2 (valore di picco)
            gpross[i] = math.pi * b.a ** 2 * w / MU0 * abs(j2.imag)
    L = np.zeros((n, n))
    rpross = np.zeros((n, n))
    for i, b in enumerate(bobine):
        s = np.concatenate([[0], np.cumsum(b.l)])
        sm = (s[:-1] + s[1:]) / 2
        t = b.dl / b.l[:, None]
        for j, q in enumerate(bobine):
            blocco = max(1, 150000 // len(q.p0))

            def fai(ini, i=i, j=j, b=b, q=q, blocco=blocco, sm=sm):
                x = b.medi[ini:ini + blocco]
                m1 = _dist2(x, q.p0)
                m2 = _dist2(x, q.p1)
                if i == j:        # sul filo stesso: distanza media dalla superficie
                    vicino = np.abs(sm[ini:ini + blocco, None] - sm[None]) < \
                        8 * b.a + (b.l[ini:ini + blocco, None] + b.l[None]) / 2
                    m1, m2 = m1 + vicino * b.a ** 2, m2 + vicino * b.a ** 2
                m = np.sqrt(m1) + np.sqrt(m2)
                pot = np.log((m + q.l) / np.maximum(m - q.l, 1e-15))
                cosi = b.dl[ini:ini + blocco] @ (q.dl / q.l[:, None]).T
                return float((pot * cosi).sum())
            L[i, j] = MU0 / (4 * math.pi) * sum(
                ESECUTORE.map(fai, range(0, len(b.p0), blocco)))
        if f > 0:
            bb = campo(b.medi, bobine, np.float64)
            bb -= np.einsum("kij,ij->ki", bb, t)[..., None] * t
            # 1/2 g |B|^2 con B di picco = 1/2 I^2 R  ->  R = 2 g B^2 per 1 A
            rpross += 2 * gpross[i] * np.einsum("kij,lij,i->kl", bb, bb, b.l)
    L = (L + L.T) / 2 + np.diag(lint)
    return rdc, rpelle, rpross, L


def _dist2(x, p):
    d = x[:, None] - p[None]
    return np.einsum("ijk,ijk->ij", d, d)


# ------------------------------------------------------------------- circuito

def risolvi(conf, bobine, Z):
    """Correnti e tensioni efficaci (complesse) di ogni bobina."""
    n = len(bobine)
    modo = conf.get("collegamento", "serie")
    note = []
    if modo in ("serie", "parallelo"):
        if any(b.d.get("carico_ohm") not in (None, "") for b in bobine):
            note.append("Il carico viene ignorato: vale solo con bobine indipendenti.")
        v, i = facoltativo(conf, "tensione_V", minimo=0), facoltativo(conf, "corrente_A", minimo=0)
        if v is None and i is None:
            raise Errore("Indicare la tensione, la corrente o entrambe.")
        uno = np.ones(n, complex) if modo == "serie" else np.linalg.solve(Z, np.ones(n, complex))
        itot = 1 if modo == "serie" else uno.sum()
        vtot = (Z @ uno).sum() if modo == "serie" else 1
        zeq = vtot / itot
        if v is None:
            k = i / itot
        else:
            k = v / vtot
            if i is not None and abs(k * itot) > i:
                note.append(f"L'alimentatore è in limite di corrente: dà {i:g} A e la tensione scende "
                            f"da {v:g} V a {i * abs(zeq):.3g} V.")
                k *= i / abs(k * itot)
        cor = uno * k
        return cor, Z @ cor, dict(modo=modo, I=itot * k, V=vtot * k, Z=zeq), note
    if modo != "indipendenti":
        raise Errore("«collegamento» può essere serie, parallelo o indipendenti.")
    cor, ten = np.zeros(n, complex), np.zeros(n, complex)
    nota_i, limiti = np.zeros(n, bool), np.full(n, np.inf)
    carico = np.zeros(n)
    for k, b in enumerate(bobine):
        fase = np.exp(1j * math.radians(numero(b.d, "fase_gradi", 0)))
        if b.d.get("aperta"):
            nota_i[k] = True
            continue
        v, i = facoltativo(b.d, "tensione_V", minimo=0), facoltativo(b.d, "corrente_A", minimo=0)
        r = facoltativo(b.d, "carico_ohm", minimo=0)
        if r is not None:
            if v is not None or i is not None:
                raise Errore(f"{b.nome}: una bobina con il carico non può avere anche tensione o corrente.")
            carico[k] = r          # maglia chiusa sul carico: V + R I = 0
            continue
        if v is None and i is None:
            raise Errore(f"{b.nome}: indicare tensione o corrente, un carico, oppure «aperta».")
        if v is None:
            nota_i[k], cor[k] = True, i * fase
        else:
            ten[k] = v * fase
            limiti[k] = np.inf if i is None else i
    Zc = Z + np.diag(carico)
    for _ in range(n + 1):
        lib = ~nota_i
        if lib.any():
            cor[lib] = np.linalg.solve(Zc[np.ix_(lib, lib)],
                                       ten[lib] - Zc[np.ix_(lib, nota_i)] @ cor[nota_i])
        fuori = lib & (np.abs(cor) > limiti * (1 + 1e-9))
        if not fuori.any():
            break
        for k in np.flatnonzero(fuori):
            cor[k] *= limiti[k] / abs(cor[k])
            nota_i[k] = True
            note.append(f"{bobine[k].nome}: alimentatore in limite di corrente a {limiti[k]:g} A.")
    return cor, Z @ cor, dict(modo=modo, carico=carico), note


# ---------------------------------------------------------------- linee di campo

def semi(bobine, correnti):
    """Punti di partenza delle linee: dentro ogni bobina e attorno."""
    p = []
    per = max(10, 44 // len(bobine))
    for b, i in zip(bobine, correnti):
        if abs(i) < 1e-3 * max(abs(correnti)):
            continue
        forma = b.d.get("forma", "solenoide")
        loc = []
        if forma == "toroide":
            rt, rs = float(b.d["raggio_mm"]) * 1e-3, float(b.d["raggio_sezione_mm"]) * 1e-3
            for k in range(per // 2):
                r, a = rs * 0.85 * math.sqrt((k + 0.5) / (per // 2)), k * 2.399963
                loc.append([rt + r * math.cos(a), 0, r * math.sin(a)])
        elif forma == "punti":
            c = b.locali.mean(0)
            passo = max(1, len(b.locali) // per)
            loc = [c + (q - c) * s for q, s in zip(b.locali[::passo], np.tile([.25, .5, .75, 1.3], per))]
        else:
            r = np.linalg.norm(b.locali[:, :2], axis=1)
            medio = b.locali[np.abs(b.locali[:, 2]) <= np.abs(b.locali[:, 2]).min() + b.dex]
            ang = np.arctan2(medio[:, 1], medio[:, 0])
            rmin = np.linalg.norm(medio[:, :2], axis=1)
            for k in range(per):
                a = (k * 2.399963 + 0.3) % (2 * math.pi) - math.pi
                vic = np.abs(np.angle(np.exp(1j * (ang - a)))) < 0.4
                lim = rmin[vic].min() if vic.any() else r.min()
                q = 0.96 * lim * math.sqrt((k + 0.05) / per)
                loc.append([q * math.cos(a), q * math.sin(a), 0])
        p.append(np.array(loc) @ b.ruota.T + b.pos)
    return np.vstack(p)


def traccia(partenze, bobine, cor, centro, mezzi, passi=380, fonte=None):
    """Linee di campo con Runge-Kutta 4 a passo costante, nei due versi.
    cor: correnti (m, bobine), una riga per istante. Restituisce un elenco di linee per istante.
    fonte(punti, indici): campo calcolato altrove, al posto di quello delle bobine in aria."""
    h = float(max(mezzi)) / 65
    istanti = len(cor)
    partenze = np.tile(partenze, (istanti, 1))
    n = len(partenze)
    cor = np.tile(np.repeat(cor, n // istanti, 0), (2, 1)).T

    def dir_(x):
        b = fonte(x, vive) if fonte else np.einsum("ki,kij->ij", cor[:, vive], campo(x, bobine, "linee"))
        m = np.linalg.norm(b, axis=1)
        return b / np.maximum(m, 1e-30)[:, None], m
    x = np.vstack([partenze, partenze])
    s = np.repeat([1.0, -1.0], n) * h
    strada, moduli = np.full((passi + 1, 2 * n, 3), np.nan), np.full((passi + 1, 2 * n), np.nan)
    vive = np.arange(2 * n)
    chiusa = np.zeros(n, bool)
    for k in range(passi + 1):
        y = x[vive]
        d1, m = dir_(y)
        strada[k, vive], moduli[k, vive] = y, m
        hh = s[vive, None]
        d2, _ = dir_(y + d1 * hh / 2)
        d3, _ = dir_(y + d2 * hh / 2)
        d4, _ = dir_(y + d3 * hh)
        z = y + hh * (d1 + 2 * d2 + 2 * d3 + d4) / 6
        x[vive] = z
        ok = (np.abs(z - centro) <= mezzi).all(1) & (m > 0)
        if k > 8:                               # tornata al punto di partenza
            torna = np.linalg.norm(z - partenze[vive % n], axis=1) < 0.75 * h
            for j in vive[torna & ok & (vive < n)]:
                chiusa[j] = True
                strada[k + 1 if k < passi else k, j] = partenze[j]
                moduli[k + 1 if k < passi else k, j] = moduli[0, j]
            ok &= ~torna
        ok &= ~chiusa[vive % n]
        vive = vive[ok]
        if not len(vive):
            break
    linee = [[] for _ in range(istanti)]
    for j in range(n):
        a, ma = strada[:, j], moduli[:, j]
        a, ma = a[~np.isnan(ma)], ma[~np.isnan(ma)]
        if not chiusa[j]:
            c, mc = strada[:, j + n], moduli[:, j + n]
            c, mc = c[~np.isnan(mc)][:0:-1], mc[~np.isnan(mc)][:0:-1]
            a, ma = np.vstack([c, a]), np.concatenate([mc, ma])
        if len(a) < 6:
            continue
        idx = np.unique(np.linspace(0, len(a) - 1, min(len(a), 170)).round().astype(int))
        linee[j * istanti // n].append(dict(p=a[idx], b=ma[idx], chiusa=bool(chiusa[j])))
    return linee


# ------------------------------------------------------------------- calcolo

def b64(a, tipo):
    return base64.b64encode(np.asarray(a, tipo).tobytes()).decode()


def prepara(conf):
    if not isinstance(conf, dict) or not isinstance(conf.get("bobine"), list) or not conf["bobine"]:
        raise Errore("La configurazione deve contenere almeno una bobina.")
    if len(conf["bobine"]) > 12 or not all(isinstance(b, dict) for b in conf["bobine"]):
        raise Errore("Si possono descrivere da 1 a 12 bobine.")
    spire = sum(numero(b, "spire", positivo=True) for b in conf["bobine"] if b.get("forma") != "punti")
    lati = int(np.clip(MAX_SEGMENTI // max(spire, 1), 12, 72)) // 4 * 4
    if spire * lati > MAX_SEGMENTI_ASSOLUTI:
        raise Errore(f"Troppe spire in totale: massimo {MAX_SEGMENTI_ASSOLUTI // 12}.")
    bobine = [Bobina(b, i, lati) for i, b in enumerate(conf["bobine"])]
    if sum(len(b.p0) for b in bobine) > 1.4 * MAX_SEGMENTI_ASSOLUTI:
        raise Errore("Bobine troppo complesse: ridurre spire o punti.")
    return bobine


def elettrico(conf, bobine):
    f = numero(conf, "frequenza_Hz", 0, minimo=0)
    temp = numero(conf, "temperatura_C", 20, minimo=-100)
    rho = RHO20 * (1 + ALFA * (temp - 20))
    rdc, rpelle, rpross, L = matrici(bobine, f, rho)
    R = np.diag(rpelle) + rpross
    Z = R + 2j * math.pi * f * L
    cor, ten, tot, note = risolvi(conf, bobine, Z)
    return dict(f=f, temp=temp, rho=rho, rdc=rdc, R=R, L=L, Z=Z, cor=cor, ten=ten, tot=tot, note=note)


def fasore(z):
    return dict(m=float(abs(z)), f=float(math.degrees(np.angle(z))))


def riassunto(conf, bobine, e):
    f = e["f"]
    delta = math.sqrt(e["rho"] / (math.pi * f * MU0)) if f > 0 else None
    note, righe = list(e["note"]), []
    carico = e["tot"].get("carico", np.zeros(len(bobine)))
    pcar = carico * np.abs(e["cor"]) ** 2
    pot = (e["ten"] * e["cor"].conj()).real
    # calore nel rame: pelle propria + parte di prossimità dovuta a tutte le correnti
    perdite = float((e["cor"].conj() @ e["R"] @ e["cor"]).real)
    for k, b in enumerate(bobine):
        j = abs(e["cor"][k]) / (b.sez * 1e6)
        righe.append(dict(nome=b.nome, lunghezza=b.lunghezza, sezione=b.sez * 1e6, diametro=2e3 * b.a,
                          peso=b.lunghezza * b.sez * 8960, Rdc=float(e["rdc"][k]), Rac=float(e["R"][k, k]),
                          L=float(e["L"][k, k]), I=fasore(e["cor"][k]), V=fasore(e["ten"][k]),
                          P=float(pot[k]), J=float(j),
                          carico=float(carico[k]) or None, Pcarico=float(pcar[k])))
        if j > 10:
            note.append(f"{b.nome}: {j:.0f} A/mm² sono troppi per un uso continuo, il filo si surriscalda.")
        elif j > 5:
            note.append(f"{b.nome}: {j:.1f} A/mm², il filo scalda molto; adatto solo a uso breve o ventilato.")
        if f > 0 and b.lunghezza > C_LUCE / f / 20:
            note.append(f"{b.nome}: a questa frequenza {b.lunghezza:.1f} m di filo non sono più corti rispetto "
                        "alla lunghezza d'onda. Il calcolo ignora capacità e risonanza: valori non affidabili.")
        if f > 0 and e["R"][k, k] > 6 * e["rdc"][k]:
            note.append(f"{b.nome}: l'effetto pelle e di prossimità domina, la resistenza in alternata è "
                        "una stima.")
    acc = []
    for i in range(len(bobine)):
        for j in range(i + 1, len(bobine)):
            acc.append(dict(a=bobine[i].nome, b=bobine[j].nome, M=float(e["L"][i, j]),
                            k=float(e["L"][i, j] / math.sqrt(e["L"][i, i] * e["L"][j, j]))))
    t = e["tot"]
    tot = dict(modo=t["modo"], P=perdite)
    if carico.any():
        # chi alimenta fornisce il calore nel rame più la potenza dei carichi
        tot.update(Pcarico=float(pcar.sum()), Pfornita=float(pcar.sum()) + perdite)
        tot["rendimento"] = tot["Pcarico"] / tot["Pfornita"] if tot["Pfornita"] > 0 else None
        if f == 0:
            note.append("In corrente continua il carico non riceve nulla: serve una frequenza.")
    if "I" in t:
        z = t["Z"]
        tot.update(I=abs(t["I"]), V=abs(t["V"]), R=float(z.real), X=float(z.imag), Z=abs(z),
                   cosfi=float(z.real / abs(z)))
        tot["L"] = float(z.imag / (2 * math.pi * f)) if f > 0 else (
            float(e["L"].sum()) if t["modo"] == "serie" else None)
    energia = 0.5 * float((e["cor"].conj() @ e["L"] @ e["cor"]).real)
    tot["energia"] = energia
    return dict(f=f, temp=e["temp"], delta=delta and delta * 1e3, bobine=righe, accoppiamenti=acc,
                totale=tot, note=list(dict.fromkeys(note)))


def scatola(bobine):
    tutti = np.vstack([b.punti for b in bobine])
    lo, hi = tutti.min(0), tutti.max(0)
    grande = (hi - lo).max()
    return (lo + hi) / 2, (hi - lo) / 2 + 0.55 * grande


def picco(f, cor):
    """Dal valore efficace al valore di picco (in continua coincidono)."""
    return cor * (math.sqrt(2) if f > 0 else 1)


def analizza(conf, punti_griglia=50000):
    """Calcolo completo: risultati più tutto quello che serve alla vista 3D."""
    if isinstance(conf, dict) and conf.get("tipo") == "trasformatore":
        import trasformatore
        return trasformatore.analizza(conf)
    if isinstance(conf, dict) and conf.get("tipo") == "tokamak":
        import tokamak
        return tokamak.analizza(conf, punti_griglia)
    bobine = prepara(conf)
    e = elettrico(conf, bobine)
    ris = riassunto(conf, bobine, e)
    ip = picco(e["f"], e["cor"])
    centro, mezzi = scatola(bobine)
    dim = np.maximum(8, np.round(2 * mezzi * (punti_griglia / np.prod(2 * mezzi)) ** (1 / 3))).astype(int)
    assi = [np.linspace(c - m, c + m, k) for c, m, k in zip(centro, mezzi, dim)]
    zz, yy, xx = np.meshgrid(assi[2], assi[1], assi[0], indexing="ij")
    griglia = np.stack([xx, yy, zz], -1).reshape(-1, 3)
    bg = np.einsum("k,kij->ij", ip, campo(griglia, bobine))
    # modulo massimo nel ciclo: semiasse maggiore dell'ellisse descritta da B
    q = np.sum(np.abs(bg) ** 2, 1)
    massimo = np.sqrt((q + np.abs(np.sum(bg * bg, 1))) / 2)
    scala = float(np.quantile(massimo, 0.998))
    viva = scala > 0
    if not viva:
        scala = 1.0
        ris["note"].append("La corrente è zero: non c'è campo da mostrare.")
    # linee di campo: se le correnti sono in fase basta una serie, altrimenti cambiano nel tempo
    serie, fase0 = [], 0.0
    if viva:
        rif = ip[np.argmax(np.abs(ip))]
        fase0 = float(np.angle(rif))
        rel = ip * np.exp(-1j * fase0)
        if e["f"] == 0 or np.abs(rel.imag).max() < 0.03 * abs(rif):
            p = semi(bobine, rel.real)
            serie = [(-fase0, traccia(p, bobine, rel.real[None], centro, mezzi)[0])]
        else:
            p = semi(bobine, ip)
            p = p[::2] if len(p) > 24 else p
            fasi = math.pi * np.arange(12) / 12
            cor = (ip[None] * np.exp(1j * fasi[:, None])).real
            serie = list(zip(fasi.tolist(), traccia(p, bobine, cor, centro, mezzi, 260)))
    mezzo = np.mean([b.punti.mean(0) if b.d.get("forma") == "punti" else b.pos for b in bobine], 0)
    xc = campo(mezzo[None], bobine)[:, 0]           # punto medio fra i centri delle bobine
    bc = np.einsum("k,ki->i", ip, xc)
    # al centro B descrive un'ellisse: se è quasi un cerchio il campo ruota invece di invertirsi
    ruota = np.cross(bc.real, bc.imag)
    minore = math.sqrt(max(0, np.sum(np.abs(bc) ** 2) - abs(np.sum(bc * bc))) / 2)
    ris["campo"] = dict(
        minore=minore, piano=int(np.argmax(np.abs(ruota))),
        centro=float(math.sqrt((np.sum(np.abs(bc) ** 2) + abs(np.sum(bc * bc))) / 2)),
        massimo=float(massimo.max()) if viva else 0.0)
    if len(bobine) == 2 and viva:
        # coppia di bobine: quanto è uniforme il campo in una sfera attorno al punto medio
        r = 0.3 * min(np.linalg.norm(b.punti - b.punti.mean(0), axis=1).min() for b in bobine)
        i = np.arange(200) + 0.5
        fi, te = np.arccos(1 - 2 * i / 200), math.pi * (1 + math.sqrt(5)) * i
        x = mezzo + r * np.stack([np.cos(te) * np.sin(fi), np.sin(te) * np.sin(fi), np.cos(fi)], 1)
        db = np.einsum("k,kij->ij", ip, campo(x, bobine, np.float64)) - bc
        if np.linalg.norm(bc) > 0.02 * scala:
            ris["campo"].update(raggio_uniforme=float(r),
                                scarto=float(np.linalg.norm(db, axis=1).max() / np.linalg.norm(bc)))
    if len(bobine) == 1 and conf["bobine"][0].get("forma") == "toroide":
        # nel toroide conta il campo dentro l'anello: media lungo la sua linea centrale
        b, a = bobine[0], np.linspace(0, 2 * math.pi, 48, endpoint=False)
        rt = float(b.d["raggio_mm"]) * 1e-3
        x = rt * np.stack([np.cos(a), np.sin(a), 0 * a], 1) @ b.ruota.T + b.pos
        v = np.abs(ip[0]) * campo(x, bobine, np.float64)[0]
        ris["campo"].update(anello=float(np.linalg.norm(v, axis=1).mean()),
                            piano=int(np.argmax(np.abs(b.ruota[:, 2]))))
    return dict(
        ris=ris, conf=conf, centro=centro.tolist(), mezzi=mezzi.tolist(), dim=dim.tolist(), scala=scala,
        fase0=-fase0,
        re=b64(np.column_stack([bg.real / scala, np.zeros(len(bg))]).clip(-6e4, 6e4), "<f2"),
        im=b64(np.column_stack([bg.imag / scala, np.zeros(len(bg))]).clip(-6e4, 6e4), "<f2"),
        fili=[dict(p=b64(b.punti, "<f4"), a=b.a, nome=b.nome, c=b.pos.tolist(), asse=b.ruota[:, 2].tolist(),
                   carico=r["carico"],
                   I=[float(z.real), float(z.imag)]) for b, z, r in zip(bobine, ip, ris["bobine"])],
        linee=[dict(fase=fi, l=[dict(p=b64(l["p"], "<f4"), b=b64(l["b"] / scala, "<f4"), c=l["chiusa"])
                                for l in s]) for fi, s in serie])


# --------------------------------------------------------------------- uscite

def si(v, unita, cifre=4):
    if v is None:
        return "-"
    if v == 0:
        return f"0 {unita}"
    for k, p in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")):
        if abs(v) >= k * 0.99995:
            return f"{v / k:.{cifre}g} {p}{unita}"
    return f"{v:.3g} {unita}"


def testo(r):
    if "extra" in r:
        import trasformatore
        return trasformatore.testo(r)
    t, fuori = r["totale"], []
    fuori.append(f"Frequenza {si(r['f'], 'Hz')}, rame a {r['temp']:g} °C" +
                 (f", profondità di pelle {r['delta']:.3g} mm" if r["delta"] else " (corrente continua)"))
    for b in r["bobine"]:
        fuori += [f"\n{b['nome']}", f"  filo          {b['lunghezza']:.3f} m, {b['sezione']:.4g} mm² "
                  f"(diam. {b['diametro']:.3g} mm), {b['peso'] * 1e3:.4g} g di rame",
                  f"  resistenza    {si(b['Rdc'], 'ohm')} in continua, {si(b['Rac'], 'ohm')} alla frequenza scelta",
                  f"  induttanza    {si(b['L'], 'H')}",
                  f"  corrente      {si(b['I']['m'], 'A')} ({b['I']['f']:.0f}°), {b['J']:.3g} A/mm²",
                  f"  tensione      {si(b['V']['m'], 'V')} ({b['V']['f']:.0f}°)"]
        if b["carico"]:
            fuori.append(f"  carico        {si(b['carico'], 'ohm')}, riceve {si(b['Pcarico'], 'W')}")
    for a in r["accoppiamenti"]:
        fuori.append(f"\nMutua {a['a']} - {a['b']}: {si(a['M'], 'H')}, k = {a['k']:.3f}")
    fuori.append(f"\nCollegamento: {t['modo']}")
    if "I" in t:
        fuori.append(f"  {si(t['V'], 'V')}, {si(t['I'], 'A')}, impedenza {si(t['Z'], 'ohm')}, cos fi {t['cosfi']:.3f}")
    fuori.append(f"  calore nel rame {si(t['P'], 'W')}")
    if t.get("rendimento") is not None:
        fuori.append(f"  potenza fornita {si(t['Pfornita'], 'W')}, al carico {si(t['Pcarico'], 'W')}, "
                     f"rendimento {t['rendimento']:.1%}")
    for nome, v, u in r.get("tokamak", ()):
        fuori.append(f"  {nome}: " + (f"{v:.2%}" if u == "%" else si(v, u) if u not in ("", "°C") else f"{v:.3g} {u}"))
    if "campo" in r:
        c = r["campo"]
        fuori.append(f"\nCampo al centro delle bobine {si(c['centro'], 'T')}" + (" di picco" if r["f"] else ""))
        if c.get("scarto", 1) < 0.05:
            fuori.append(f"Campo uniforme entro {c['scarto']:.2%} fino a {c['raggio_uniforme'] * 1e3:.3g} mm dal centro")
        if "anello" in c:
            fuori.append(f"Campo dentro l'anello {si(c['anello'], 'T')}" + (" di picco" if r["f"] else ""))
    fuori += [f"\nATTENZIONE: {n}" for n in r["note"]]
    return "\n".join(fuori)


def scrivi_csv(conf, nome, n=401):
    """Campo lungo l'asse della prima bobina: con segno in continua, valori di picco in alternata."""
    if conf.get("tipo"):
        raise Errore("Il CSV lungo l'asse è previsto solo per le bobine in aria.")
    bobine = prepara(conf)
    e = elettrico(conf, bobine)
    centro, mezzi = scatola(bobine)
    asse = bobine[0].ruota[:, 2]
    s = np.linspace(-1, 1, n) * float(np.abs(asse) @ mezzi)
    x = centro + s[:, None] * asse
    b = np.einsum("k,kij->ij", picco(e["f"], e["cor"]), campo(x, bobine, np.float64))
    with open(nome, "w", encoding="utf-8") as fh:
        fh.write("posizione_mm,x_mm,y_mm,z_mm,Bx_T,By_T,Bz_T,modulo_T\n")
        for si_, p, v in zip(s, x, b):
            fh.write(",".join(f"{q:.8g}" for q in (si_ * 1e3, *(p * 1e3), *(np.abs(v) if e["f"] > 0 else v.real),
                                                   math.sqrt((np.sum(np.abs(v) ** 2) + abs(np.sum(v * v))) / 2))) + "\n")


def leggi(nome):
    with open(os.path.join(CARTELLA, nome), encoding="utf-8") as fh:
        return fh.read()


def in_script(dati):
    return json.dumps(dati, allow_nan=False).replace("<", "\\u003c")


# Pagina con tutti i modelli: gruppo, esempio, nome, che cosa mostra
MODELLI = [
    ("Bobine singole", "solenoide", "Solenoide", "Campo forte e quasi uniforme dentro, debole fuori."),
    ("Bobine singole", "spirale_piatta", "Spirale piatta", "Il campo esce dalle due facce, come nelle ricariche senza fili."),
    ("Bobine singole", "conica", "Bobina conica", "Il campo è più intenso verso la punta, dove le spire sono strette."),
    ("Bobine singole", "toroide", "Toroide", "Il campo corre in cerchio e resta quasi tutto nell'anello."),
    ("Più bobine", "helmholtz", "Bobine di Helmholtz", "Due bobine nello stesso verso: campo uniforme nel mezzo."),
    ("Più bobine", "bobine_opposte", "Bobine opposte", "Due bobine in verso contrario: al centro il campo si annulla."),
    ("Più bobine", "trifase_campo_rotante", "Campo rotante trifase", "Tre bobine con correnti sfasate di 120°: il campo gira, come in un motore."),
    ("Trasformatori", "trasformatore_in_aria", "Trasformatore in aria", "Due bobine affacciate senza nucleo, secondario aperto."),
    ("Trasformatori", "trasformatore_con_carico", "In aria, con carico", "Lo stesso, con una resistenza sul secondario."),
    ("Trasformatori", "trasformatore_a_lamierini", "A lamierini", "Trasformatore classico: il flusso corre nel nucleo di ferro."),
    ("Fusione", "tokamak", "Mini tokamak", "I magneti che tengono sospeso il plasma: il campo si avvolge a elica."),
]


def calcola_modello(voce):
    gruppo, file, nome, dice = voce
    dati = analizza(json.loads(leggi(os.path.join("esempi", file + ".json"))))
    foto = os.path.join(CARTELLA, "miniature", file + ".jpg")
    if os.path.exists(foto):
        with open(foto, "rb") as fh:
            foto = "data:image/jpeg;base64," + base64.b64encode(fh.read()).decode()
    else:
        foto = None
    z = gzip.compress(json.dumps(dati, allow_nan=False).encode(), 9, mtime=0)
    return dict(id=file.replace("_", "-"), gruppo=gruppo, nome=nome, dice=dice, foto=foto,
                z=base64.b64encode(z).decode()), dati


def pagina_modelli():
    """Tutti gli esempi in una pagina sola: il primo è già aperto, gli altri sono compressi."""
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as gruppo:
        fatti = list(gruppo.map(calcola_modello, MODELLI))
    p = pagina(fatti[0][1], False, [m for m, _ in fatti])
    return p.replace("<title>Campo magnetico delle bobine</title>", "<title>Bobine e trasformatori in 3D</title>\n"
                     '<meta name="claude:search" content="Raccolta di undici modelli 3D animati del campo magnetico: '
                     "solenoide, spirale, bobina conica, toroide, Helmholtz, bobine opposte, campo rotante trifase, "
                     "trasformatori in aria e a lamierini, magneti di un mini tokamak, su un banco di legno con linee di campo colorate. Comprende un "
                     "calcolatore di trasformatori da rete: date tensioni e corrente indica lamierino, spire, sezione "
                     'del filo, riscaldamento e ingombro, e disegna il trasformatore in 3D con le quote.">', 1)


def caratteri():
    righe = []
    for file, nome, peso in (("barlow-latin-400-normal", "Barlow", 400), ("barlow-latin-600-normal", "Barlow", 600),
                             ("barlow-semi-condensed-latin-600-normal", "Barlow Semi Condensed", 600)):
        with open(os.path.join(CARTELLA, "caratteri", file + ".woff2"), "rb") as fh:
            dati = base64.b64encode(fh.read()).decode()
        righe.append(f'@font-face{{font-family:"{nome}";font-weight:{peso};font-display:swap;'
                     f"src:url(data:font/woff2;base64,{dati}) format('woff2')}}")
    return "\n".join(righe)


def pagina(dati, server, modelli=None):
    """Pagina unica, senza bisogno di Internet."""
    esempi = {}
    if server:
        for n in sorted(os.listdir(os.path.join(CARTELLA, "esempi"))):
            if n.endswith(".json"):
                esempi[n[:-5].replace("_", " ")] = json.loads(leggi(os.path.join("esempi", n)))
    p = leggi("vista.html")
    for segno, valore in (("/*DATI*/", in_script(dati)), ("/*ESEMPI*/", in_script(esempi)),
                          ("/*SERVER*/", "true" if server else "false"), ("/*MODELLI*/", in_script(modelli)),
                          ("/*CARATTERI*/", caratteri()), ("/*CALCOLATORE*/", leggi("calcolatore.js")), ("/*THREE*/", leggi("three.min.js"))):
        p = p.replace(segno, valore, 1)
    return p


def servi(conf, porta, apri):
    iniziale = pagina(analizza(conf), True).encode()
    blocco = threading.Lock()

    class Gestore(BaseHTTPRequestHandler):
        def rispondi(self, codice, corpo, tipo):
            self.send_response(codice)
            self.send_header("Content-Type", tipo + "; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            if self.path == "/":
                self.rispondi(200, iniziale, "text/html")
            else:
                self.rispondi(404, b"Non trovato", "text/plain")

        def do_POST(self):
            try:
                # solo JSON: impedisce ad altri siti aperti nel browser di usare il programma
                if self.headers.get("Content-Type", "").split(";")[0] != "application/json":
                    raise Errore("Richiesta non valida.")
                n = int(self.headers.get("Content-Length", 0))
                if n > 3_000_000:
                    raise Errore("Configurazione troppo grande.")
                conf = json.loads(self.rfile.read(n))
                with blocco:
                    dati = analizza(conf)
                if self.path == "/html":
                    return self.rispondi(200, pagina(dati, False).encode(), "text/html")
                self.rispondi(200, json.dumps(dati, allow_nan=False).encode(), "application/json")
            except (Errore, json.JSONDecodeError) as err:
                self.rispondi(400, json.dumps({"errore": str(err)}).encode(), "application/json")
            except Exception as err:   # il programma resta acceso e lo dice
                self.rispondi(500, json.dumps({"errore": f"Errore interno: {err}"}).encode(), "application/json")

        def log_message(self, *a):
            pass

    try:
        s = ThreadingHTTPServer(("127.0.0.1", porta), Gestore)
    except OSError:
        s = ThreadingHTTPServer(("127.0.0.1", 0), Gestore)
    url = f"http://127.0.0.1:{s.server_address[1]}/"
    print(f"Programma aperto su {url}  (Ctrl+C per chiudere)", flush=True)
    if apri:
        webbrowser.open(url)
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        print()


def main():
    p = argparse.ArgumentParser(description="Campo magnetico delle bobine in rame, in 3D.")
    p.add_argument("config", nargs="?", help="file JSON (vedi esempi/)")
    p.add_argument("--html", help="salva la vista 3D in questo file")
    p.add_argument("--animazione", action="store_true", help="con --html: la pagina parte con la ricostruzione animata")
    p.add_argument("--modelli", metavar="FILE", help="salva una pagina con tutti gli esempi")
    p.add_argument("--csv", help="salva il campo lungo l'asse della prima bobina")
    p.add_argument("--testo", action="store_true", help="stampa solo i risultati")
    p.add_argument("--tensione", type=float, help="tensione efficace, V (toglie la corrente dal file)")
    p.add_argument("--corrente", type=float, help="corrente efficace, A (con --tensione: limite)")
    p.add_argument("--frequenza", type=float, help="frequenza, Hz (0 = continua)")
    p.add_argument("--porta", type=int, default=8021)
    p.add_argument("--non-aprire", action="store_true", help="non apre il browser")
    a = p.parse_args()
    try:
        if a.modelli:
            p = pagina_modelli()
            with open(a.modelli, "w", encoding="utf-8") as fh:
                fh.write(p)
            return print(f"Scritto {a.modelli} ({len(p) / 1e6:.1f} MB)")
        with open(a.config or os.path.join(CARTELLA, "esempi", "solenoide.json"), encoding="utf-8") as fh:
            conf = json.load(fh)
        if a.tensione is not None or a.corrente is not None:
            if conf.get("tipo") == "tokamak":
                raise Errore("Per il tokamak le correnti si indicano nel file, bobina per bobina.")
            if conf.get("tipo") == "trasformatore" and a.corrente is not None:
                raise Errore("Per il trasformatore si indica solo la tensione: la corrente la decide il carico.")
            if conf.get("collegamento") == "indipendenti":
                raise Errore("Con bobine indipendenti tensione e corrente si indicano nel file.")
            conf["tensione_V"], conf["corrente_A"] = a.tensione, a.corrente
        if a.frequenza is not None:
            conf["frequenza_Hz"] = a.frequenza
        if not (a.html or a.csv or a.testo):
            return servi(conf, a.porta, not a.non_aprire)
        if a.csv:
            scrivi_csv(conf, a.csv)
            print("Scritto", a.csv)
        if a.html:
            d = analizza(conf)
            d["avvio"] = a.animazione
            with open(a.html, "w", encoding="utf-8") as fh:
                fh.write(pagina(d, False))
            print(testo(d["ris"]) + f"\n\nScritto {a.html}")
        elif a.testo and conf.get("tipo") == "trasformatore":
            import trasformatore
            print(testo(trasformatore.analizza(conf, solo_testo=True)["ris"]))
        elif a.testo and conf.get("tipo") == "tokamak":
            import tokamak
            print(testo(tokamak.analizza(conf, solo_testo=True)["ris"]))
        elif a.testo:
            b = prepara(conf)
            print(testo(riassunto(conf, b, elettrico(conf, b))))
    except (Errore, OSError, json.JSONDecodeError) as err:
        sys.exit(f"Errore: {err}")


if __name__ == "__main__":
    main()
