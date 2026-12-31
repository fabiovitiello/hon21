# Riconoscimento targhe con archivio proprio

Legge le targhe da una telecamera (RTSP, webcam o file video) o da una foto, le confronta con un archivio locale e registra i passaggi. Progetto separato dall'allarme nautico di questo repository.

Parte dall'idea del "Listato 2" (cancello con YOLO e MQTT), ma usa modelli già addestrati per le targhe ([fast-alpr](https://github.com/ankandrew/fast-alpr)): non serve addestrarne uno. Gira sulla CPU e le immagini non escono dal computer.

## Avvio

Serve Python 3.10 o successivo.

```
cd targhe
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (Linux, macOS)
pip install -r requirements.txt
python app.py
```

Aprire <http://localhost:8080>. La prima volta scarica i modelli (circa 11 MB), poi Internet non serve più. Senza configurazione funziona già "Prova con una foto".

Per la telecamera copiare `config.esempio.ini` in `config.ini` e compilare `sorgente`. Ogni voce è spiegata nel file.

## Esiti

| Esito | Significato |
|---|---|
| autorizzata | in archivio e non scaduta |
| scaduta | in archivio, ma oltre la data di validità |
| bloccata | in archivio, segnata come da bloccare |
| sconosciuta | non in archivio; se differisce per un solo carattere da una nota viene segnalato, ma non autorizzato |

Un passaggio si registra dopo 3 letture uguali in 3 secondi, e una sola volta finché l'auto resta davanti.

## CSV

Colonne `targa;nome;note;stato;scadenza` (basta `targa`; scadenza come `AAAA-MM-GG`). Una targa già presente viene sostituita. Se una riga è sbagliata non viene importato nulla.

## MQTT

Con `broker` compilato, ogni passaggio viene pubblicato in JSON su `targhe/passaggio`:

```json
{"targa": "AB123CD", "esito": "autorizzata", "nome": "Mario Rossi", "simile_a": "", "confidenza": 0.98, "immagine": "...jpg", "momento": "2026-12-31T13:01:16", "id": 1}
```

Se il broker è scollegato l'avviso va perso di proposito: un'autorizzazione consegnata in ritardo potrebbe aprire un cancello senza nessuno davanti.

## Limiti e avvertenze

- **Cancelli:** una targa si può copiare su un foglio. Non usarla come unica sicurezza per aprire, e lasciare attive fotocellule e protezioni del cancello.
- **Privacy:** le targhe sono dati personali. Inquadrare solo la propria area, esporre il cartello e tenere breve la conservazione (3 giorni se non cambiata). In condominio o azienda verificare gli obblighi GDPR.
- **Rete:** la password viaggia in HTTP, senza cifratura. Usare solo nella rete di casa o tramite VPN, mai aprendo la porta su Internet.
- **Inquadratura:** la targa deve essere nitida e quasi frontale. Di notte servono infrarossi e tempi di scatto brevi.

## Prove

`pip install pytest`, poi `python -m pytest`. Non servono telecamera né modelli.

Provato con i modelli veri su una foto reale (targa ceca) e su targhe italiane disegnate al computer. Non ancora provato con una telecamera RTSP né con foto reali di targhe italiane.
