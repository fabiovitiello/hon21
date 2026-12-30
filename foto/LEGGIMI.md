# Immagini fotorealistiche

Sono calcolate con Blender (Cycles), non sono fotografie: la scheda non è mai stata costruita.

Servono `pip install bpy` (Blender 5.3, Python 3.13), KiCad 7, Pillow, numpy, Playwright e una cartella di lavoro `$LAVORO` con dentro `ren/` e `asset/`.

1. In `asset/`, da Poly Haven (licenza CC0): `wood_table_001` in 4k (`_Diffuse.jpg`, `_Rough.jpg`, `_nor_gl.jpg`) e `artist_workshop.hdr` in 4k.
2. `kicad-cli pcb export svg` di un file per strato, in `$LAVORO`: `LF.Cu.svg`, `LF.Mask.svg`, `LF.SilkS.svg`, `LB.Cu.svg`, `LB.Mask.svg` (`--black-and-white --page-size-mode 2 --exclude-drawing-sheet`).
3. `python3 piazzole.py`, `node texture.js`, `python3 texture.py`.
4. `python scena.py tre 1800 56 tre.png`, e così per `alto`, `chip`, `mors`, `destra`, `retro`; poi convertire in JPEG in questa cartella.

Posizioni, piste e scritte vengono dal progetto KiCad. Le forme dei componenti sono descritte in `scena.py`.
