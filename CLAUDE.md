# Allarme nautico a 4 celle

Ricostruzione di una centralina San Giorgio S.E.I.N. degli anni 80 (CAS01 / CS81B1). Rispondere in italiano. I file sono descritti in `README.md`.

## Decisioni prese (revisione 4)

- Alimentazione 24 V, prove da 21 a 28,8 V.
- Le celle sono galleggianti in sentina: contatto che si chiude quando l'acqua sale.
- Nessun transistor: un ULN2803A (non ULN2804A) su zoccolo. Per ogni cella due canali con ingressi in parallelo, uno per la spia e uno per il relè.
- Niente trimmer: comune celle fisso a circa 12 V (R1 + DZ1).
- Spie a LED da 24 V, non a filamento: lo spunto a freddo può superare i 500 mA per canale.
- Filtro d'ingresso: ignora contatti fino a 0,1 s e cavi umidi da 15 kohm in su.
- Controllo cavi: 47 kohm 1% in parallelo al contatto, dentro ogni galleggiante; U2 LM339 con soglia 0,45 V accende LG (LED giallo a pannello, nudo, senza resistenza) e D8-D11 (uno per cella). Il guasto non fa suonare il cicalino.
- R8-R11 da 4,7 kohm: con 10 kohm la corrente di controllo rendeva l'ingresso troppo sensibile ai cavi umidi.
- Morsettiera J1: conservare la numerazione originale da 1 a 12.
- Scheda 100 x 90 mm, 2 strati, fori M3 a 91 x 81 mm.
- Relè Finder 40.52.9.024.0000 verificato sulla scheda tecnica S40EN (VIII-2026): interassi, fori da 1,5 mm e contatti corretti; bobina 900 ohm, 17,5-36 V a 20 °C. L'impronta KiCad è numerata a specchio rispetto a Finder (11/14 = 21/24, A1 = A2): nessun effetto, il relè è simmetrico e la bobina non ha polarità.
- R3 è un ponticello di filo, non una resistenza: con 47 ohm la bobina riceveva 19,2 V a 21 V di batteria e lo scatto era garantito solo fino a circa 40 °C; con il ponticello 20,2 V, circa 55 °C.

## Ancora aperto

- La scheda non è mai stata costruita né collaudata. Non scrivere che funziona dal vero: è solo simulata.
- Misure del pannello (185 x 110 mm) stimate dalle foto.
- Il controllo cavi non rileva un galleggiante bloccato o un contatto ossidato.
- L'originale ha dati ipotizzati: vedi "Da controllare sull'originale" in `index.html`.

## Modificare la scheda

Servono KiCad 7 con il modulo Python `pcbnew`, ngspice, Java e Freerouting 1.9. Dalla cartella `pcb`:

1. `python3 genera_pcb.py`: componenti e reti, scrive `allarme.dsn`. Sovrascrive `allarme.kicad_pcb`: le modifiche fatte a mano in KiCad si perdono.
2. `java -jar freerouting.jar -de allarme.dsn -do allarme.ses -mp 30`: piste.
3. `python3 finisci_pcb.py`: importa le piste, piano di massa, `drc.txt`, Gerber.
4. `python3 verifica_pcb.py > verifica.txt` e `python3 verifica_galleggianti.py > verifica_galleggianti.txt`.

Risultato atteso: 0 violazioni e 0 piazzole scollegate in `drc.txt`, `TUTTO OK` in `verifica.txt`.

Dopo una modifica aggiornare a mano anche: `PARTI` in `modello3d.js` (posizioni delle piazzole), `scheda-sopra.jpg`, `scheda-sotto.jpg`, e in `index.html` schema, componenti, nodi e montaggio.

Se cambiano posizioni, piste o componenti, rifare anche le immagini in `foto/` (vedi `foto/LEGGIMI.md`): sono rendering, non presentarle mai come fotografie.

Poi rigenerare `documentazione.pdf` con `genera_pdf.js` (istruzioni in testa al file) e aggiornare i testi propri del PDF, compresa la tabella delle prove.

## Pagina

HTML e JavaScript senza compilazione; three.js r128 da CDN. Provarla con `python3 -m http.server`, su computer e a 390 px di larghezza.

# Antenna TV su fibra ottica (`fibra-tv/`)

Progetto indipendente dall'allarme: scheda TX (antenna -> laser 1310 nm) e RX (fotodiodo -> TV), 90 x 50 mm, 12 V. File e procedura in `fibra-tv/README.md`.

- Mai costruito né collaudato: solo simulato. Le immagini in `fibra-tv/foto/` sono rendering, non fotografie.
- Collegamento analogico diretto, VHF e UHF insieme (170-694 MHz); niente satellite, niente telealimentazione verso l'antenna.
- Laser AOI DFB-1310-C5-2-A con piedini tipo C (il tipo A è diverso); fotodiodo Lasermate R13A, massimo 1 mW; amplificatori PGA-122-75+ a 9 V.
- Aperto: impronta del connettore F non verificata su un disegno quotato; RIN del laser garantito solo fino a 300 MHz; disponibilità del laser.
