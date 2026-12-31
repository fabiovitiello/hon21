"""Riconoscimento targhe con archivio proprio. Avvio: python app.py"""

import base64
import configparser
import hmac
import logging
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

import cv2
import numpy as np
from flask import (Flask, Response, abort, jsonify, render_template, request,
                   send_from_directory)

from archivio import Archivio
from cancello import INVIATO, Cancello
from riconoscitore import Riconoscitore, disegna
from sorveglianza import Avvisi, Sorveglianza, Telecamera

QUI = Path(__file__).resolve().parent


def crea_app(archivio, riconoscitore, sorveglianza=None, utente="admin", password="",
             giorni=3, cancello=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

    @app.before_request
    def protezione():
        if password:
            a = request.authorization
            if not (a and a.type == "basic"
                    and hmac.compare_digest((a.username or "").encode(), utente.encode())
                    and hmac.compare_digest((a.password or "").encode(), password.encode())):
                return Response("Accesso riservato", 401,
                                {"WWW-Authenticate": 'Basic realm="Targhe"'})
        # Un altro sito aperto nel browser non deve poter modificare l'archivio.
        if request.method != "GET":
            origine = request.headers.get("Origin")
            if origine and urlsplit(origine).netloc != request.host:
                abort(403)

    @app.after_request
    def intestazioni(r):
        r.headers["Cache-Control"] = "no-store"
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["X-Frame-Options"] = "DENY"
        return r

    @app.errorhandler(ValueError)
    def dato_errato(e):
        return jsonify(errore=str(e)), 400

    @app.errorhandler(413)
    def troppo_grande(_):
        return jsonify(errore="File troppo grande (massimo 20 MB)"), 413

    @app.get("/")
    def pagina():
        return render_template("index.html", giorni=giorni)

    @app.get("/api/stato")
    def stato():
        return jsonify(telecamera=sorveglianza.telecamera.stato if sorveglianza else None,
                       cancello=cancello is not None)

    @app.post("/api/cancello")
    def apri():
        if not cancello:
            abort(404)
        esito = cancello.apri()
        if esito != INVIATO:
            return jsonify(errore="Cancello, " + esito), 502
        return jsonify(esito=esito)

    @app.get("/api/fotogramma.jpg")
    def fotogramma():
        img = sorveglianza.ultima if sorveglianza else None
        if img is None:
            return "", 204
        return Response(cv2.imencode(".jpg", img)[1].tobytes(), mimetype="image/jpeg")

    @app.get("/api/targhe")
    def targhe():
        return jsonify(archivio.elenco())

    @app.post("/api/targhe")
    def salva():
        d = request.get_json()
        if not isinstance(d, dict):
            raise ValueError("Dati non validi")
        return jsonify(targa=archivio.salva(
            **{c: str(d.get(c) or "") for c in Archivio.COLONNE}))

    @app.delete("/api/targhe/<targa>")
    def elimina(targa):
        archivio.elimina(targa)
        return "", 204

    @app.get("/api/targhe.csv")
    def esporta():
        # Il BOM iniziale fa leggere bene gli accenti a Excel.
        return Response("\ufeff" + archivio.esporta(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=targhe.csv"})

    @app.post("/api/importa")
    def importa():
        dati = _file()
        try:
            testo = dati.decode("utf-8")
        except UnicodeDecodeError:
            testo = dati.decode("cp1252", errors="replace")  # CSV salvato da Excel
        return jsonify(importate=archivio.importa(testo))

    @app.get("/api/passaggi")
    def passaggi():
        return jsonify(archivio.passaggi(request.args.get("cerca", "")))

    @app.get("/foto/<nome>")
    def foto(nome):
        return send_from_directory(archivio.foto.resolve(), nome)

    @app.post("/api/prova")
    def prova():
        """Legge una foto caricata. Non la conserva e non registra passaggi."""
        dati = _file()
        img = cv2.imdecode(np.frombuffer(dati, np.uint8), cv2.IMREAD_COLOR) if dati else None
        if img is None:
            raise ValueError("Immagine non leggibile: usare JPG o PNG")
        letture = riconoscitore.leggi(img)
        controlli = [archivio.controlla(l.targa) for l in letture]
        annotata = disegna(img, letture, {c["targa"]: c["esito"] for c in controlli})
        lato = max(annotata.shape[:2])
        if lato > 1280:
            annotata = cv2.resize(annotata, None, fx=1280 / lato, fy=1280 / lato,
                                  interpolation=cv2.INTER_AREA)
        jpg = base64.b64encode(cv2.imencode(".jpg", annotata)[1]).decode()
        return jsonify(immagine="data:image/jpeg;base64," + jpg, letture=[
            {**c, "confidenza": round(l.confidenza, 2), "paese": l.paese}
            for c, l in zip(controlli, letture)])

    def _file():
        if "file" not in request.files:
            raise ValueError("Nessun file ricevuto")
        return request.files["file"].read()

    return app


def pulizia_periodica(archivio, giorni):
    while True:
        try:
            archivio.pulisci(giorni)
        except Exception:
            logging.exception("Pulizia non riuscita")
        time.sleep(3600)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.BOOLEAN_STATES = {**cfg.BOOLEAN_STATES, "si": True, "sì": True}
    cfg.read([QUI / "config.esempio.ini", QUI / "config.ini"], encoding="utf-8")
    web, ric, mq = cfg["web"], cfg["riconoscimento"], cfg["mqtt"]

    if web["indirizzo"] not in ("127.0.0.1", "localhost") and not web["password"]:
        sys.exit("Per aprire l'app alla rete serve una password: compilare [web] password in config.ini")

    can = cfg["cancello"]
    cancello = None
    if can["url"]:
        if not web["password"]:
            sys.exit("Per comandare il cancello serve una password: compilare [web] password in config.ini")
        cancello = Cancello(can["url"], can["utente"], can["password"],
                            can.getboolean("automatico"), can.getfloat("intervallo_minimo"))

    archivio = Archivio(QUI / cfg["archivio"]["cartella"])
    giorni = cfg["archivio"].getint("giorni_conservazione")
    threading.Thread(target=pulizia_periodica, args=(archivio, giorni), daemon=True).start()

    print("Carico i modelli (la prima volta vengono scaricati)...")
    riconoscitore = Riconoscitore()

    sorveglianza = None
    if cfg["telecamera"]["sorgente"]:
        telecamera = Telecamera(cfg["telecamera"]["sorgente"])
        sorveglianza = Sorveglianza(
            telecamera, riconoscitore, archivio,
            Avvisi(mq["broker"], mq.getint("porta"), mq["utente"], mq["password"], mq["topic"]),
            ric.getfloat("confidenza_minima"), cfg["telecamera"].getfloat("analisi_al_secondo"),
            ric.getint("letture_richieste"), ric.getfloat("finestra_secondi"),
            ric.getfloat("pausa_secondi"), cancello)
        telecamera.start()
        sorveglianza.start()

    from waitress import serve
    print(f"Pronto: aprire http://localhost:{web['porta']}  (Ctrl+C per uscire)")
    serve(crea_app(archivio, riconoscitore, sorveglianza, web["utente"], web["password"], giorni,
                   cancello),
          host=web["indirizzo"], port=web.getint("porta"), threads=8)


if __name__ == "__main__":
    main()
