#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
libreria_dal_gioco.py - le immagini per le librerie di giochi (Steam, Playnite,
SteamGridDB...) della versione inglese, con la grafica vera del gioco: fa girare
il port senza finestra sui dati inglesi, prende i quadri della presentazione e
li ingrandisce a pixel interi.

    python tools/libreria_dal_gioco.py [cartella]      (predefinita: docs/libreria)

  cover.png       600x900   titolo + astronauta
  header.png      920x430   cantante + titolo
  background.png  1920x620  due schermate senza testi
  logo.png        il titolo, su trasparente

Serve la build (build/cmake/RockStarAteMyHamsterRecomp.exe) e
build/rockstar_chipram_en.bin.
"""
import os
import subprocess
import sys
import tempfile

from PIL import Image

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(QUI)
EXE = os.path.join(REPO, 'build', 'cmake', 'RockStarAteMyHamsterRecomp.exe')
DATI = os.path.join(REPO, 'build', 'rockstar_chipram_en.bin')

ROSA = (238, 170, 170)          # fondo dei titoli di testa
ROSSO = (238, 34, 34)           # colore delle scritte
OMBRA = (40, 0, 0)

# quadri della presentazione (50 al secondo)
Q_ASTRONAUTA = 150              # astronauta, nessuna scritta
Q_TITOLO = 300                  # "ROCK STAR / ATE MY / HAMSTER"
Q_CANTANTE = 1650               # cantante; i crediti a destra si cancellano

TITOLO = (1, 1, 142, 47)        # riquadro della scritta nel quadro Q_TITOLO
ASTRONAUTA = (129, 0, 320, 200)
CANTANTE = (0, 0, 150, 200)


def quadri(numeri):
    """Fa girare il port per ogni numero di quadri, in parallelo; area di gioco 320x200."""
    lavori = {}
    for n in numeri:
        d = tempfile.mkdtemp(prefix=f'rsamh_{n}_')
        env = dict(os.environ, AMIGA_QUADRI=str(n), AMIGA_INGRESSI='')
        lavori[n] = (d, subprocess.Popen([EXE, DATI], cwd=d, env=env,
                                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    ris = {}
    for n, (d, p) in lavori.items():
        p.wait(timeout=300)
        with Image.open(os.path.join(d, 'quadro.bmp')) as im:
            ris[n] = im.convert('RGB').crop((0, 0, 320, 200))
    return ris


def ingrandisci(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def senza_scritte(im, da_x):
    """Le scritte rosse su fondo rosa da da_x in poi diventano fondo."""
    im = im.copy()
    px = im.load()
    for y in range(im.height):
        for x in range(da_x, im.width):
            if px[x, y] == ROSSO:
                px[x, y] = ROSA
    return im


def scritta(qt, k, ombra=False):
    """Il titolo su trasparente, ingrandito k volte; ombra di un pixel Amiga."""
    t = qt.crop(TITOLO)
    a = Image.new('RGBA', t.size, (0, 0, 0, 0))
    pt, pa = t.load(), a.load()
    for y in range(t.height):
        for x in range(t.width):
            if pt[x, y] == ROSSO:
                pa[x, y] = (*ROSSO, 255)
    if not ombra:
        return ingrandisci(a, k)
    o = Image.new('RGBA', (t.width + 1, t.height + 1), (0, 0, 0, 0))
    sagoma = Image.new('RGBA', a.size, (*OMBRA, 255))
    o.paste(sagoma, (1, 1), a)
    o.alpha_composite(a)
    return ingrandisci(o, k)


def cover(q):
    im = Image.new('RGB', (600, 900), ROSA)
    t = scritta(q[Q_TITOLO], 4)
    im.paste(t, ((600 - t.width) // 2, 40), t)
    a = ingrandisci(q[Q_ASTRONAUTA].crop(ASTRONAUTA), 3)          # in basso a destra, a filo
    im.paste(a, (600 - a.width, 900 - a.height))
    return im


def header(q):
    im = Image.new('RGB', (920, 430), ROSA)
    c = ingrandisci(senza_scritte(q[Q_CANTANTE], CANTANTE[2]).crop(CANTANTE), 2)
    im.paste(c, (0, 430 - c.height))                               # in basso a sinistra, a filo
    t = scritta(q[Q_TITOLO], 4)
    x0 = c.width
    im.paste(t, (x0 + (920 - x0 - t.width) // 2, (430 - t.height) // 2), t)
    return im


def background(q):
    im = Image.new('RGB', (1920, 620), ROSA)
    for i, s in enumerate((senza_scritte(q[Q_CANTANTE], CANTANTE[2]), q[Q_ASTRONAUTA])):
        g = ingrandisci(s, 3)                                      # 960x600
        sopra = g.crop((0, 0, 960, 1)).resize((960, 20), Image.NEAREST)
        im.paste(sopra, (i * 960, 0))                              # prima riga ripetuta in alto
        im.paste(g, (i * 960, 20))
    return im


def main():
    cartella = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'docs', 'libreria')
    os.makedirs(cartella, exist_ok=True)
    q = quadri([Q_ASTRONAUTA, Q_TITOLO, Q_CANTANTE])
    for nome, im in (('cover', cover(q)), ('header', header(q)), ('background', background(q)),
                     ('logo', scritta(q[Q_TITOLO], 6, ombra=True))):
        p = os.path.join(cartella, nome + '.png')
        im.save(p, optimize=True)
        print(p, im.size)


if __name__ == '__main__':
    main()
