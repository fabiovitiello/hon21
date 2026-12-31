"""Prove senza telecamera ne' modelli: python -m pytest"""

import io
import json
import os
from datetime import date, datetime, timedelta

import numpy as np
import pytest

from app import crea_app
from archivio import Archivio, un_errore
from cancello import Cancello
from riconoscitore import Conferma, Lettura, correggi_italiana
from sorveglianza import Avvisi, Sorveglianza


@pytest.fixture
def arch(tmp_path):
    return Archivio(tmp_path)


class Finto:
    def __init__(self, targa="AB123CD", confidenza=0.95):
        self.l = Lettura(targa, confidenza, (10, 40, 90, 60))

    def leggi(self, _):
        return [self.l]


class Spia:
    def __init__(self):
        self.inviati = []

    def invia(self, p):
        self.inviati.append(json.loads(json.dumps(p)))


def test_controllo(arch):
    arch.salva("ab 123-cd", "Rossi", scadenza="2030-05-10")
    arch.salva("ZZ999ZZ", stato="bloccata")
    assert arch.controlla("AB123CD", date(2030, 5, 10))["esito"] == "autorizzata"
    assert arch.controlla("AB123CD", date(2030, 5, 11))["esito"] == "scaduta"
    assert arch.controlla("ZZ999ZZ")["esito"] == "bloccata"


def test_targa_simile_non_autorizza(arch):
    arch.salva("AB123CD")
    r = arch.controlla("AB128CD")
    assert (r["esito"], r["simile_a"]) == ("sconosciuta", "AB123CD")


@pytest.mark.parametrize("a,b,atteso", [
    ("AB123CD", "AB123CD", False), ("AB123CD", "AB12CD", True),
    ("AB123CD", "XAB123CD", True), ("AB123CD", "AB132CD", False)])
def test_un_errore(a, b, atteso):
    assert un_errore(a, b) is atteso


@pytest.mark.parametrize("letta,attesa", [
    ("AB1Z3CD", "AB123CD"), ("A8123CD", "AB123CD"), ("ABO23C0", "AB023CD"),
    ("5AU5341", "5AU5341"), ("AB123", "AB123")])
def test_correzione_italiana(letta, attesa):
    assert correggi_italiana(letta) == attesa


@pytest.mark.parametrize("dati", [dict(targa="A1"), dict(targa="AB123CD", stato="boh"),
                                  dict(targa="AB123CD", scadenza="10/05/2030")])
def test_dati_rifiutati(arch, dati):
    with pytest.raises(ValueError):
        arch.salva(**dati)


def test_csv(arch, tmp_path):
    arch.salva("AB123CD", "Niccolò; figlio", "nota \"x\"")
    altro = Archivio(tmp_path / "b")
    assert altro.importa("\ufeff" + arch.esporta()) == 1
    assert altro.elenco() == arch.elenco()
    assert altro.importa("Targa,Nome\nEF456GH,Bianchi\n") == 1
    with pytest.raises(ValueError, match="Riga 3"):
        altro.importa("targa\nGG111GG\nX\n")
    assert altro.controlla("GG111GG")["esito"] == "sconosciuta"  # tutto o niente


def test_conferma():
    c = Conferma(3, 3, 60)
    assert [c.aggiungi("AB123CD", t) for t in (0, 1, 2)] == [False, False, True]
    assert not any(c.aggiungi("AB123CD", t) for t in range(3, 120))   # ferma davanti
    assert not any(c.aggiungi("AB128CD", t) for t in (120, 121, 122))  # lettura sbagliata
    assert [c.aggiungi("AB128CD", t, True) for t in (123, 124, 125)][-1]  # ma esiste davvero
    assert [c.aggiungi("AB123CD", t) for t in (300, 301, 302)][-1]    # e' tornata
    assert not any(c.aggiungi("ZZ999ZZ", t) for t in (400, 404, 408))  # troppo distanziate


def test_passaggio_completo(arch):
    arch.salva("AB123CD", "Rossi")
    spia = Spia()
    s = Sorveglianza(None, Finto(), arch, spia)
    img = np.zeros((120, 200, 3), np.uint8)
    for t in range(6):
        s.analizza(img, t * 0.2)
    assert len(spia.inviati) == len(arch.passaggi()) == 1
    assert spia.inviati[0]["esito"] == "autorizzata"
    assert (arch.foto / spia.inviati[0]["immagine"]).is_file()
    basso = Sorveglianza(None, Finto("EF456GH", 0.4), arch, spia)
    for t in range(6):
        basso.analizza(img, t * 0.2)
    assert len(spia.inviati) == 1


def test_mqtt_scollegato_non_accoda():
    a = Avvisi("")
    a.invia({})

    class Client:
        def is_connected(self): return False
        def publish(self, *_): raise AssertionError("non deve pubblicare")
    a.client = Client()
    a.invia({"targa": "AB123CD"})


def test_pulizia(arch):
    c = arch.controlla("AB123CD")
    vecchio = datetime.now() - timedelta(days=4)
    f = arch.foto / "v.jpg"
    f.write_bytes(b"x")
    os.utime(f, (vecchio.timestamp(),) * 2)
    arch.registra(c, 0.9, "v.jpg", vecchio)
    arch.registra(c, 0.9)
    arch.pulisci(3)
    assert len(arch.passaggi()) == 1 and not f.exists()


def test_web(arch):
    w = crea_app(arch, Finto()).test_client()
    assert w.get("/").status_code == 200
    assert w.post("/api/targhe", json={"targa": "ab123cd", "nome": "Rossi"}).json == {"targa": "AB123CD"}
    assert w.post("/api/targhe", json={"targa": "x"}).status_code == 400
    assert w.post("/api/targhe", json={"targa": "EF456GH"},
                  headers={"Origin": "http://altro.example"}).status_code == 403
    import cv2
    png = cv2.imencode(".png", np.zeros((120, 200, 3), np.uint8))[1].tobytes()
    r = w.post("/api/prova", data={"file": (io.BytesIO(png), "a.png")})
    assert r.json["letture"][0]["esito"] == "autorizzata"
    assert w.post("/api/prova", data={"file": (io.BytesIO(b"no"), "a.png")}).status_code == 400
    assert arch.passaggi() == []
    assert w.get("/foto/..%2Ftarghe.db").status_code == 404
    assert w.delete("/api/targhe/AB123CD").status_code == 204 and arch.elenco() == []


def test_password(arch):
    w = crea_app(arch, Finto(), password="segreta").test_client()
    assert w.get("/api/targhe").status_code == 401
    assert w.get("/api/targhe", auth=("admin", "sbagliata")).status_code == 401
    assert w.get("/api/targhe", auth=("admin", "segreta")).status_code == 200


# --- cancello ---------------------------------------------------------------

class Camera:
    def __init__(self, da=0, e_file=False):
        self.collegata_da, self.e_file = da, e_file


@pytest.fixture
def rele():
    """Relè finto con password digest SHA-256, come gli Shelly Gen2."""
    import threading
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            auth = self.headers.get("Authorization", "")
            if self.server.codice == 200 and 'username="admin"' not in auth:
                self.send_response(401)
                self.send_header("WWW-Authenticate",
                                 'Digest qop="auth", realm="shelly", nonce="1", algorithm=SHA-256')
            else:
                self.server.impulsi.append(self.path)
                self.send_response(self.server.codice)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *_): pass

    s = HTTPServer(("127.0.0.1", 0), H)
    s.impulsi, s.codice = [], 200
    s.url = f"http://127.0.0.1:{s.server_port}/rpc/Switch.Set?id=0&on=true&toggle_after=1"
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s
    s.shutdown()
    s.server_close()


def passa(arch, cancello, camera=None, da=100):
    s = Sorveglianza(camera or Camera(), Finto(), arch, Spia(), cancello=cancello)
    for t in range(6):
        s.analizza(np.zeros((120, 200, 3), np.uint8), da + t * 0.2)
    return arch.passaggi()[0]["apertura"]


def test_apre_una_volta_agli_autorizzati(arch, rele):
    arch.salva("AB123CD")
    assert passa(arch, Cancello(rele.url, "admin", "x")) == "comando inviato"
    assert rele.impulsi == ["/rpc/Switch.Set?id=0&on=true&toggle_after=1"]


@pytest.mark.parametrize("dati", [None, dict(targa="AB123CD", stato="bloccata"),
                                  dict(targa="AB123CD", scadenza="2020-01-01"),
                                  dict(targa="AB128CD")])
def test_non_apre_agli_altri(arch, rele, dati):
    if dati:
        arch.salva(**dati)
    assert passa(arch, Cancello(rele.url, "admin", "x")) == ""
    assert rele.impulsi == []


def test_non_apre_se_non_deve(arch, rele):
    arch.salva("AB123CD")
    c = Cancello(rele.url, "admin", "x")
    assert "video di prova" in passa(arch, c, Camera(e_file=True))
    assert "appena collegata" in passa(arch, c, Camera(da=95))
    assert "appena collegata" in passa(arch, c, Camera(da=None))
    assert passa(arch, Cancello(rele.url, "admin", "x", automatico=False)) == ""
    assert rele.impulsi == []


def test_errori_rele(rele):
    c = Cancello(rele.url, "admin", "x", intervallo=30)
    rele.codice = 500
    assert c.apri() == "errore: il relè risponde 500"
    assert "appena dato" in c.apri() and len(rele.impulsi) == 1  # nessun secondo impulso
    assert Cancello("http://127.0.0.1:1/").apri() == "errore: il relè non risponde"
    with pytest.raises(ValueError):
        Cancello("192.168.1.60")


def test_pulsante_cancello(arch, rele):
    assert crea_app(arch, Finto()).test_client().post("/api/cancello").status_code == 404
    w = crea_app(arch, Finto(), password="p", cancello=Cancello(rele.url, "admin", "x")).test_client()
    assert w.post("/api/cancello").status_code == 401
    assert w.post("/api/cancello", auth=("admin", "p"),
                  headers={"Origin": "http://altro.example"}).status_code == 403
    assert w.get("/api/cancello", auth=("admin", "p")).status_code == 405
    assert rele.impulsi == []
    assert w.post("/api/cancello", auth=("admin", "p")).status_code == 200
    assert w.post("/api/cancello", auth=("admin", "p")).status_code == 502
    assert len(rele.impulsi) == 1


def test_archivio_vecchio(tmp_path):
    import sqlite3
    db = sqlite3.connect(tmp_path / "targhe.db")
    db.execute("CREATE TABLE passaggi (id INTEGER PRIMARY KEY, momento TEXT, targa TEXT, esito TEXT,"
               " nome TEXT, simile_a TEXT, confidenza REAL, immagine TEXT)")
    db.execute("INSERT INTO passaggi VALUES (1,'2026-12-31T10:00:00','AB123CD','autorizzata','','',1,'')")
    db.commit()
    db.close()
    a = Archivio(tmp_path)
    a.registra(a.controlla("EF456GH"), 0.9, apertura="comando inviato")
    assert [p["apertura"] for p in a.passaggi()] == ["comando inviato", ""]
