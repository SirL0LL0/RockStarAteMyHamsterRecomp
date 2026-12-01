#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
disegna_libreria.py - le immagini per le librerie di giochi (Steam, Playnite,
SteamGridDB...) della versione inglese, nello stile di disegna_copertina.py:
forme semplici e il font Lato (SIL OFL, negli assets di recomp-ui).

    python tools/disegna_libreria.py [cartella]      (predefinita: docs/libreria)

  cover.png       600x900   verticale
  header.png      920x430
  background.png  1920x620  senza testi
  logo.png        PNG trasparente
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(QUI)
FONT = os.path.join(REPO, 'external', 'recomp-ui', 'assets', 'common', 'fonts', 'LatoLatin-Bold.ttf')
SS = 3                                   # sovracampionamento per bordi morbidi

ROSSO, BIANCO, OMBRA = (255, 70, 90), (255, 255, 255), (20, 0, 10)
ARANCIO = (255, 136, 0)


def font(n):
    return ImageFont.truetype(FONT, int(n * SS))


def stella(cx, cy, r1, r2, punte=5, ruota=-90):
    p = []
    for k in range(punte * 2):
        a = math.radians(ruota + k * 180 / punte)
        r = r1 if k % 2 == 0 else r2
        p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return p


def fondo(w, h, xluce, palco):
    """Notte viola-blu con il fascio del riflettore centrato in xluce."""
    W, H = w * SS, h * SS
    im = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(40 + 20 * t), int(16 + 20 * t), int(70 + 60 * t)))
    luce = Image.new('L', (W, H), 0)
    dl = ImageDraw.Draw(luce)
    x, (px, py, pr) = xluce * SS, palco
    dl.polygon([(x - 30 * SS, 0), (x + 30 * SS, 0), ((px + pr) * SS, py * SS), ((px - pr) * SS, py * SS)], fill=90)
    luce = luce.filter(ImageFilter.GaussianBlur(30 * SS))
    im.paste((255, 230, 150), (0, 0), luce)
    return im


def criceto(im, cx, cy, s, palco=True):
    """Il criceto col microfono sulla stella; (cx, cy) centro della stella, s scala
    (1 = misure della copertina del launcher)."""
    d = ImageDraw.Draw(im)
    k = s * SS

    def P(x, y):                         # coordinate della copertina (stella in 256,300)
        return ((cx * SS) + (x - 256) * k, (cy * SS) + (y - 300) * k)

    def E(x0, y0, x1, y1, **kw):
        a, b = P(x0, y0), P(x1, y1)
        if 'width' in kw:
            kw['width'] = max(1, round(kw['width'] * k))
        d.ellipse([a, b], **kw)

    if palco:
        E(60, 412, 452, 492, fill=(30, 20, 40))
    d.polygon([P(*p) for p in stella(256, 300, 150, 62)], fill=(255, 196, 40), outline=(120, 60, 0))
    d.polygon([P(*p) for p in stella(256, 300, 128, 52)], fill=(255, 220, 90))
    c, scuro = (205, 140, 80), (120, 70, 35)
    E(186, 290, 326, 400, fill=c, outline=scuro, width=3)
    E(204, 225, 308, 320, fill=c, outline=scuro, width=3)
    for dx in (-38, 38):
        E(256 + dx - 18, 212, 256 + dx + 18, 246, fill=c, outline=scuro, width=3)
        E(256 + dx - 9, 220, 256 + dx + 9, 238, fill=(240, 160, 160))
    E(210, 250, 302, 318, fill=(245, 225, 190))
    for dx in (-20, 20):
        E(256 + dx - 7, 255, 256 + dx + 7, 271, fill=(20, 10, 10))
        E(256 + dx - 3, 258, 256 + dx + 1, 262, fill=(255, 255, 255))
        E(256 + dx * 1.6 - 11, 276, 256 + dx * 1.6 + 11, 294, fill=(245, 150, 140))
    d.polygon([P(250, 278), P(262, 278), P(256, 285)], fill=(200, 80, 90))
    for dx in (-48, 48):
        E(256 + dx - 14, 385, 256 + dx + 14, 405, fill=c, outline=scuro, width=2)
    d.line([P(316, 330), P(361, 270)], fill=(60, 60, 70), width=max(1, round(9 * k)))
    E(348, 240, 384, 276, fill=(170, 170, 185), outline=(60, 60, 70), width=3)
    E(302, 318, 328, 344, fill=c, outline=scuro, width=2)


def stelline(im, w, h, n, seme, evita=()):
    d = ImageDraw.Draw(im)
    rnd = random.Random(seme)
    fatte = 0
    while fatte < n:
        x, y, r = rnd.uniform(20, w - 20), rnd.uniform(20, h - 20), rnd.uniform(6, 13)
        if any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in evita):
            continue
        d.polygon([(px * SS, py * SS) for px, py in stella(x, y, r, r * 0.45, ruota=rnd.uniform(-110, -70))],
                  fill=(255, 255, 210))
        fatte += 1


def logo(altezza1):
    """'ROCK STAR / ATE MY HAMSTER' su fondo trasparente, gia' ritagliato."""
    f1, f2 = font(altezza1), font(altezza1 * 0.72)
    o = max(2, round(altezza1 / 16)) * SS
    t1, t2 = 'ROCK STAR', 'ATE MY HAMSTER'
    tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
    w1, w2 = tmp.textlength(t1, font=f1), tmp.textlength(t2, font=f2)
    W = int(max(w1, w2)) + o + 8 * SS
    H = int(altezza1 * 2.15 * SS) + o
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y2 = altezza1 * 1.08 * SS
    for dx in (o, 0):                    # prima l'ombra, poi il colore
        col1, col2 = (OMBRA, OMBRA) if dx else (ROSSO, BIANCO)
        d.text(((W - o - w1) / 2 + dx, dx), t1, font=f1, fill=col1)
        d.text(((W - o - w2) / 2 + dx, y2 + dx), t2, font=f2, fill=col2)
    x0, y0, x1, y1 = im.getbbox()
    m = o * 2                            # un po' di margine attorno
    return im.crop((max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m)))


def riduci(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def incolla_logo(im, lg, x, y):
    im.paste(lg, (int(x * SS), int(y * SS)), lg)


def cover(w=600, h=900):
    im = fondo(w, h, w / 2, (w / 2, h - 150, w / 2 - 40))
    stelline(im, w, h - 70, 9, 7, evita=[(0, 0, w, 250), (90, 330, w - 90, h - 150)])
    criceto(im, w / 2, 560, 1.75)
    lg = logo(84)
    lg = lg.resize((min(lg.width, (w - 60) * SS), int(lg.height * min(1, (w - 60) * SS / lg.width))), Image.LANCZOS)
    incolla_logo(im, lg, (w - lg.width / SS) / 2, 50)
    d = ImageDraw.Draw(im)
    d.rectangle([0, (h - 64) * SS, w * SS, h * SS], fill=ARANCIO)
    s, f = 'AMIGA  -  NATIVE PC PORT', font(28)
    d.text(((w * SS - d.textlength(s, font=f)) / 2, (h - 52) * SS), s, font=f, fill=(25, 15, 5))
    return riduci(im)


def header(w=920, h=430):
    im = fondo(w, h, 700, (700, h - 30, 230))
    stelline(im, w, h, 8, 3, evita=[(30, 60, 520, 330), (540, 30, 870, h)])
    criceto(im, 700, 222, 0.95)
    lg = logo(70)
    incolla_logo(im, lg, (560 - lg.width / SS) / 2, (h - lg.height / SS) / 2)
    return riduci(im)


def background(w=1920, h=620):
    im = fondo(w, h, 1380, (1380, h - 40, 340))
    stelline(im, w, h, 22, 11, evita=[(1100, 40, 1660, h)])
    criceto(im, 1380, 300, 1.25)
    return riduci(im)


def main():
    cartella = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'docs', 'libreria')
    os.makedirs(cartella, exist_ok=True)
    for nome, im in (('cover', cover()), ('header', header()), ('background', background()),
                     ('logo', riduci(logo(160)))):
        p = os.path.join(cartella, nome + '.png')
        im.save(p, optimize=True)
        print(p, im.size)


if __name__ == '__main__':
    main()
