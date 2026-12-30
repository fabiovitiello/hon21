# Motore -> NMEA 2000

Scheda che legge sensori, allarmi e giri di un Iveco Aifo 8061 aspirato (impianto 24 V) e li trasmette in NMEA 2000. Una scheda per motore. **Mai costruita ne' collaudata: verificata solo al computer.**

- `guida.pdf` (da `guida.html`): collegamenti, montaggio, taratura, componenti. Partire da qui.
- `pcb/motore-gerber.zip`: file per il produttore. 150 x 100 mm, 2 strati.
- `pcb/motore.kicad_pcb`: scheda KiCad 7; `componenti.csv`: distinta.
- `pcb/verifica_pcb.py` -> `verifica.txt`: piedinature e simulazione ngspice sulle reti lette dalla scheda; `drc.txt`: controllo regole.
- `pcb/verifica_estesa.py` -> `verifica_estesa.txt`: prove gravose (caldo, tolleranze, disturbi, sbalzi).
- `firmware/`: programma ESP32 (PlatformIO); `motore-rev1.bin` gia' compilato, da scrivere all'indirizzo 0.
- `firmware/prova/`: prove della logica e dei messaggi, comando in testa a `prova.cpp`.

Rigenerare la scheda, dalla cartella `pcb`: `genera_pcb.py`, Freerouting (`-de motore.dsn -do motore.ses`), `finisci_pcb.py`, `verifica_pcb.py`. Poi aggiornare immagini e guida.
