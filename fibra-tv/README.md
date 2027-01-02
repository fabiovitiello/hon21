# Antenna TV su fibra ottica

Due schede da 90 x 50 mm, 2 strati, alimentate a 12 V: TX trasforma il segnale dell'antenna (VHF e UHF, 170-694 MHz) in luce a 1310 nm, RX lo riporta su coassiale dietro la TV. **Mai costruite né collaudate: solo simulate.**

- `index.html`: modello 3D, schemi, livelli, componenti, prima accensione. Va aperta da un server web (`python3 -m http.server`).
- `pcb/tx.kicad_pcb`, `pcb/rx.kicad_pcb`: schede KiCad 7. `pcb/*-gerber.zip`: file per il produttore, con posizioni dei componenti.
- `pcb/*-drc.txt`: controllo regole. `pcb/verifica.txt`: simulazione ngspice del circuito letto dalle piazzole.
- `lista-spesa.pdf`: componenti da comprare per le due schede, con ricambi. Si rigenera con `genera_lista.py`, che controlla di non dimenticare pezzi.
- `documentazione.pdf`: tutta la documentazione da stampare, con le schede in scala 1:1. Si rigenera con `genera_documentazione.py`, dopo `genera_pagina.py`.
- `foto/`: immagini calcolate con Blender, non fotografie. `3d/fibra-tv.glb`: modello 3D.

## Rifare le schede

Dalla cartella `pcb`, con KiCad 7, ngspice, Java e Freerouting 1.9:

1. `python3 genera_pcb.py` (sovrascrive i `.kicad_pcb`).
2. Solo se cambiano componenti o reti: `java -jar freerouting.jar -de tx.dsn -do tx.ses -mp 20 -dct 0`, e lo stesso per `rx`. Il risultato cambia da una volta all'altra: se restano piazzole scollegate, ripetere.
3. `python3 finisci_pcb.py tx` e `python3 finisci_pcb.py rx`. Non eseguirlo due volte senza rifare il passo 1.
4. `python3 verifica.py > verifica.txt`.

Atteso: 0 violazioni e 0 piazzole scollegate, `TUTTO OK`.

## Rifare 3D e pagina

1. `python3 3d/texture.py LAVORO/tex`, poi `python3 3d/colori.py LAVORO/tex` (servono Playwright, Pillow, numpy).
2. `python3 3d/scena.py LAVORO/tex glb 3d/fibra-tv.glb`; per le immagini vedi l'inizio di `3d/scena.py`. In `LAVORO/asset`, da Poly Haven (CC0): `wood_table_001` e `artist_workshop.hdr` in 2k.
3. Modificare `pagina.html`, non `index.html`, poi `python3 genera_pagina.py`.
