"""Archivio delle targhe e registro dei passaggi (SQLite)."""

import csv
import io
import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path

STATI = ("autorizzata", "bloccata")

SCHEMA = """
CREATE TABLE IF NOT EXISTS targhe (
    targa     TEXT PRIMARY KEY,
    nome      TEXT NOT NULL DEFAULT '',
    note      TEXT NOT NULL DEFAULT '',
    stato     TEXT NOT NULL DEFAULT 'autorizzata',
    scadenza  TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS passaggi (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    momento    TEXT NOT NULL,
    targa      TEXT NOT NULL,
    esito      TEXT NOT NULL,
    nome       TEXT NOT NULL,
    simile_a   TEXT NOT NULL,
    confidenza REAL NOT NULL,
    immagine   TEXT NOT NULL,
    apertura   TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS passaggi_momento ON passaggi (momento);
"""


def normalizza(testo):
    """'ab 123-cd' -> 'AB123CD'."""
    return re.sub(r"[^A-Z0-9]", "", (testo or "").upper())


def un_errore(a, b):
    """Vero se le targhe differiscono di un solo carattere (cambiato, perso o aggiunto)."""
    if a == b:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1:
        return False
    corta, lunga = sorted((a, b), key=len)
    return any(lunga[:i] + lunga[i + 1:] == corta for i in range(len(lunga)))


class Archivio:
    def __init__(self, cartella):
        self.cartella = Path(cartella)
        self.foto = self.cartella / "foto"
        self.foto.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.executescript(SCHEMA)
            # Archivi creati prima dell'apertura del cancello.
            if "apertura" not in [r["name"] for r in db.execute("PRAGMA table_info(passaggi)")]:
                db.execute("ALTER TABLE passaggi ADD COLUMN apertura TEXT NOT NULL DEFAULT ''")

    @contextmanager
    def _db(self):
        db = sqlite3.connect(self.cartella / "targhe.db", timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    # --- targhe -------------------------------------------------------------

    def salva(self, targa, nome="", note="", stato="autorizzata", scadenza="", db=None):
        targa = normalizza(targa)
        stato = (stato or "autorizzata").strip().lower()
        scadenza = (scadenza or "").strip()
        if not 4 <= len(targa) <= 10:
            raise ValueError("La targa deve avere da 4 a 10 lettere o cifre")
        if stato not in STATI:
            raise ValueError(f"Stato non valido: {stato}")
        if scadenza:
            try:
                scadenza = datetime.strptime(scadenza, "%Y-%m-%d").date().isoformat()
            except ValueError:
                raise ValueError("La scadenza va scritta come AAAA-MM-GG") from None
        riga = (targa, (nome or "").strip(), (note or "").strip(), stato, scadenza)
        sql = "INSERT OR REPLACE INTO targhe VALUES (?, ?, ?, ?, ?)"
        if db:
            db.execute(sql, riga)
        else:
            with self._db() as db:
                db.execute(sql, riga)
        return targa

    def elimina(self, targa):
        with self._db() as db:
            db.execute("DELETE FROM targhe WHERE targa = ?", (normalizza(targa),))

    def elenco(self):
        with self._db() as db:
            return [dict(r) for r in db.execute("SELECT * FROM targhe ORDER BY targa")]

    def controlla(self, targa, oggi=None):
        """Cerca la targa. Solo la corrispondenza esatta puo' autorizzare;
        una targa quasi uguale viene soltanto segnalata in 'simile_a'."""
        targa = normalizza(targa)
        oggi = (oggi or date.today()).isoformat()
        elenco = self.elenco()
        for r in elenco:
            if r["targa"] == targa:
                esito = r["stato"]
                if esito == "autorizzata" and r["scadenza"] and r["scadenza"] < oggi:
                    esito = "scaduta"
                return {"targa": targa, "esito": esito, "nome": r["nome"], "simile_a": ""}
        simili = [r["targa"] for r in elenco if un_errore(r["targa"], targa)]
        return {"targa": targa, "esito": "sconosciuta", "nome": "",
                "simile_a": ", ".join(simili)}

    # --- CSV ----------------------------------------------------------------

    COLONNE = ("targa", "nome", "note", "stato", "scadenza")

    def esporta(self):
        testo = io.StringIO(newline="")
        w = csv.DictWriter(testo, self.COLONNE, delimiter=";")
        w.writeheader()
        w.writerows(self.elenco())
        return testo.getvalue()

    def importa(self, testo):
        """Importa un CSV (separatore ; o ,). Tutto o niente: un errore annulla tutto."""
        testo = testo.lstrip("\ufeff")
        prima = testo.split("\n", 1)[0]
        lettore = csv.DictReader(io.StringIO(testo, newline=""),
                                 delimiter=";" if ";" in prima else ",")
        lettore.fieldnames = [(c or "").strip().lower() for c in lettore.fieldnames or []]
        if "targa" not in lettore.fieldnames:
            raise ValueError("Nella prima riga del CSV manca la colonna 'targa'")
        quante = 0
        with self._db() as db:
            for r in lettore:
                try:
                    self.salva(**{c: r.get(c) or "" for c in self.COLONNE}, db=db)
                except ValueError as e:
                    raise ValueError(f"Riga {lettore.line_num}: {e}. Nessuna targa importata") from None
                quante += 1
        return quante

    # --- passaggi -----------------------------------------------------------

    def registra(self, controllo, confidenza, immagine="", momento=None, apertura=""):
        p = {**controllo, "confidenza": round(confidenza, 2), "immagine": immagine,
             "apertura": apertura,
             "momento": (momento or datetime.now()).isoformat(timespec="seconds")}
        with self._db() as db:
            cur = db.execute(
                "INSERT INTO passaggi (momento, targa, esito, nome, simile_a, confidenza, immagine,"
                " apertura)"
                " VALUES (:momento, :targa, :esito, :nome, :simile_a, :confidenza, :immagine,"
                " :apertura)", p)
            p["id"] = cur.lastrowid
        return p

    def passaggi(self, cerca="", limite=100):
        with self._db() as db:
            return [dict(r) for r in db.execute(
                "SELECT * FROM passaggi WHERE instr(targa, ?) ORDER BY id DESC LIMIT ?",
                (normalizza(cerca), limite))]

    def pulisci(self, giorni):
        """Cancella passaggi e foto piu' vecchi di 'giorni'."""
        limite = datetime.now() - timedelta(days=giorni)
        with self._db() as db:
            db.execute("DELETE FROM passaggi WHERE momento < ?",
                       (limite.isoformat(timespec="seconds"),))
        for f in self.foto.glob("*.jpg"):
            if f.stat().st_mtime < limite.timestamp():
                f.unlink(missing_ok=True)
