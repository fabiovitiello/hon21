# Pulsantiera da barca 12 V, 6 interruttori

Progetto separato dall'allarme a 24 V. Mai costruito né provato: solo disegnato e calcolato.

- `pcb/pulsantiera.kicad_pcb`: scheda KiCad 7, 160 x 94 mm, 2 strati, **rame 70 µm (2 oz)**, spessore 1,6 mm, revisione 1.
- `pcb/pulsantiera-gerber.zip`: file per il produttore. Nell'ordine va scelto a mano il rame da 2 oz: i Gerber non lo dicono.
- `pcb/genera_pcb.py`: rigenera la scheda, `drc.txt` e i Gerber (`/usr/bin/python3 genera_pcb.py`). Sovrascrive le modifiche fatte a mano.
- `pcb/verifica_pcb.py`: controlla collegamenti e corrente nel rame; risultati in `verifica.txt`.
- `schema-cablaggio.png`: cablaggio completo con la scheda. Si rifà con `schema.py`, che scrive `schema.html` da fotografare con Chromium.
- Modello 3D e istruzioni di montaggio: https://claude.ai/artifact/BXesECjwu5HXdiCz9kD7MS (privato).
- `foto/`: immagini calcolate al computer, non fotografie. Per rifarle: `LAVORO=cartella sh foto/prepara.sh`, poi `python3 foto/scena.py tre 1800 56 tre.png` (viste: tre, cavi, vicino, alto, retro) e `python3 foto/frontale.py 1800 64 front.png`. Le texture in `$LAVORO/asset` sono quelle di `../foto/LEGGIMI.md`; `pulsantiera.stl` si esporta dal modello 3D.

## Come funziona

La scheda sostituisce le due barrette. Per ogni circuito:

perno +12 V → linguetta **F** → portafusibile sul pannello → interruttore → linguetta **S** → morsetto **M** → utenza → negativo

I portafusibili restano sul pannello, raggiungibili dal davanti. Il filo fra portafusibile e interruttore resta volante.

La spia è un LED verde **senza resistenza interna** (2 V): la resistenza da 1 kohm è sulla scheda e limita la corrente a circa 15 mA anche se il filo della spia va in corto. Una spia già predisposta per 12 V farebbe poca luce.

Il diodo 1N5408 scarica la tensione inversa della pompa quando si spegne. Con la batteria collegata al contrario conduce e dovrebbe far saltare il fusibile del circuito.

## Componenti

| Sigla | Quanti | Componente |
|---|---|---|
| F1-F6, S1-S6 | 12 | Linguetta faston maschio verticale 6,35 x 0,8 mm da stampato, 2 piedini a 5,08 mm (tipo Keystone 1287) |
| M1-M6 | 6 | Morsetto a vite 2 poli, passo 9,52 mm, 32 A, 4 mm² (Phoenix MKDS 5/2-9,5, codice 1714971, o equivalente) |
| L1-L6 | 6 | Morsetto 2 poli passo 2,54 mm (Phoenix MPT 0,5/2-2,54) |
| R1-R6 | 6 | 1 kohm 0,6 W strato metallico |
| D1-D6 | 6 | 1N5408 |
| J1, J2 | 2 | Vite M5 x 20 con dado, rondelle piana e spaccata, ottone stagnato o inox |
| H1-H6 | 6 | Distanziale in **nylon** M3 x 15 con viti in nylon: le teste dei perni M5 sporgono sotto per circa 4 mm e quella di J1 è in tensione |

## Limiti

- Totale 24 A, 10 A per circuito, fusibile generale da 30 A vicino alla batteria.
- Le linguette faston sono date per 15 A.
- I perni e le linguette F sono sempre in tensione con lo staccabatteria chiuso: serve un coperchio isolante e un vano asciutto.
- Dopo il collaudo, vernice protettiva su tutta la scheda, tranne perni, morsetti e linguette.

## Da controllare prima di ordinare

- Distanza dei piedini delle linguette (5,08 mm): non confermata sulla scheda tecnica Keystone. Misurare il pezzo comprato.
- Morsetti M: l'impronta usata è quella KiCad del Metz Connect RT10N02HGLU (passo 9,52 mm, fori 1,3 mm); confrontarla con il pezzo comprato.
- Dove fissare la scheda: non è avvitata al pannello. Va su una paratia, con fili corti verso la pulsantiera.
