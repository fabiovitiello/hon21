# hon21 - Allarme nautico a 4 celle

Ricostruzione, ricavata da fotografie, di una centralina San Giorgio S.E.I.N. degli anni 80 (scheda CAS01 / CS81B1), alimentazione 24 V, con galleggianti in sentina.

- `index.html`: pannello interattivo, modello 3D (`modello3d.js`, con levette da azionare), immagini di `foto/`, schema, circuito stampato, componenti, montaggio. Va aperta da un server web, per esempio `python3 -m http.server`.
- `documentazione.pdf`: tutta la documentazione da stampare, con la scheda in scala 1:1. Si rigenera con `genera_pdf.js`.
- `foto/`: immagini fotorealistiche della scheda montata, calcolate al computer (non sono fotografie), e gli script per rifarle.
- `lista-spesa.pdf`: componenti da comprare, con quantità e ricambi.
- `pcb/allarme.kicad_pcb`: circuito stampato (KiCad 7), 100 x 90 mm, 2 strati, revisione 4: ULN2803A al posto dei transistor, LM339 per il controllo dei cavi interrotti.
- `pcb/allarme-gerber.zip`: file da inviare al produttore.
- `pcb/verifica_pcb.py`: simula il circuito letto dalle piazzole della scheda; risultati in `verifica.txt`, controllo regole in `drc.txt`.
- `pcb/genera_pcb.py`, `pcb/finisci_pcb.py`: rigenerano la scheda (piste con Freerouting 1.9: `.dsn` -> `.ses`).
- `pcb/verifica_galleggianti.py`: prove con contatti brevi e cavi umidi; risultati in `verifica_galleggianti.txt`.
- `simulazione/`: simulazione SPICE del circuito originale.
- `bobine/`: programma Python indipendente dalla centralina, calcola e mostra in 3D il campo magnetico di bobine in rame e di trasformatori a lamierini e dei magneti di un mini tokamak, con un calcolatore per dimensionare trasformatori da rete. Istruzioni in `bobine/LEGGIMI.md`.

La scheda non e' ancora stata costruita e provata. Progetto non certificato per la sicurezza a bordo.
