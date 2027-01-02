# Campo magnetico delle bobine

Calcola il campo magnetico di una o più bobine in rame, partendo da forma, sezione del filo, spire, disposizione, tensione, corrente e frequenza, e lo mostra in 3D.

## Avvio

Serve Python 3.9 o successivo.

```
pip install numpy
python3 bobine.py
```

Si apre il browser con la vista 3D e il modulo per cambiare i dati. Non serve Internet. Il calcolo dura di solito da 3 a 15 secondi.

Dalla riga di comando:

```
python3 bobine.py esempi/helmholtz.json                        apre una configurazione
python3 bobine.py esempi/solenoide.json --html campo.html      vista 3D in un file da inviare
python3 bobine.py esempi/solenoide.json --html a.html --animazione   parte con la ricostruzione animata
python3 bobine.py --modelli modelli.html                       tutti gli esempi in una pagina sola
python3 bobine.py esempi/solenoide.json --csv asse.csv         campo lungo l'asse
python3 bobine.py esempi/solenoide.json --testo --tensione 24 --frequenza 400
```

## Ricostruzione animata

Il pulsante **Ricostruzione animata**, nella scheda Vista, mostra in 33 secondi (46 per il tokamak) il filo che si avvolge, l'eventuale carico, la corrente, il campo e una sezione. Le bobine singole vengono aperte a metà per mostrare il campo all'interno. Tempi e velocità della corrente sono rallentati per renderli visibili. La resistenza di carico è un disegno schematico: i suoi collegamenti non entrano nel calcolo del campo.

## Calcolatore di trasformatori

Il pulsante **Calcolatore**, in alto, dimensiona un trasformatore da rete a lamierini E-I: si indicano tensione di rete, tensione e corrente in uscita, e si ottengono lamierino e pacco, spire, diametro e sezione dei fili, strati, lunghezze, pesi, tensione a vuoto, perdite, riscaldamento e fusibile. Il disegno 3D è in scala, con le quote. Il calcolo è in `calcolatore.js` e si fa nella pagina, anche senza Python; dal programma, **Calcola il campo in 3D** passa il progetto al calcolo completo.

- Sceglie il nucleo più piccolo che rispetta finestra (90 %), riscaldamento e caduta di tensione. Fili in commercio fino a 2,5 mm, poi più fili in parallelo.
- `python3 prova_calcolatore.py` (serve node) lo confronta con il calcolo 3D su cinque progetti: tensioni, correnti primarie e induzione entro l'1 %, corrente a vuoto circa 11 % in meno, perdite nel ferro circa 15 % in più.
- Un solo secondario, carico resistivo. Riscaldamento (formula empirica), smalto e fusibile sono indicativi.
- Isolamento e distanze di sicurezza verso la rete vanno progettati a parte: il calcolatore non sostituisce le norme né il collaudo.

## Pagina con tutti i modelli

`--modelli` crea una pagina unica (circa 14 MB, funziona senza Internet) con gli undici esempi: si sceglie dall'elenco, si gira in 3D e si avvia l'animazione. Ogni modello ha il suo indirizzo, per esempio `modelli.html#toroide`. Per cambiare i dati serve invece il programma. Il calcolatore è all'indirizzo `modelli.html#calcolatore`. Nomi e descrizioni stanno in `MODELLI`, in `bobine.py`; le miniature si rifanno con `miniature/fai.js`.

## Dati

- Forme: `solenoide`, `rettangolare`, `spirale`, `spirale_rettangolare`, `conica`, `toroide`, `punti` (percorso libero, coordinate in mm).
- Filo: `sezione_mm2` oppure `diametro_mm` del rame, più `isolante_mm`. Senza `passo_mm` le spire sono serrate.
- Disposizione: `posizione_mm` (centro), `asse` (direzione), `verso` (1 o -1).
- `collegamento`: `serie`, `parallelo` o `indipendenti`. Se indipendenti, ogni bobina ha tensione, corrente e `fase_gradi` proprie, oppure `carico_ohm` (una resistenza ai suoi capi: calcola tensione, corrente, potenza al carico e rendimento), oppure `aperta: true`; `carico_ohm: 0` significa in cortocircuito.
- Tensione e corrente sono valori efficaci. Solo tensione: calcola la corrente. Solo corrente: calcola la tensione necessaria. Entrambe: la corrente è il limite dell'alimentatore.
- `frequenza_Hz`: 0 per la corrente continua.

## Trasformatore a lamierini

Con `"tipo": "trasformatore"` si calcola un trasformatore classico con nucleo a lamierini E-I e avvolgimenti sulla colonna centrale, secondario sopra il primario (esempio `trasformatore_a_lamierini`). Si indicano tensione e frequenza del primario, spire e fili, misure del nucleo, spessore dei lamierini e carico; senza `carico_ohm` è a vuoto. Il calcolo è in `trasformatore.py`.

- Campo nel ferro e nell'aria: volumi finiti in 3D, con saturazione, lamierini che conducono bene il flusso solo nel loro piano e giunti E-I (`traferro_mm`, distribuito lungo il percorso).
- Circuito: corrente a vuoto, induttanza dispersa, resistenze, perdite nel rame e nel ferro, rendimento.
- Curva magnetica e perdite del lamierino sono indicative, tipo M530-50A: per un nucleo preciso servono i dati del produttore.
- Il confronto con il nucleo massiccio è una stima.
- Non considera viti, fori, telaio, spunto all'accensione, rumore e riscaldamento.

## Mini tokamak

Con `"tipo": "tokamak"` si calcolano i magneti di un piccolo tokamak da tavolo in un istante (esempio `tokamak`): bobine a D attorno alla ciambella, solenoide centrale, tre coppie di bobine poloidali e la corrente nel plasma. Il calcolo è in `tokamak.py`.

- Bobine a D filo per filo, tutte in serie, con profilo a tensione costante e un filo di ritorno che annulla il giro attorno all'asse. Solenoide, bobine poloidali e plasma come anelli coassiali.
- Le correnti delle bobine poloidali non si indicano: le ricava l'equilibrio del plasma (Grad-Shafranov, simmetria assiale, simmetrico sopra e sotto), cercando la forma voluta senza correnti troppo alte.
- Risultati: campo toroidale e sua ondulazione, fattore di sicurezza q, pressione del plasma, flusso del solenoide e flusso che serve, spinta sulle bobine, calore nel rame. Le densità di corrente dell'esempio reggono solo impulsi brevi.
- Non simula accensione, riscaldamento, perdite, stabilità e fusione. Mancano camera a vuoto, correnti indotte nei metalli, collegamenti verso gli alimentatori e sforzi meccanici. Telai e rocchetto sono solo disegnati.
- Non è un progetto da costruire: correnti di centinaia di ampere, vuoto spinto e possibili raggi X richiedono un progetto specialistico.

## Che cosa calcola

- Campo: Biot-Savart esatto su ogni tratto di filo. In alternata il campo mostrato è quello istantaneo, con valori di picco.
- Induttanze proprie e mutue: integrale di Neumann.
- Resistenza: temperatura, effetto pelle ed effetto di prossimità.
- Correnti di tutte le bobine insieme, accoppiamenti compresi.

## Limiti

- Il ferro è previsto solo nel trasformatore a lamierini E-I. Tutte le altre bobine sono in aria: relè, elettromagneti e ferriti non sono previsti.
- Capacità tra le spire e risonanza sono ignorate. Vicino alla frequenza di risonanza propria i valori non sono affidabili; l'avviso compare solo quando il filo è lungo rispetto alla lunghezza d'onda.
- La prossimità suppone il campo uniforme nella sezione del filo: con spire serrate ad alta frequenza è una stima.
- La nebbia e il piano di misura usano una griglia di circa 50 000 punti: a ridosso dei fili il campo risulta smussato. Per valori precisi sull'asse usare `--csv`.
- Il carico è una resistenza pura, senza raddrizzatore né condensatori.
- Il riscaldamento non è simulato: ci sono solo il calore prodotto e un avviso sulla densità di corrente.
- Massimo 2000 spire in totale e 12 bobine; 400 spire nelle bobine a D del tokamak; 2500 spire nel trasformatore a lamierini.

## Prove

`python3 prova_bobine.py` confronta i risultati con formule note e calcola tutti gli esempi; esito atteso `TUTTO OK`. Con `formule` esegue solo i confronti. Sono verifiche di calcolo: nessuna bobina è stata misurata dal vero.

`three.min.js` è three.js r128, licenza MIT in `three-LICENSE.txt`.

Il carattere Barlow, in `caratteri/`, è distribuito con licenza SIL Open Font (`caratteri/OFL.txt`). Legno, metallo ed etichette sono disegnati dal programma: le immagini non sono fotografie.
