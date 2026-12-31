"""Lettura delle targhe da un'immagine, e conferma su piu' immagini."""

import re
from collections import defaultdict, deque
from dataclasses import dataclass

import cv2

from archivio import normalizza, un_errore

COLORI = {"autorizzata": (60, 160, 40), "bloccata": (40, 40, 210),
          "scaduta": (0, 140, 240), "sconosciuta": (130, 130, 130)}

# Scambi tipici tra lettere e cifre. Le targhe italiane (AB123CD) non usano I, O, Q, U.
IN_CIFRA = str.maketrans("OQDIZSGB", "00012568")
IN_LETTERA = str.maketrans("08526", "DBSZG")


def correggi_italiana(targa):
    """Corregge lettere e cifre scambiate, solo se il risultato e' una targa italiana valida."""
    if len(targa) != 7:
        return targa
    c = (targa[:2].translate(IN_LETTERA) + targa[2:5].translate(IN_CIFRA)
         + targa[5:].translate(IN_LETTERA))
    return c if re.fullmatch(r"[A-HJ-NPR-TV-Z]{2}\d{3}[A-HJ-NPR-TV-Z]{2}", c) else targa


@dataclass
class Lettura:
    targa: str
    confidenza: float  # del carattere piu' incerto
    riquadro: tuple    # x1, y1, x2, y2
    paese: str = ""


class Riconoscitore:
    def __init__(self):
        # Alla prima esecuzione scarica i modelli (circa 11 MB), poi funziona senza Internet.
        from fast_alpr import ALPR
        self._alpr = ALPR(detector_model="yolo-v9-t-384-license-plate-end2end",
                          ocr_model="cct-xs-v2-global-model")

    def leggi(self, immagine):
        letture = []
        for r in self._alpr.predict(immagine):
            if r.ocr is None:
                continue
            targa = normalizza(r.ocr.text)
            if len(targa) < 4:
                continue
            c = r.ocr.confidence
            if not isinstance(c, (int, float)):
                c = min(c[:len(r.ocr.text)])
            paese = r.ocr.region or ""
            if paese in ("", "Italy"):
                targa = correggi_italiana(targa)
            b = r.detection.bounding_box
            letture.append(Lettura(targa, float(c), (b.x1, b.y1, b.x2, b.y2), paese))
        return letture


def disegna(immagine, letture, esiti):
    """Copia dell'immagine con un riquadro colorato secondo l'esito."""
    img = immagine.copy()
    s = max(0.6, img.shape[1] / 1200)
    for l in letture:
        x1, y1, x2, y2 = map(int, l.riquadro)
        colore = COLORI[esiti[l.targa]]
        cv2.rectangle(img, (x1, y1), (x2, y2), colore, max(2, round(2 * s)))
        (w, h), _ = cv2.getTextSize(l.targa, cv2.FONT_HERSHEY_SIMPLEX, s, 2)
        y = y1 - 8 if y1 > h + 16 else y2 + h + 8
        cv2.rectangle(img, (x1, y - h - 6), (x1 + w + 8, y + 6), colore, -1)
        cv2.putText(img, l.targa, (x1 + 4, y), cv2.FONT_HERSHEY_SIMPLEX, s, (255, 255, 255), 2)
    return img


class Conferma:
    """Accetta una targa solo dopo piu' letture uguali e ravvicinate, e una volta per passaggio."""

    def __init__(self, richieste=3, finestra=3.0, pausa=60.0):
        self.richieste, self.finestra, self.pausa = richieste, finestra, pausa
        self._letture = defaultdict(deque)
        self._viste = {}

    def aggiungi(self, targa, adesso, in_archivio=False):
        self._viste = {t: q for t, q in self._viste.items() if adesso - q < self.pausa}
        for t in list(self._letture):
            coda = self._letture[t]
            while coda and adesso - coda[0] > self.finestra:
                coda.popleft()
            if not coda:
                del self._letture[t]

        if targa in self._viste:
            self._viste[targa] = adesso  # e' ancora li' davanti
            return False
        # Una targa ignota quasi uguale a una appena vista e' un errore di lettura.
        if not in_archivio and any(un_errore(targa, t) for t in self._viste):
            return False
        coda = self._letture[targa]
        coda.append(adesso)
        if len(coda) < self.richieste:
            return False
        del self._letture[targa]
        self._viste[targa] = adesso
        return True
