"""Apertura del cancello con un relè di rete comandato via HTTP (Shelly, Tasmota...)."""

import logging
import threading
import time

import requests
from requests.auth import HTTPBasicAuth, HTTPDigestAuth

log = logging.getLogger("targhe")

INVIATO = "comando inviato"


class Cancello:
    """Invia un impulso al relè. La durata la conta il relè, non questo programma:
    se il computer si blocca il contatto si riapre lo stesso."""

    def __init__(self, url, utente="", password="", automatico=True, intervallo=30):
        if not url.startswith(("http://", "https://")):
            raise ValueError("[cancello] url deve iniziare con http://")
        self.url, self.utente, self.password = url, utente, password
        self.automatico, self.intervallo = automatico, intervallo
        self._blocco = threading.Lock()
        self._ultimo = None

    def _chiama(self):
        with requests.Session() as s:
            s.trust_env = False  # il relè e' in casa: niente proxy
            opzioni = dict(timeout=3, allow_redirects=False)
            r = s.get(self.url, **opzioni)
            if r.status_code == 401 and self.utente:
                # Con 401 il relè non ha eseguito nulla: si puo' ripetere con la password.
                digest = "digest" in r.headers.get("WWW-Authenticate", "").lower()
                auth = (HTTPDigestAuth if digest else HTTPBasicAuth)(self.utente, self.password)
                r = s.get(self.url, auth=auth, **opzioni)
            return r.status_code

    def apri(self):
        """Un solo tentativo: se la risposta si perde l'impulso puo' essere partito, e
        ripeterlo potrebbe fermare o richiudere il cancello."""
        with self._blocco:
            adesso = time.monotonic()
            if self._ultimo is not None and adesso - self._ultimo < self.intervallo:
                return "non inviato: comando appena dato"
            self._ultimo = adesso
            try:
                codice = self._chiama()
            except requests.RequestException as e:
                # Solo il tipo di errore: il testo contiene l'indirizzo, forse con la password.
                log.warning("Relè del cancello: %s", type(e).__name__)
                esito = "errore: il relè non risponde"
            else:
                esito = INVIATO if codice == 200 else f"errore: il relè risponde {codice}"
            log.info("Cancello: %s", esito)
            return esito
