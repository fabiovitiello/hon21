"""Confronta il calcolatore della pagina (calcolatore.js) con il calcolo 3D di trasformatore.py.

    python3 prova_calcolatore.py      serve node
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import trasformatore as T

QUI = os.path.dirname(os.path.abspath(__file__))
CASI = [dict(V2=24, I2=4), dict(V1=230, V2=12, I2=1), dict(V2=12, I2=25, B=1.1), dict(V1=230, V2=48, I2=12, J=2.5), dict(V2=110, I2=.5)]


def confronta(r):
    c = dict(tipo="trasformatore", tensione_V=r["q"]["V1"], frequenza_Hz=r["q"]["f"], temperatura_C=r["t"], carico_ohm=r["q"]["V2"] / r["q"]["I2"],
             spire_primario=r["primario"]["N"], sezione_primario_mm2=r["primario"]["sezione"],
             spire_secondario=r["secondario"]["N"], sezione_secondario_mm2=r["secondario"]["sezione"], isolante_mm=.03,
             colonna_mm=r["a"], finestra_larga_mm=r["finestra"], finestra_alta_mm=r["alta"], pacco_mm=r["pacco"], lamierino_mm=.5,
             riempimento=.96, traferro_mm=.03, rocchetto_mm=r["roc"], isolamento_mm=r["isolo"])
    d = T.analizza(c, solo_testo=True)["ris"]
    x = {n: v for n, v, _ in d["extra"]}
    a, b = d["bobine"]
    return [("tensione in uscita, V", r["v2"], b["V"]["m"], .01), ("corrente primaria, A", r["i1"], a["I"]["m"], .03),
            ("induzione, T", r["b"], x["Induzione nella colonna (picco)"], .02), ("corrente a vuoto, A", r["vuoto"], x["Corrente a vuoto"], .25),
            # il calcolatore suppone tutto il ferro alla stessa induzione: negli angoli è meno, quindi sta sul sicuro
            ("perdite nel ferro, W", r["pfe"], x["Perdite nel ferro"], .18), ("calore nel rame, W", r["cu1"] + r["cu2"], d["totale"]["P"], .06),
            ("lunghezza primario, m", r["primario"]["lungo"], a["lunghezza"], .04), ("rendimento", r["rendimento"], d["totale"]["rendimento"], .01)]


if __name__ == "__main__":
    js = "const c=require('./calcolatore.js');console.log(JSON.stringify(JSON.parse(process.argv[1]).map(c.progetta)))"
    progetti = json.loads(subprocess.run(["node", "-e", js, json.dumps(CASI)], cwd=QUI, capture_output=True, text=True, check=True).stdout)
    tutto = True
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as g:
        for r, righe in zip(progetti, g.map(confronta, progetti)):
            print(f"\nEI {r['ei']}/{r['pacco']}, {r['q']['V1']} -> {r['q']['V2']} V, {r['q']['I2']} A: {r['primario']['N']} spire da "
                  f"{r['primario']['mano']}x{r['primario']['d']} mm, {r['secondario']['N']} da {r['secondario']['mano']}x{r['secondario']['d']} mm, +{r['scalda']:.0f} °C")
            for nome, js_, py, tol in righe:
                ok = abs(js_ / py - 1) <= tol
                tutto &= ok
                print("ok  " if ok else "ERRORE", f"{nome}: {js_:.4g}, calcolo 3D {py:.4g} ({js_ / py - 1:+.1%})")
    print("\nTUTTO OK" if tutto else "\nCI SONO ERRORI")
    sys.exit(not tutto)
