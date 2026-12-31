"""Lettura continua della telecamera, registrazione dei passaggi e avvisi MQTT."""

import json
import logging
import os
import threading
import time
from datetime import datetime

os.environ.setdefault("OPENCV_FFMPEG_CAPTURE_OPTIONS", "rtsp_transport;tcp")
import cv2  # noqa: E402  (dopo la variabile d'ambiente)

from riconoscitore import Conferma, disegna  # noqa: E402

log = logging.getLogger("targhe")


class Avvisi:
    """Pubblica i passaggi in JSON su MQTT. Senza broker configurato non fa nulla."""

    def __init__(self, broker, porta=1883, utente="", password="", topic="targhe/passaggio"):
        self.topic, self.client = topic, None
        if not broker:
            return
        import paho.mqtt.client as mqtt
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        if utente:
            self.client.username_pw_set(utente, password)
        self.client.connect_async(broker, porta, 60)
        self.client.loop_start()  # si ricollega da solo

    def invia(self, passaggio):
        if not self.client:
            return
        # Niente coda se il broker e' spento: un "autorizzata" consegnato in ritardo
        # potrebbe aprire un cancello quando davanti non c'e' piu' nessuno.
        if not self.client.is_connected():
            log.warning("Broker MQTT non collegato: avviso non inviato")
            return
        self.client.publish(self.topic, json.dumps(passaggio, ensure_ascii=False))


class Telecamera(threading.Thread):
    """Tiene solo l'ultima immagine, cosi' l'analisi non accumula ritardo."""

    def __init__(self, sorgente):
        super().__init__(daemon=True)
        self.sorgente = int(sorgente) if sorgente.isdigit() else sorgente
        self.e_file = isinstance(self.sorgente, str) and os.path.isfile(self.sorgente)
        self.stato = "collegamento in corso"
        self.collegata_da = None  # istante della prima immagine dopo ogni collegamento
        self._cond = threading.Condition()
        self._img, self._n = None, 0

    def run(self):
        attesa = 2
        while True:
            cap = cv2.VideoCapture(self.sorgente)
            passo = 1 / (cap.get(cv2.CAP_PROP_FPS) or 25) if self.e_file else 0
            self.collegata_da = None
            while cap.isOpened():
                ok, img = cap.read()
                if not ok:
                    break
                self.stato, attesa = "collegata", 2
                if self.collegata_da is None:
                    self.collegata_da = time.monotonic()
                with self._cond:
                    self._img, self._n = img, self._n + 1
                    self._cond.notify_all()
                time.sleep(passo)
            cap.release()
            if self.e_file and self._n:
                self.stato = "video terminato"
                return
            self.stato = "non collegata, nuovo tentativo tra poco"
            # Non scrivere l'indirizzo: contiene la password.
            log.warning("Telecamera non raggiungibile, riprovo tra %d s", attesa)
            time.sleep(attesa)
            attesa = min(attesa * 2, 60)

    def prossima(self, dopo, timeout=1.0):
        with self._cond:
            self._cond.wait_for(lambda: self._n > dopo, timeout)
            return self._n, self._img


# Dopo l'avvio o un ricollegamento un'auto gia' ferma sembra appena arrivata:
# in questi secondi i passaggi si registrano ma il cancello non si apre.
ATTESA_APERTURA = 15


class Sorveglianza(threading.Thread):
    def __init__(self, telecamera, riconoscitore, archivio, avvisi, confidenza=0.7,
                 al_secondo=5, richieste=3, finestra=3, pausa=60, cancello=None):
        super().__init__(daemon=True)
        self.telecamera, self.riconoscitore = telecamera, riconoscitore
        self.archivio, self.avvisi = archivio, avvisi
        self.confidenza, self.passo = confidenza, 1 / al_secondo
        self.conferma = Conferma(richieste, finestra, pausa)
        self.cancello = cancello
        self.ultima = None

    def _apertura(self, esito, adesso):
        """Apre solo alle targhe autorizzate. Restituisce cosa e' successo."""
        if not self.cancello or not self.cancello.automatico or esito != "autorizzata":
            return ""
        if self.telecamera.e_file:
            return "non inviato: video di prova"
        da = self.telecamera.collegata_da
        if da is None or adesso - da < ATTESA_APERTURA:
            return "non inviato: telecamera appena collegata"
        return self.cancello.apri()

    def analizza(self, img, adesso):
        letture = [l for l in self.riconoscitore.leggi(img) if l.confidenza >= self.confidenza]
        controlli = {l.targa: self.archivio.controlla(l.targa) for l in letture}
        annotata = disegna(img, letture, {t: c["esito"] for t, c in controlli.items()})
        self.ultima = annotata
        nuovi = []
        for l in letture:
            c = controlli[l.targa]
            if not self.conferma.aggiungi(l.targa, adesso, c["esito"] != "sconosciuta"):
                continue
            ora = datetime.now()
            apertura = self._apertura(c["esito"], adesso)
            nome = f"{ora:%Y-%m-%dT%H-%M-%S}_{l.targa}.jpg"
            if not cv2.imwrite(str(self.archivio.foto / nome), annotata):
                nome = ""
            p = self.archivio.registra(c, l.confidenza, nome, ora, apertura)
            log.info("Passaggio: %s %s", p["targa"], p["esito"])
            self.avvisi.invia(p)
            nuovi.append(p)
        return nuovi

    def run(self):
        n = 0
        while True:
            inizio = time.monotonic()
            nuovo, img = self.telecamera.prossima(n)
            if nuovo == n:
                continue
            n = nuovo
            try:
                self.analizza(img, inizio)
            except Exception:
                log.exception("Errore durante l'analisi, continuo")
            time.sleep(max(0, self.passo - (time.monotonic() - inizio)))
