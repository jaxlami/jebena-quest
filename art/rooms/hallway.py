"""Gangen i Jebena Quest, malt med kode. Penslene ligger i brush.py og motifs.py.

    python3 art/rooms/hallway.py                  # alle bildene, til art/renders/hallway/
    python3 art/rooms/hallway.py puffer boot_red  # bare disse
    python3 art/rooms/hallway.py --rask           # halv oppløsning

Alle mål er i spillenheter (1 enhet = 10 cm) med y oppover. Tabellen LAYOUT
nederst sier hvor hvert bilde står i rommet. Den lagres som layers.json.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import cv2
import numpy as np

from motifs import *

OUT = Path(__file__).resolve().parents[1] / "renders/hallway"
WOOL, COAL, MUSTARD, TEAL, PINE = "#6f7f86", "#34323b", "#d3962f", "#3a7073", "#274a44"
SKIN = "#a9683f"


# ---------- Hjelpere ----------

def sp(*p):
    return spline(p, True)


@contextmanager
def inside(c, pts, soft=0.):
    """Alt som males i blokka, holder seg innenfor formen."""
    p = c.px(pts); box = c._box(p, 2 + soft * c.ppu * 3)
    x0, y0, x1, y1 = box; s = np.s_[y0:y1, x0:x1]
    rgb0, a0, whole = c.rgb[s].copy(), c.a[s].copy(), c._box

    def clipped(q, pad):
        b = whole(q, pad)
        if not b: return None
        b = (max(b[0], x0), max(b[1], y0), min(b[2], x1), min(b[3], y1))
        return b if b[2] > b[0] and b[3] > b[1] else None
    c._box = clipped
    yield
    c._box = whole
    m = c._mask([p], box, soft * c.ppu)[..., None]
    c.rgb[s] = rgb0 * (1 - m) + c.rgb[s] * m
    c.a[s] = a0 * (1 - m[..., 0]) + c.a[s] * m[..., 0]


def solid(c, pts, col, lo, width=None, shade=.6, d=.45, light=None, **k):
    """Form med vask, våt skygge langs venstre og nedre kant, og lys oppe til høyre. Omrisset tegnes av ferdig()."""
    c.wash(pts, col, **{"mottle": .4, "wob": .012, **k})
    p = np.asarray(pts, np.float32); lo_, hi_ = p.min(0), p.max(0); w, h = hi_ - lo_
    with inside(c, pts):
        ring = [np.vstack([close(p), close(p + (d, d * .8))[::-1]])]
        c.wash(ring, lo, glaze=True, soft=d * .45, alpha=shade, wob=0, tide=0)
        if light: c.wash(sp((lo_[0] + w * .6, hi_[1] - h * .08), (hi_[0] - w * .1, hi_[1] - h * .12), (hi_[0] - w * .12, lo_[1] + h * .5), (hi_[0] - w * .25, lo_[1] + h * .45)), light, soft=min(w, h) * .1, alpha=.45, wob=0, tide=0)


def folds(c, lines, w=.045, col=INK, alpha=.8):
    for q in lines: c.ink(q, w, col, taper=(.5, .05), dry=.15, alpha=alpha, smooth=True)


def snow_cap(c, pts, line=.05):
    c.wash(pts, SNOW, to=SHADE, mottle=.15, tide=0, wob=.01); c.outline(pts, line, color=SOFT, dry=.2)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------- Bak veggen ----------

def outside(c):
    """Norsk vinterkveld i tusj: fjell i tåke, graner, og ett rødt hus med lys i vinduene."""
    r = c.rng
    c.wash(rect(44, -7, 62, 44), "#8fa9c0", to=NIGHT, dir=(0, 1), wob=0, edge=0, mottle=.3, cell=5, tide=.06)
    c.glow(70.6, 20.4, 8, "#f3e3b0", .6); c.wash(ellipse(70.6, 20.4, 1.5), "#f6e9c4", wob=.02, mottle=.2)
    for y, amp, col, a, cell in ((16, 5, "#50708f", .75, 8), (12, 3.5, "#6d8ca6", .8, 6)):
        xs = np.linspace(43, 107, 26); ys = y + amp * (np.interp(xs, np.linspace(43, 107, 11), r.random(11)) - .2)
        ridge = np.stack([xs, ys], 1)
        c.wash(np.vstack([ridge, [(107, 2), (43, 2)]]), col, to="#a9bfce", alpha=a, cell=cell, tide=.3)
        c.ink(ridge, .16, "#2d4560", dry=.8, alpha=.6)
    c.wash(rect(44, 5, 62, 6), "#b9cad6", soft=1.6, alpha=.75, wob=0, tide=0)

    def spruce(x, y, h, col, a=.95):
        c.ink([(x, y), (x, y + h)], .07 * h * .4, col, taper=(1, .1), alpha=a)
        n = int(6 + h)
        for i in range(n):
            t = i / n; w = h * .27 * (1 - t) ** .85; yy = y + h * (.12 + .86 * t)
            for s in (-1, 1):
                q = [(x, yy + h * .05), (x + s * w * .55, yy - h * .005), (x + s * w * r.uniform(.85, 1.1), yy - h * .055)]
                c.ink(q, h * .055, col, taper=(.8, .1), dry=.7, alpha=a, smooth=True)
                if r.random() < .5: c.ink([(q[1][0], q[1][1] + h * .02), (q[2][0], q[2][1] + h * .02)], h * .022, SNOW, dry=.4, alpha=.9)
    for x in np.arange(45, 106, 2.3): spruce(x + r.uniform(-.8, .8), 6 + r.uniform(-.5, .8), r.uniform(3, 5.5), "#5a7890", .65)
    hill = np.vstack([spline([(43, 7.5), (54, 9.2), (66, 9.4), (80, 8.6), (107, 7)]), [(107, -8), (43, -8)]])
    c.wash(hill, "#eaf1f4", to="#a8bccb", mottle=.25, cell=5)
    # Røde hus med snø på taket
    for hx, hy, s in ((62.4, 8.6, 1.), (77, 8, .7)):
        X = lambda u: hx + u * s; Y = lambda v: hy + v * s
        c.shape(np.float32([(X(0), Y(0)), (X(7), Y(0)), (X(7), Y(4.2)), (X(0), Y(4.2))]), "#8c2b25", .09, True)
        for i in range(1, 9): c.ink([(X(i * .78), Y(.1)), (X(i * .78), Y(4.1))], .04, RED_LO, alpha=.6)
        for wx in (1, 4.4):
            c.glow(X(wx + .8), Y(2.3), 3.4 * s, "#ffc65a", .55)
            c.shape(rect(X(wx), Y(1.5), 1.6 * s, 1.6 * s), "#ffd77a", .09, True)
            c.ink([(X(wx + .8), Y(1.5)), (X(wx + .8), Y(3.1))], .07, PAPER, dry=0)
        c.shape(np.float32([(X(5.3), Y(5.2)), (X(6.1), Y(5.2)), (X(6.1), Y(7.6)), (X(5.3), Y(7.6))]), "#6b4a40", .07, True)
        c.ink([(X(5.7), Y(7.8)), (X(5.4), Y(9)), (X(6.4), Y(10.4)), (X(5.8), Y(12))], .5 * s, "#c9d5de", taper=(.3, .1), dry=.6, alpha=.6, smooth=True)
        snow_cap(c, sp((X(-.8), Y(4)), (X(1.2), Y(6.6)), (X(5.6), Y(6.8)), (X(7.8), Y(4)), (X(3.5), Y(4.3))), .09)
    for x, y, h in ((49, 5.4, 9), (56.5, 6, 11), (60.2, 7.2, 8.5), (72.6, 6.6, 9), (86, 5, 12), (92, 5.4, 9)): spruce(x, y, h, "#1f3f4d")
    front = np.vstack([spline([(43, 5.2), (58, 7.2), (72, 6.2), (90, 6.4), (107, 4.4)]), [(107, -8), (43, -8)]])
    c.wash(front, "#f2f6f7", to="#93adc2", mottle=.25, cell=5)
    folds(c, [[(50, 2.6), (58, 3), (66, 2)], [(74, 1.6), (82, 2.4), (92, 2)], [(60, -.6), (70, .2), (80, -.6)]], .08, "#7d98ae", .6)
    # Bjørk i raske strøk
    c.ink([(79.6, 5.5), (79.2, 9), (80, 15), (79.6, 21)], .5, "#dfe6e6", taper=(1, .2), dry=.5, smooth=True)
    for i in range(8): c.ink([(79.1 + r.uniform(0, .2), 6 + i * 1.7), (79.7, 4.05 + i * 1.7)], .16, INK, dry=.4)
    for y, dx in ((11, 3), (13, -3.4), (15, 2.6), (17, -2.2), (19, 1.8)): c.ink([(79.6, y), (79.6 + dx * .5, y + 1.6), (79.6 + dx, y + 2)], .13, "#28323d", taper=(1, .05), smooth=True)
    for _ in range(230):
        x, y = r.uniform(44, 106), r.uniform(-4, 36); q = r.uniform(.05, .15)
        c.wash(ellipse(x, y, q, n=10), "#ffffff", alpha=r.uniform(.5, .95), wob=0, tide=0, edge=0, mottle=0)


def livingroom(c):
    """Den varme stua skimtes gjennom døråpningen."""
    c.wash(rect(-9, 0, 30, 24), "#e9b75c", to="#f5d38b", dir=(0, 1), wob=0, edge=0, cell=4)
    c.wash(rect(-9, -4, 30, 4.6), WOOD, to=WOOD_LO, dir=(0, -1), wob=0, edge=0)
    for y in (-.4, -1.4, -2.6): c.ink([(-9, y), (21, y)], .06, SOFT, alpha=.6)
    basket_disc(c, 4.2, 16.4, 2.3, line=.05, ink=SOFT, pale=.2); basket_disc(c, 9.6, 18, 1.6, (GREEN, GOLD, RED), .05, SOFT, pale=.2); basket_disc(c, 13.4, 15.2, 2, (RED, GREEN, GOLD), .05, SOFT, pale=.2)
    sofa = sp((-6, .8), (-6, 6.6), (-3, 8.4), (3, 8.6), (6.6, 8), (7.6, 5.6), (7.4, .8))
    solid(c, sofa, "#9c3427", RED_LO); c.outline(sofa, .06, color=SOFT)
    tibeb(c, -5.6, 6.6, 12.6, .9, line=.03, pale=.15)
    c.shape(sp((-6, 2.4), (-5.8, 4.4), (0, 4.7), (6.6, 4.4), (7, 2.4)), "#b5482f", .05, ink=SOFT)
    for x, col in ((-1, MUSTARD), (3.4, PAPER)):
        q = sp((x, 4.6), (x + .3, 7.4), (x + 2.9, 7.6), (x + 3, 4.7)); c.shape(q, col, .05, ink=SOFT); c.ink([(x + .8, 5.2), (x + 2.2, 6.9)], .12, RED, dry=0); c.ink([(x + 2.2, 5.2), (x + .9, 6.9)], .12, GREEN, dry=0)
    # Mesob med lokk
    foot = lathe(11.6, 0, [(2.2, 0), (1.9, .6), (1.1, 2.4), (1.3, 3.6), (2.9, 4.8)]); solid(c, foot, "#dcae5a", WOOD_LO)
    with inside(c, foot):
        for i in range(8): c.wash([np.float32([(9 + i * .8, 1 + (i % 2) * 2.2), (9.4 + i * .8, 1.9 + (i % 2) * 2.2), (9.8 + i * .8, 1 + (i % 2) * 2.2)])], (RED, GREEN)[i % 2])
        for y in np.arange(.3, 4.8, .33): c.ink([(8, y), (15, y)], .025, SOFT, alpha=.5, dry=0)
    c.outline(foot, .06, color=SOFT)
    lid = sp((8.5, 4.9), (9.2, 7.2), (11.2, 9.6), (11.6, 10.4), (12, 9.6), (14, 7.2), (14.7, 4.9)); solid(c, lid, "#e0b767", WOOD)
    with inside(c, lid):
        for y, col, n in ((5.1, RED, 9), (6.6, GREEN, 7), (8, RED, 5)):
            w = 3.1 - (y - 5) * .55; c.wash([np.float32([(11.6 - w + 2 * w * i / n, y), (11.6 - w + 2 * w * (i + .5) / n, y + 1.1), (11.6 - w + 2 * w * (i + 1) / n, y)]) for i in range(n)], col, wob=.01)
        for y in np.arange(5, 10, .3): c.ink([(8, y), (15, y)], .025, SOFT, alpha=.5, dry=0)
    c.outline(lid, .06, color=SOFT)
    c.glow(7, 12, 16, "#ffcf70", .4)


def background(c):
    r = c.rng
    c.wash(rect(-10, 0, 100, 46), "#e9c581", to="#f0d7a0", dir=(0, 1), wob=0, edge=0, cell=5, mottle=.35)
    # Lyset går fra varmt ved stua til kaldt ved ytterdøra
    c.wash(rect(58, -8, 50, 66), "#c3d0cf", soft=6, alpha=.68, wob=0, tide=.05, edge=0)
    c.glow(7, 12, 26, "#ffcf7a", .35)
    # Brystpanel i dempet grønt
    n = 50
    for i in range(n):
        x = -10 + i * 2; col = mix(mix("#7d9a7c", OCHRE, .3), "#6e8a94", np.clip((x - 45) / 30, 0, .75))
        c.wash(rect(x, 0, 2, 7.6), mix(col, INK, r.uniform(0, .1)), wob=0, mottle=.3, edge=.25)
        c.ink([(x, 0), (x, 7.5)], .05, SOFT, dry=.4, alpha=.75)
    c.wash(rect(-10, 0, 100, 1.1), mix(WOOD_LO, OCHRE, .15), wob=0); c.ink([(-10, 1.15), (90, 1.15)], .06, SOFT)
    tibeb(c, -10, 7.6, 100, 1.2, pale=.42, line=.05)
    # Engler langs taket, som i etiopiske kirker
    c.wash(rect(-10, 23.2, 100, 4.6), mix("#e6c078", RED, .12), wob=0, mottle=.4)
    for y in (23.2, 27.8): c.ink([(-10, y), (90, y)], .07, SOFT); c.ink([(-10, y + .22), (90, y + .22)], .05, mix(RED, OCHRE, .3))
    for i in range(17): face(c, -7 + i * 5.9, 25.4, 1.25, skin=mix(SKIN, OCHRE, .2), halo=mix(GOLD, OCHRE, .3), wings=mix((BLUE, RED, GREEN)[i % 3], OCHRE, .35), line=.05, ink=SOFT, look=[-1, 0, 1][i % 3] * .9)
    for x in np.arange(-10, 90, 9): c.shape(rect(x, 27.9, 1.6, 19), mix(WOOD, OCHRE, .3), .06, True, ink=SOFT)
    # Fukt og slitasje bak klærne
    for x in np.arange(33, 55, 2.6): c.wash(sp((x, 9), (x + .5, 13), (x + 1.4, 12), (x + 1.2, 9)), "#a9a58c", glaze=True, soft=.4, alpha=.35, wob=0)
    # Speil over kommoden
    fr = ellipse(23.3, 15.6, 3.1, 4.4); c.shape(fr, mix(GOLD, OCHRE, .3), .07, ink=SOFT)
    c.shape(ellipse(23.3, 15.6, 2.5, 3.8), "#c3d0c8", .05, ink=SOFT, to="#e9e2c4")
    with inside(c, ellipse(23.3, 15.6, 2.5, 3.8)):
        for a in (0, 1.3, 1.9): c.ink([(21 + a, 12), (24.4 + a, 19)], .3 if a else .7, "#f4f1e2", dry=.5, alpha=.6)
    for i in range(20):
        a = i * math.tau / 20; c.wash(ellipse(23.3 + 2.8 * math.cos(a), 15.6 + 4.1 * math.sin(a), .16, n=12), (RED, GREEN)[i % 2], wob=0, tide=0)
    # Familiebilde med store øyne
    c.shape(rect(27.4, 13.6, 3, 4.4), mix(WOOD_LO, OCHRE, .15), .06, True, ink=SOFT); c.shape(rect(27.75, 13.95, 2.3, 3.7), "#efdcb2", .04, True, ink=SOFT)
    with inside(c, rect(27.75, 13.95, 2.3, 3.7)):
        for x, y, q, col in ((28.4, 14.2, .75, GREEN), (29.5, 14, .7, RED), (28.95, 13.6, .5, PAPER)): c.shape(sp((x - q, y - .6), (x - q * .8, y + .7), (x, y + 1.2), (x + q * .8, y + .7), (x + q, y - .6)), mix(col, OCHRE, .2), .035, ink=SOFT)
        for x, y, q in ((28.4, 16, .5), (29.5, 15.8, .46), (28.95, 14.95, .36)): face(c, x, y, q, halo=mix(GOLD, OCHRE, .5), line=.03, ink=SOFT)
    c.ink([(27.9, 18), (28.9, 19.1), (29.9, 18)], .05, SOFT, dry=0)
    # Åpninger med karm
    frame = mix(WOOD, OCHRE, .25)
    for x, y, w, h, b in ((3, 0, 12, 22, 1.1), (59, 10, 7, 11, .8), (69, 0, 10, 21.9, .9)):
        for q in (rect(x - b, y - (b if y else 0), b, h + b * (2 if y else 1)), rect(x + w, y - (b if y else 0), b, h + b * (2 if y else 1)), rect(x - b * 1.3, y + h, w + 2.6 * b, b * 1.15)):
            c.shape(q, frame, .065, True, ink=SOFT, mottle=.4)
        c.ink([(x - b * .5, y + .3), (x - b * .5, y + h)], .04, SOFT, alpha=.6); c.ink([(x + w + b * .5, y + .3), (x + w + b * .5, y + h)], .04, SOFT, alpha=.6)
    cross(c, 9, 22.6, .45, mix(GOLD, OCHRE, .2), .035, SOFT)
    c.shape(rect(57.6, 9, 9.8, .75), mix(frame, PAPER, .3), .065, True, ink=SOFT)
    for q in (rect(3, 0, 12, 22), rect(59, 10, 7, 11), rect(69, 0, 10, 21.9)): c.erase(q)
    # Sprosser og frost i vinduet
    c.wash(rect(59, 10, 7, 11), "#dbe9ef", alpha=.13, wob=0, edge=0, tide=0)
    for q in ([(59.1, 10.1), (59.2, 13.4), (60.4, 11.6), (63, 10.8), (65.9, 10.1)], [(65.9, 21), (65.9, 18), (64.6, 19.6), (62.8, 20.9)]): c.wash(spline(q, True), "#f4f9fa", soft=.35, alpha=.85, wob=0, tide=0)
    for _ in range(26):
        x, y = r.uniform(59.2, 62), 10.2 + r.exponential(.9); a = r.uniform(.2, 1.4)
        if y < 20: c.ink([(x, y), (x + math.cos(a) * .8, y + math.sin(a) * .8)], .05, "#ffffff", dry=0, alpha=.75)
    for q in (rect(62.3, 10, .4, 11), rect(59, 15.3, 7, .4)): c.shape(q, mix(frame, PAPER, .35), .05, True, ink=SOFT)
    c.ink([(3, 0), (3, 22), (15, 22), (15, 0)], .06, SOFT); c.ink([(69, 0), (69, 21.9), (79, 21.9), (79, 0)], .06, SOFT); c.outline(rect(59, 10, 7, 11), .06, True, color=SOFT)


def floor(c):
    """Gulvet sett ovenfra. y = 0 er nærmest kameraet."""
    n = 14
    for i in range(n):
        y = 33 * i / n; x = -10 - c.rng.uniform(0, 12)
        while x < 90:
            w = c.rng.uniform(14, 24); t = np.clip((x + w / 2 - 38) / 34, 0, 1)
            c.wash(rect(x, y, w, 33 / n), mix(mix("#a8683c", "#c18a55", c.rng.random()), "#6f7d86", t * .62), wob=.01, mottle=.45, edge=.25)
            for _ in range(3):
                u, x1 = y + c.rng.uniform(.3, 2), x + c.rng.uniform(.5, w * .6); c.ink([(x1, u), (x1 + 3, u + .12), (x1 + 6, u)], .05, WOOD_LO, dry=.2, alpha=.45, smooth=True)
            c.ink([(x, y), (x, y + 33 / n)], .07, SOFT, dry=.2); x += w
        c.ink([(-10, y), (90, y)], .08, INK, dry=.4, alpha=.85)
    c.glow(9, 27, 22, "#ffc766", .3, 14)
    c.wash(sp((69, 34), (79, 34), (83, 20), (78, 10), (70, 11), (66, 22)), "#cfe2ec", soft=2, alpha=.45, wob=0, tide=0)


def rug(c):
    """Lang rye i røde og gylne striper, med frynser."""
    c.wash(rect(.6, .15, 26.8, 6.7), "#a5352a", mottle=.4)
    for x0 in (.6, 25.2): tibeb_v(c, x0, .15, 2.2, 6.7)
    for x in np.arange(4.4, 24.5, 4):
        for w, col in ((2.3, GOLD), (1.7, CREAM), (1.1, GREEN)):
            c.wash(np.float32([(x + 1.4 - w * .75, 3.5), (x + 1.4, 3.5 + w * 1.15), (x + 1.4 + w * .75, 3.5), (x + 1.4, 3.5 - w * 1.15)]), col, wob=.03)
        star(c, x + 1.4, 3.5, .8, GOLD_HI)
    for y in (.55, 6.45): c.ink([(2.8, y), (25.2, y)], .16, GOLD, dry=.2)
    for y in np.arange(.4, 6.8, .24): c.ink([(.6, y), (27.4, y)], .03, INK, dry=0, alpha=.22)
    for y in np.arange(.35, 6.8, .4):
        for x, s in ((.6, -1), (27.4, 1)): c.ink([(x, y), (x + s * .55, y + c.rng.uniform(-.12, .12))], .08, CREAM, dry=0)
    c.outline(rect(.6, .15, 26.8, 6.7), .1, True)


def tibeb_v(c, x, y, w, h):
    n = max(1, round(h / w))
    c.wash(rect(x, y, w, h), GREEN_LO, wob=0)
    for i in range(n):
        m = y + h * (i + .5) / n; q = h / n * .42
        for k, col in ((1, GOLD), (.62, RED), (.3, PAPER)): c.wash(np.float32([(x + w / 2 - q * k, m), (x + w / 2, m + q * k), (x + w / 2 + q * k, m), (x + w / 2, m - q * k)]), col, wob=0)


def doormat(c):
    c.wash(rect(.1, .1, 10.8, 4.8), "#8b6a3d", to="#6f5638", mottle=.6)
    for _ in range(420):
        x, y = c.rng.uniform(.2, 10.8), c.rng.uniform(.2, 4.8); c.ink([(x, y), (x + c.rng.uniform(-.15, .15), y + .25)], .04, (WOOD_LO, "#c8a263")[int(c.rng.integers(2))], dry=0, alpha=.7)
    for x in (2.6, 5.5, 8.4):  # ruter, ikke kors: ingen skal tråkke på et kors
        for q, col in ((1.5, "#3b2a20"), (1, "#a3392c"), (.5, "#3b2a20")): c.wash(np.float32([(x - q, 2.5), (x, 2.5 + q), (x + q, 2.5), (x, 2.5 - q)]), col, wob=.03)
    c.outline(rect(.1, .1, 10.8, 4.8), .1, True)
    for x, y, q in ((8.6, 3.8, 1.3), (2, 4.2, 1), (6.2, 4.4, .8)): snow_cap(c, sp((x - q, y - .2), (x - q * .3, y + .35), (x + q * .6, y + .3), (x + q, y - .1), (x, y - .4)), .04)


def puddle(c):
    """Smeltevannet, sett ovenfra. Det speiler vinduet og klærne over."""
    P = sp((.5, 6.6), (2.2, 9.6), (6.4, 10.2), (9.5, 11.7), (14, 10.6), (18.8, 11.5), (22, 8.6), (22.5, 5), (19.6, 2), (15.6, 2.7), (12, .7), (7.5, 1.2), (4.4, 2.6), (1.6, 3.4))
    c.wash(P, "#6b97a8", to="#2f5a72", mottle=.5, cell=3, alpha=.9, tide=.35)
    with inside(c, P):
        c.wash(P + np.float32([(.5, .45)]), "#a9cbd2", soft=.7, alpha=.35, wob=0)
        for x, w, col in ((4, 2.4, "#8a2f2b"), (8.6, 2.2, "#23323f"), (12.6, 1.8, MUSTARD), (16, 1.4, PAPER)): c.wash(sp((x, 4), (x + .2, 9.6), (x + w, 9.8), (x + w + .4, 4.4)), col, soft=.4, alpha=.32, wob=.1)
        for cx, cy in ((6, 6), (12.6, 5.2), (18.4, 7)):
            for k in (.7, 1.5, 2.4): c.ink(ellipse(cx, cy, k, k * .8, 200, 505), .07, "#e6f1f2", taper=(.1, .1), dry=.4, alpha=.8)
        for _ in range(24):
            x, y = c.rng.uniform(1, 21), c.rng.uniform(1.5, 10.5); c.ink([(x, y), (x + c.rng.uniform(.8, 2.4), y + .06)], .06, "#f1f7f7", dry=.5, alpha=.7, taper=(.1, .1))
    c.outline(P, .11, dry=.4); c.ink((P + (P.mean(0) - P) * .035)[8:90], .05, "#eaf3f3", alpha=.8)
    for x, y, q in ((3.4, 8.6, 1.1), (19.6, 4, 1.3), (11, 9.9, .9), (15, 3.6, .7)):
        snow_cap(c, sp((x - q, y - .1), (x - q * .5, y + q * .5), (x + q * .3, y + q * .55), (x + q, y + .1), (x + q * .3, y - q * .35)), .06)
    for x, y, q in ((1.1, 1.3, .5), (20.8, .8, .45), (5.6, 11.4, .4), (17.2, .7, .3)):
        p = ellipse(x, y, q, q * .8); c.wash(p, "#6b97a8", alpha=.9); c.outline(p, .07)


# ---------- Dører og møbler ----------

def frontdoor(c):
    """Ytterdøra. Den slutter 2,6 enheter over gulvet, og der kryper hun ut."""
    # Tegnet i 10 x 19,3 og strukket litt, så karmen skjuler kantene også når kameraet står på skrå
    c.w, c.h, c.sx, c.sy = 10, 19.3, c.W / 10, c.H / 19.3
    planks(c, .05, .05, 9.9, 19.2, 6, "#94302a", .06)
    c.shape(rect(1.2, 1.4, 7.6, 5.6), "#a93a2e", .08, True); c.outline(rect(1.55, 1.75, 6.9, 4.9), .045, True, color=RED_LO)
    cross(c, 5, 4.2, 2.1, GOLD, .06)
    # Brevsprekk
    c.shape(rect(2.8, 8, 4.4, 1.1), GOLD, .07, True); c.shape(rect(3.2, 8.3, 3.6, .45), CLAY, .05, True)
    # Rundt vindu med kors av smijern
    q = ellipse(5, 14.3, 2.7); c.shape(q, WOOD, .09); c.erase(ellipse(5, 14.3, 2.1)); c.wash(ellipse(5, 14.3, 2.1), "#dbe9ef", alpha=.16, wob=0, edge=0, tide=0)
    c.wash(np.vstack([ellipse(5, 14.3, 2.1, None, 195, 345), ellipse(5, 14.9, 1.9, 1.9, 200, 340)[::-1]]), "#f3f8f9", soft=.12, alpha=.95, wob=0, tide=0)
    c.outline(ellipse(5, 14.3, 2.1), .07)
    for a in (0, 90): c.ink([(5 - 2.1 * math.cos(math.radians(a)), 14.3 - 2.1 * math.sin(math.radians(a))), (5 + 2.1 * math.cos(math.radians(a)), 14.3 + 2.1 * math.sin(math.radians(a)))], .2, CLAY, dry=0)
    c.shape(ellipse(5, 14.3, .42), GOLD, .05)
    for i in range(16):
        a = i * math.tau / 16; c.wash(ellipse(5 + 2.4 * math.cos(a), 14.3 + 2.4 * math.sin(a), .12, n=10), GOLD, wob=0, tide=0)
    # Håndtak, lås og hengsler
    c.shape(rect(.75, 9.8, .9, 2.6), GOLD, .06, True); c.ink([(1.2, 11.6), (2.7, 11.5)], .42, INK, dry=0, taper=(1, .8)); c.ink([(1.2, 11.6), (2.62, 11.5)], .28, GOLD_HI, dry=0, taper=(1, .8)); c.wash(ellipse(1.2, 10.4, .15), INK, wob=0)
    for y in (2.2, 17): 
        c.ink([(9.9, y), (7.2, y)], .36, CLAY, taper=(1, .7), dry=.1)
        for s in (-1, 1): c.ink([(7.4, y), (6.9, y + s * .25), (6.7, y + s * .6), (7.1, y + s * .7)], .2, CLAY, taper=(1, .3), dry=0, smooth=True)
        c.wash([ellipse(x, y, .08) for x in (9.4, 8.6, 7.8)], GOLD, wob=0)
    # Børstelist nederst, med rim
    c.shape(rect(.05, .05, 9.9, .55), WOOD_LO, .07, True)
    for x in np.arange(.2, 9.9, .16): c.ink([(x, .55), (x + c.rng.uniform(-.05, .05), .05)], .05, "#e9f1f3", dry=0, alpha=.6)
    for x, y in ((.05, .6), (9.4, .6)): c.wash(sp((x, y), (x + .2, y + 2.6), (x + .5, y + .8), (x + .6, y)), SNOW, soft=.15, alpha=.6, wob=0, tide=0)
    c.outline(rect(.05, .05, 9.9, 19.2), .1, True)


def curtain(c):
    """Forheng i døråpningen mot stua, samlet med et bånd."""
    P = spline([(.2, 21.8), (5.8, 21.8), (5.5, 16), (3.2, 9.6), (3.6, 5), (4.6, .3), (.3, .3), (.35, 8)], True); P[:, 0] = np.clip(P[:, 0], .1, 5.9); P[:, 1] = np.clip(P[:, 1], .1, 21.9)
    solid(c, P, "#f2e6cd", SHADE, shade=.7, d=.7)
    with inside(c, P):
        for x in (.9, 1.8, 2.8, 3.9): c.wash(sp((x, 22), (x + .6, 21.6), (1.5 + x * .42, 10), (1.2 + x * .4, 9.6)), SHADE, glaze=True, soft=.25, alpha=.55, wob=.05)
        for x in (.9, 2, 3.2): c.wash(sp((1 + x * .42, 9), (1.3 + x * .45, 9), (x + .8, .1), (x, .1)), SHADE, glaze=True, soft=.2, alpha=.55, wob=.05)
        tibeb(c, -.1, 1.1, 6, 1.9); tibeb(c, -.1, 19.2, 6.2, 1)
    folds(c, [[(x, 21.5), (x * .95, 16), (1.1 + x * .45, 10)] for x in (.8, 1.7, 2.7, 3.8, 4.8)] + [[(1 + x * .45, 9), (.6 + x * .8, 4), (x + .4, .5)] for x in (.4, 1.4, 2.4, 3.4)], .05)
    band = sp((.5, 9), (.45, 10.1), (2, 10.4), (3.6, 10), (3.6, 8.9), (2, 9.2)); c.shape(band, RED, .08); c.ink([(.6, 9.6), (2, 9.85), (3.5, 9.5)], .12, GOLD, dry=0, smooth=True)
    c.ink([(3.3, 9.2), (3.7, 7.8), (3.5, 6.6)], .14, GOLD, dry=.2, smooth=True)
    c.outline(P, .085)


def dresser(c):
    """Kommode med malte skuffer. Overkanten er flat, så hun kan stå på den."""
    for x in (.6, 10.2): solid(c, np.float32([(x, 0.05), (x + .9, .05), (x + 1.2, 1.4), (x - .2, 1.4)]), WOOD_LO, INK); c.outline(np.float32([(x, 0.05), (x + .9, .05), (x + 1.2, 1.4), (x - .2, 1.4)]), .08, True)
    b = rect(.35, 1.2, 11.3, 6.7); planks(c, .35, 1.2, 11.3, 6.7, 3, "#8a4a2c", .0001, vertical=False); c.outline(b, .09, True)
    tibeb(c, .4, 7.05, 11.2, .75)
    for y in (1.55, 4.3):
        for x in (.8, 6.15):
            q = rect(x, y, 5.05, 2.4); solid(c, q, "#b8763f", WOOD_LO, d=.3); c.outline(q, .075, True); c.outline(rect(x + .25, y + .25, 4.55, 1.9), .04, True, color=WOOD_LO)
            m = x + 2.52
            for s in (-1, 1):
                leaf = sp((m + s * .5, y + 1.2), (m + s * 1.1, y + 1.65), (m + s * 1.9, y + 1.3), (m + s * 1.1, y + .8)); c.wash(leaf, (GREEN, RED)[int(y > 3)], wob=.01); c.outline(leaf, .035)
            c.shape(ellipse(m, y + 1.2, .34), GOLD, .06); c.ink([(m + .05, y + 1.35), (m + .18, y + 1.25)], .06, GOLD_HI, dry=0)
    solid(c, rect(.05, 7.85, 11.9, .7), "#c98b50", WOOD_LO, d=.2); c.outline(rect(.05, 7.85, 11.9, .7), .09, True)


def bowl(c):
    """Skål med nøkler og en kvist."""
    for x, y, a in ((1.2, 1.5, .5), (1.9, 1.6, -.4)):
        c.outline(ellipse(x, y + .35, .3), .09, color=GOLD, dry=0); c.ink([(x, y), (x + a, y - .6)], .14, GOLD, dry=0)
    p = lathe(1.5, .04, [(.6, 0), (.65, .15), (1.15, .8), (1.42, 1.35)]); solid(c, p, PAPER, SHADE, d=.25)
    with inside(c, p): c.wash(rect(0, .85, 3, .32), RED); c.wash(rect(0, 1.2, 3, .1), GOLD); c.wash([ellipse(.3 + i * .4, 1.01, .1) for i in range(7)], GOLD_HI, wob=0)
    c.outline(p, .07)


def lantern(c):
    """Lykt med levende lys."""
    c.outline(ellipse(1.1, 4, .55, .5), .09, dry=0)
    c.shape(np.float32([(.35, 3.1), (1.85, 3.1), (1.35, 3.75), (.85, 3.75)]), CLAY, .07, True)
    c.wash(rect(.3, .5, 1.6, 2.6), "#f3c869", alpha=.55, wob=0); c.glow(1.1, 1.8, 1.3, "#ffe08a", .7)
    c.shape(rect(.82, .5, .56, 1.1), PAPER, .05, True); c.shape(sp((1.1, 1.65), (.92, 1.95), (1.1, 2.5), (1.27, 1.95)), "#ffb63f", .04)
    for x in (.3, 1.1, 1.9): c.ink([(x, .4), (x, 3.15)], .1, CLAY, dry=0, taper=(1, 1), alpha=1 if x != 1.1 else .5)
    c.shape(rect(.12, .05, 1.96, .45), CLAY, .07, True); c.ink([(.4, .3), (1.8, .3)], .05, GOLD, dry=0)


def hatshelf(c):
    """Hattehylla sett forfra, med utskårne knekter."""
    for x in (1.2, 12.6, 24): solid(c, sp((x, 1.2), (x + .9, 1.2), (x + .75, .5), (x + .35, .06), (x + .1, .5)), WOOD, WOOD_LO, d=.2); c.outline(sp((x, 1.2), (x + .9, 1.2), (x + .75, .5), (x + .35, .06), (x + .1, .5)), .07)
    solid(c, rect(.05, .95, 25.9, .8), "#b87743", WOOD_LO, d=.2); c.outline(rect(.05, .95, 25.9, .8), .09, True)
    for i in range(26):
        x = .5 + i; c.ink([(x, 1.15), (x + .25, 1.5), (x + .5, 1.15)], .05, GOLD, dry=0)


def pegrail(c):
    planks(c, .05, .3, 25.9, 1.1, 1, "#a96c3f", .05, vertical=False); c.outline(rect(.05, .3, 25.9, 1.1), .06, True)
    for i in range(9):
        x = 1.4 + i * 2.9; c.shape(ellipse(x, .85, .3), GOLD, .06); c.ink([(x, .8), (x + .02, .3), (x + .2, .1), (x + .42, .3)], .15, INK, dry=0, smooth=True)


def radiator(c):
    """Panelovn med votter til tørk."""
    solid(c, rect(.05, .5, 8.9, 5.1), "#ecdfc4", SHADE, d=.4)
    for x in np.arange(.75, 8.8, .68): c.ink([(x, .9), (x, 5.1)], .06, INK, dry=.2, alpha=.8); c.ink([(x + .2, 1), (x + .2, 5)], .1, "#fffaf0", dry=.3, alpha=.8)
    c.wash(rect(0, .4, 9, 1.4), "#e08a43", glaze=True, soft=.5, alpha=.5, wob=0)
    for x in (.9, 7.6): c.shape(rect(x, .05, .5, .6), CLAY, .06, True)
    c.outline(rect(.05, .5, 8.9, 5.1), .08, True)
    for x, col, lo in ((1.6, RED, RED_LO), (4.4, RED, RED_LO)):
        q = sp((x, 6.35), (x + 1.7, 6.35), (x + 1.75, 4.6), (x + 1.5, 3.1), (x + .8, 2.7), (x + .1, 3.3), (x, 4.4)); th = sp((x + 1.6, 5.2), (x + 2.3, 4.6), (x + 2.25, 3.9), (x + 1.6, 4.2))
        c.shape(th, col, .07); solid(c, q, col, lo, d=.25)
        with inside(c, q):
            star(c, x + .85, 4.3, .62); c.wash(rect(x - .2, 5.5, 2.3, .22), PAPER, wob=0)
            for i in range(9): c.ink([(x + .05 + i * .21, 5.8), (x + .05 + i * .21, 6.4)], .05, PAPER, dry=0)
        c.outline(q, .075)


def star(c, x, y, r, col=PAPER):
    """Åttebladsrose, som på norske votter."""
    for i in range(8):
        a = i * math.tau / 8 + math.tau / 16; b = a + .38; d = a - .38
        c.wash(np.float32([(x + .12 * r * math.cos(a), y + .12 * r * math.sin(a)), (x + r * .62 * math.cos(b), y + r * .62 * math.sin(b)), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * .62 * math.cos(d), y + r * .62 * math.sin(d))]), col, wob=0, tide=0, mottle=.1)


def skis(c):
    """Ski, staver, spade og paraply i en krukke."""
    for x, dx, col in ((1.2, .5, RED), (2.1, .75, RED)):
        q = [(x, 1), (x + dx * .6, 9), (x + dx, 16), (x + dx + .15, 17.2), (x + dx + .75, 17.85)]
        c.ink(q, .62, INK, dry=0, smooth=True, taper=(.9, .3)); c.ink(q, .46, col, dry=.1, smooth=True, taper=(.9, .3)); c.ink([(x + .04, 2), (x + dx * .6 + .04, 9), (x + dx + .03, 15.6)], .1, GOLD_HI, dry=0, smooth=True)
        c.ink([(x + dx * .5 - .3, 7.6), (x + dx * .5 + .4, 7.6)], .5, CLAY, dry=0, taper=(1, 1))
    for x in (3.1, 3.5):
        c.ink([(x, 1), (x + .35, 13.6)], .15, CLAY, dry=0, taper=(1, 1)); c.ink([(x + .33, 12.4), (x + .36, 13.8)], .34, WOOD_LO, dry=0, taper=(.8, .8)); c.outline(ellipse(x + .3, 13.1, .35, .6), .05, dry=0)
    # Snøspade
    c.ink([(4.4, 2), (4.9, 11.4)], .34, INK, dry=0, taper=(1, 1)); c.ink([(4.4, 2), (4.9, 11.4)], .22, WOOD, dry=.1, taper=(1, 1))
    q = sp((3.9, 11.2), (3.8, 14.2), (4.2, 15), (5.6, 15), (5.95, 14.2), (5.9, 11.2)); solid(c, q, TEAL, GREEN_LO, d=.3); folds(c, [[(4.4, 11.6), (4.5, 14.3)], [(5.3, 11.6), (5.35, 14.3)]]); c.outline(q, .085)
    snow_cap(c, sp((4, 14.5), (4.3, 15.4), (5.2, 15.5), (5.85, 14.6), (5, 14.2)))
    p = lathe(3, .05, [(1.2, 0), (1.9, .9), (2.25, 2.6), (1.7, 4.2), (1.75, 4.7), (2.05, 5)]); solid(c, p, "#a8512f", RED_LO, d=.6, light="#d98a4a")
    with inside(c, p):
        tibeb(c, .4, 2, 5.2, .9)
        for x in np.arange(.6, 5.6, .5): c.ink([(x, 3.4), (x + .25, 3.8), (x + .5, 3.4)], .07, GOLD, dry=0)
    c.outline(p, .095)


def lamp(c):
    """Taklampe flettet som en kurv."""
    c.ink([(3, 12), (3, 4.5)], .13, CLAY, dry=0, taper=(1, 1))
    p = sp((.15, .7), (.5, 2.1), (1.8, 3.9), (3, 4.6), (4.2, 3.9), (5.5, 2.1), (5.85, .7), (3, .25)); solid(c, p, "#e6b454", WOOD, d=.4, light=GOLD_HI)
    with inside(c, p):
        for y, col, n in ((.75, RED, 12), (2.05, GREEN, 9)): c.wash([np.float32([(6 * i / n, y), (6 * (i + .5) / n, y + .95), (6 * (i + 1) / n, y)]) for i in range(n)], col, wob=.01)
        for y in np.arange(.4, 4.5, .26): c.ink([(0, y), (3, y - .14), (6, y)], .03, INK, dry=0, alpha=.55, smooth=True)
        c.glow(3, .4, 3, "#fff0b0", .6)
    c.outline(p, .09); c.wash(ellipse(3, .55, 2.3, .28), "#fff3c4", soft=.08, wob=0, tide=0)


# ---------- Klærne ----------

def garment(w, h, sh=.22, flare=.06, waist=.0, hem=.0):
    """Kåpe på knagg: kropp og to ermer. Gir (kropp, venstre erme, høyre erme)."""
    m = w / 2; b = w * .27
    body = spline([(m - .35, h - .06), (m - b, h - h * .07), (m - b * 1.02, h * .62), (m - b * (1 - waist), h * .45), (m - b * (1 + flare * 4), .12 + hem), (m, .06), (m + b * (1 + flare * 4), .12 + hem), (m + b * (1 - waist), h * .45), (m + b * 1.02, h * .62), (m + b, h - h * .07), (m + .35, h - .06)], True)
    body[:, 1] = np.maximum(body[:, 1], .1)
    arm = lambda s: spline([(m + s * b * .7, h - h * .05), (m + s * b * 1.25, h - h * .12), (m + s * (w / 2 - .25), h * .55), (m + s * (w / 2 - .08), h * sh + .1), (m + s * (w / 2 - .5 - w * .09), h * sh - .05), (m + s * b * 1.0, h * .55), (m + s * b * .8, h * .75)], True)
    return body, arm(-1), arm(1)


def loop(c, x, y):
    c.ink([(x - .25, y - .5), (x, y - .06), (x + .25, y - .5)], .1, INK, dry=0, smooth=True)


def coat_wool(c):
    """Pappas lange ullfrakk."""
    b, l, r = garment(8, 15, .3, .05, .06)
    for a in (l, r):
        solid(c, a, "#46505c", COAL, d=.4); folds(c, [[(a[:, 0].mean() - .3, 9), (a[:, 0].mean() + .2, 8.4), (a[:, 0].mean() + .5, 8.7)]])
        c.outline(a, .09)
    solid(c, b, "#4d5966", COAL, d=.7, light="#74828d")
    with inside(c, b):
        for x in (2.6, 4.9): c.wash(sp((x, 8), (x + .5, 8), (x + .7, 0), (x - .1, 0)), COAL, glaze=True, soft=.25, alpha=.6)
        for _ in range(150):
            x, y = c.rng.uniform(1.4, 6.6), c.rng.uniform(.2, 14.6); c.ink([(x, y), (x + .22, y + .14)], .03, "#8d99a3", dry=0, alpha=.5)
    for s in (-1, 1):
        q = np.float32([(4, 9), (4 + s * 1.5, 11.6), (4 + s * 1.1, 12.1), (4 + s * 1.5, 12.6), (4 + s * .9, 14.5), (4 + s * .2, 14.2)]); c.shape(q, "#3d4753", .07, True)
    c.ink([(4.05, 9), (4.1, .2)], .08); folds(c, [[(2.4, 7), (2.3, 3), (2, .5)], [(5.6, 6), (5.9, 2.6), (5.8, .5)], [(3.2, 3), (3.1, .4)]])
    for y in (8.2, 6.2, 4.2): c.shape(ellipse(4.55, y, .26), GOLD, .05)
    for x in (2.1, 4.9): c.shape(np.float32([(x, 5.2), (x + 1.3, 5.3), (x + 1.3, 5.9), (x, 5.8)]), "#3d4753", .06, True)
    c.outline(b, .095); loop(c, 4, 15)


def puffer(c):
    """Rød boblejakke med hette. Vattrenner som steg."""
    b, l, r = garment(9, 10.6, .28, .03)
    for a in (l, r):
        solid(c, a, "#b0302a", RED_LO, d=.4, light="#d85a40")
        with inside(c, a):
            x0, x1 = a[:, 0].min(), a[:, 0].max()
            for y in np.arange(3.6, 10, 1.15): c.ink([(x0, y), ((x0 + x1) / 2, y - .35), (x1, y)], .075, INK, dry=.1, smooth=True)
        c.outline(a, .09)
    solid(c, b, "#b83029", RED_LO, d=.6)
    with inside(c, b):
        for y in np.arange(.2, 10, 1.45):
            c.wash(sp((2.4, y + .75), (4.3, y + .6), (4.3, y + 1.1), (2.6, y + 1.2)), "#e07050", soft=.18, alpha=.55, wob=0); c.wash(sp((4.8, y + .7), (6.8, y + .7), (6.7, y + 1.2), (4.8, y + 1.1)), "#e8805a", soft=.18, alpha=.6, wob=0)
            for x0, x1 in ((1, 4.5), (4.5, 8)): c.ink([(x0, y + .1), ((x0 + x1) / 2, y - .22), (x1, y + .05)], .085, INK, dry=.1, smooth=True)
            for x in (2.7, 3.6, 5.4, 6.3): c.ink([(x, y), (x + .1, y + .4)], .04, INK, dry=0)
    c.ink([(4.5, .1), (4.5, 9)], .2, INK, dry=0, taper=(1, 1)); c.ink([(4.5, .2), (4.5, 9)], .09, GOLD, dry=.4, taper=(1, 1))
    q = sp((2.7, 8.4), (2.5, 9.6), (3.4, 10.5), (5.6, 10.5), (6.5, 9.6), (6.3, 8.4), (4.5, 7.9)); c.shape(q, "#8f2522", .085); c.shape(sp((3.3, 8.7), (3.3, 9.6), (4.5, 10.1), (5.7, 9.6), (5.7, 8.7), (4.5, 8.4)), "#4c1417", .06)
    for i in range(44):
        a = math.pi * (-.12 + 1.24 * i / 43); x, y = 4.5 + 1.95 * math.cos(a), 8.9 + 1.25 * math.sin(a); c.ink([(x, y), (x + .42 * math.cos(a) + c.rng.uniform(-.12, .12), min(10.5, y + .4 * math.sin(a)))], .1, (CREAM, "#c9a878", WOOD)[i % 3], dry=0, taper=(1, .1))
    c.outline(b, .095); loop(c, 4.5, 10.6)


def snowsuit(c):
    """Barnedress i gult og grønt."""
    for s in (-1, 1):
        a = sp((3.3 + s * 1, 10.4), (3.3 + s * 2, 9.6), (3.3 + s * 2.9, 6.4), (3.3 + s * 2.95, 5.2), (3.3 + s * 2.1, 5.1), (3.3 + s * 1.5, 7)); solid(c, a, MUSTARD, WOOD, d=.3); c.outline(a, .085)
        q = sp((3.3 + s * 2.95, 5.3), (3.3 + s * 3, 4.2), (3.3 + s * 2.3, 3.8), (3.3 + s * 1.95, 4.4), (3.3 + s * 2.05, 5.3)); c.shape(q, GREEN, .075)
    b = sp((2.6, 11), (1.6, 10.2), (1.5, 6.5), (1.1, 3.6), (.9, .7), (1.2, .1), (2.6, .1), (2.95, .8), (3.3, 4), (3.65, .8), (4, .1), (5.4, .1), (5.7, .7), (5.5, 3.6), (5.1, 6.5), (5, 10.2), (4, 11)); solid(c, b, MUSTARD, WOOD, d=.45, light=GOLD_HI)
    with inside(c, b):
        c.wash(sp((1, 8.6), (3.3, 8.2), (5.8, 8.6), (5.8, 12), (1, 12)), GREEN); tibeb(c, .8, 7.6, 5, .7)
        for x in (.8, 3.7): c.wash(rect(x, 2.1, 2.2, 1.6), GREEN, wob=.03)
        c.wash(rect(0, 0, 7, .6), CLAY)
        c.wash(rect(0, .95, 7, .3), "#f2efe2", tide=0)
    folds(c, [[(1.7, 5.4), (2.4, 5), (3, 5.2)], [(4.9, 5.6), (4.2, 5.1)], [(1.7, 1.7), (2.3, 1.5)], [(4.3, 1.7), (4.9, 1.5)], [(3.3, 4), (3.3, 4.8)]]); c.ink([(3.3, 4.6), (3.3, 10)], .1, INK, dry=.1); c.shape(ellipse(3.42, 9.4, .16, .24), RED, .04)
    h = sp((2, 10), (2, 11), (2.8, 11.7), (3.8, 11.7), (4.6, 11), (4.6, 10), (3.3, 9.7)); c.shape(h, "#285a49", .08); c.shape(sp((2.5, 10.2), (2.6, 11), (3.3, 11.3), (4, 11), (4.1, 10.2), (3.3, 10)), GREEN_LO, .05)
    c.outline(b, .095); loop(c, 3.3, 11.95)


def raincoat(c):
    """Bestemors grønne kåpe med rød bord."""
    b, l, r = garment(7.4, 13, .34, .09, .05)
    for a in (l, r):
        solid(c, a, "#386a5a", GREEN_LO, d=.35)
        with inside(c, a): c.wash(rect(a[:, 0].min() - .2, 4.4, 2.4, .8), RED); c.ink([(0, 5.25), (7.4, 5.25)], .09, GOLD, dry=0); c.ink([(0, 4.4), (7.4, 4.4)], .09, GOLD, dry=0)
        c.outline(a, .09)
    solid(c, b, "#3f7462", GREEN_LO, d=.6, light="#6fa088")
    with inside(c, b):
        for x in (2.1, 3.2, 4.6): c.wash(sp((x, 6), (x + .4, 6), (x + .7, 0), (x - .3, 0)), GREEN_LO, glaze=True, soft=.22, alpha=.55)
        tibeb(c, .4, .55, 6.6, 1.3)
        c.wash(rect(1, 6.7, 5.4, .7), RED); c.ink([(1, 7.4), (6.4, 7.4)], .07, GOLD, dry=0); c.ink([(1, 6.7), (6.4, 6.7)], .07, GOLD, dry=0)
    c.ink([(3.7, 12), (3.75, 2)], .08); c.shape(rect(3.2, 6.55, 1, 1), GOLD, .06, True)
    folds(c, [[(2.5, 6.4), (2.2, 4), (1.9, 2.1)], [(4.8, 6.4), (5.3, 4), (5.4, 2.1)], [(3.1, 6.3), (3, 4)]])
    q = sp((2.4, 11.6), (2.6, 12.9), (4.8, 12.9), (5, 11.6), (3.7, 10.9)); c.shape(q, RED, .08); c.ink([(2.6, 11.7), (3.7, 11.2), (4.8, 11.7)], .07, GOLD, dry=0, smooth=True)
    for y in (10, 8.6): c.shape(ellipse(4, y, .2), GOLD, .045)
    c.outline(b, .095); loop(c, 3.7, 13)


def netela(c):
    """Hvit netela som henger dobbelt over knaggen."""
    back = np.float32([(1.6, 13.6), (4.4, 13.2), (4.9, 3.2), (2.2, 3)]); c.wash(back, "#d9d5c6", wob=.03)
    with inside(c, back): tibeb(c, 1.6, 3.7, 3.6, 1)
    c.outline(back, .07, True)
    P = sp((2.2, 13.9), (1.2, 13), (.7, 8), (.25, .9), (.3, .75), (1.8, .95), (3.6, .75), (3.7, .9), (3.5, 7), (3.3, 13)); solid(c, P, PAPER, SHADE, d=.45, shade=.75)
    with inside(c, P):
        for x in (1.2, 2.3): c.wash(sp((x + .5, 13), (x + .8, 13), (x + .5, 1), (x - .2, 1)), SHADE, glaze=True, soft=.2, alpha=.6)
        tibeb(c, .1, 1.5, 3.7, 1.5)
        for y, col in ((3.4, RED), (3.7, GOLD), (3.95, GREEN)): c.ink([(0, y), (4, y)], .1, col, dry=0)
    folds(c, [[(2, 13.3), (1.6, 9), (1.3, 4.2)], [(2.6, 13.2), (2.7, 9), (2.6, 5)], [(1.4, 12.4), (1.1, 8.6)]]); c.outline(P, .085)
    for x in np.arange(.4, 3.7, .2): c.ink([(x, .85), (x + c.rng.uniform(-.08, .08), .08)], .06, INK, dry=0)
    for x in np.arange(2.4, 4.9, .22): c.ink([(x, 3.05), (x + .04, 2.45)], .045, INK, dry=0)


def scarf(c):
    """Strikket skjerf ned fra hattehylla. Maskene er store nok til å klatre i."""
    P = spline([(.25, 15.9), (.2, 11), (.45, 6), (.2, 1.1), (2.15, 1.1), (2.3, 6), (2.05, 11), (2.2, 15.9)], True); P[:, 1] = np.clip(P[:, 1], 1, 15.95)
    solid(c, P, "#efe4cc", SHADE, d=.3)
    with inside(c, P):
        for i, y in enumerate(np.arange(1, 16, 2.5)):
            c.wash(rect(0, y, 2.6, 1.25), (RED, GREEN)[i % 2], wob=.02); star(c, 1.25, y + 1.88, .5, (RED, GREEN)[(i + 1) % 2])
            c.wash([np.float32([(u, y + .62), (u + .16, y + .85), (u + .32, y + .62), (u + .16, y + .4)]) for u in np.arange(.2, 2.3, .42)], PAPER, wob=0, tide=0)
        for y in np.arange(1.1, 16, .3):
            for x in np.arange(.15, 2.4, .3): c.ink([(x, y + .2), (x + .15, y), (x + .3, y + .2)], .04, INK, dry=0, alpha=.4)
    c.outline(P, .09)
    for x in np.arange(.35, 2.2, .26): c.ink([(x, 1.1), (x + c.rng.uniform(-.1, .1), .06)], .14, INK, dry=0); c.ink([(x, 1.1), (x, .16)], .08, CREAM, dry=0)


# ---------- På hattehylla ----------

def beanie(c):
    """Strikkelue med dusk."""
    p = sp((.1, .9), (.4, 2.3), (1.7, 3.3), (3, 2.3), (3.3, .9), (3.3, .1), (.1, .1)); p[:, 0] = np.clip(p[:, 0], .06, 3.34); p[:, 1] = np.clip(p[:, 1], .06, 9)
    solid(c, p, BLUE, NIGHT, d=.3)
    with inside(c, p):
        c.wash(rect(0, 1.25, 3.4, .75), PAPER, wob=.01); c.wash([np.float32([(u, 1.62), (u + .2, 1.92), (u + .4, 1.62), (u + .2, 1.32)]) for u in np.arange(.05, 3.4, .48)], RED, wob=0)
        for x in np.arange(.1, 3.4, .22): c.ink([(x, .1), (x, .95)], .06, INK, dry=0, alpha=.7)
        c.ink([(0, 1), (3.4, 1)], .08, dry=0)
    c.outline(p, .08)
    for i in range(70):
        a = c.rng.uniform(0, math.tau); q = .75 * c.rng.random() ** .4; c.ink([(1.7 + q * .4 * math.cos(a), 3.7 + q * .4 * math.sin(a)), (1.7 + q * math.cos(a), 3.7 + q * math.sin(a))], .1, (RED, "#c94a38", RED_LO, INK)[i % 4], dry=0, taper=(1, .1))


def furhat(c):
    """Pelslue med øreklaffer."""
    p = sp((.3, .9), (.5, 2.1), (2.1, 2.7), (3.7, 2.1), (3.9, .9), (2.1, .5)); solid(c, p, "#6b4a38", CLAY, d=.3)
    for i in range(230):
        t = c.rng.uniform(0, 1); a = math.pi * t; q = c.rng.uniform(.72, 1); x, y = 2.1 - 1.75 * q * math.cos(a), .75 + (1.75 * q) * math.sin(a) * (.95)
        c.ink([(x, y), (x - .22 * math.cos(a), min(2.95, y + .25 * math.sin(a) + .04))], .07, ("#8d6a4f", "#4a3228", INK, "#b08d68")[i % 4], dry=0, taper=(1, .1))
    q = sp((.1, .15), (.1, 1.1), (1, 1.45), (2.1, 1.5), (3.2, 1.45), (4.1, 1.1), (4.1, .15), (2.1, .06)); solid(c, q, "#8d6a4f", CLAY, d=.2)
    for i in range(120):
        x, y = c.rng.uniform(.2, 3.9), c.rng.uniform(.1, 1.3); c.ink([(x, y), (x + c.rng.uniform(-.1, .1), y + .2)], .06, ("#c7a680", "#5b3d2d", INK)[i % 3], dry=0, taper=(1, .1), alpha=.85)
    c.outline(q, .07, dry=.5)


def basket(c):
    """Liten mesob som votter og skjerf ligger i."""
    lid = sp((.1, 1.75), (.6, 2.6), (1.8, 3.5), (2.2, 4), (2.6, 3.5), (3.8, 2.6), (4.3, 1.75), (2.2, 1.6)); solid(c, lid, "#e0b767", WOOD, d=.3)
    with inside(c, lid):
        c.wash([np.float32([(4.4 * i / 8, 1.75), (4.4 * (i + .5) / 8, 2.6), (4.4 * (i + 1) / 8, 1.75)]) for i in range(8)], RED, wob=.01)
        for y in np.arange(1.8, 4, .2): c.ink([(0, y), (4.4, y)], .03, INK, dry=0, alpha=.6)
    c.outline(lid, .08); c.shape(ellipse(2.2, 4, .2), RED, .05)
    p = np.float32([(.75, .06), (3.65, .06), (4.1, 1.75), (.3, 1.75)]); solid(c, p, "#d8aa58", WOOD_LO, d=.25)
    with inside(c, p):
        c.wash([np.float32([(4.4 * i / 9, .5), (4.4 * (i + .5) / 9, 1.35), (4.4 * (i + 1) / 9, .5)]) for i in range(9)], GREEN, wob=.01)
        for y in np.arange(.15, 1.7, .2): c.ink([(0, y), (4.4, y)], .03, INK, dry=0, alpha=.6)
    c.outline(p, .08, True)


def blanket(c):
    """Brettet gabi."""
    for i, y in enumerate((.06, .85, 1.6)):
        q = sp((.1, y + .1), (.05, y + .65), (.4, y + .8), (4.9, y + .78), (5.4, y + .6), (5.4, y + .12), (4.9, y)); solid(c, q, PAPER, SHADE, d=.2)
        with inside(c, q):
            for x, col in ((3.7, RED), (4.05, GOLD), (4.4, GREEN)): c.ink([(x, y - .1), (x, y + .9)], .2, col, dry=0, taper=(1, 1))
        c.outline(q, .075)


# ---------- Støvlene ----------

def boot(c, h, col, lo, light, kind):
    """Støvel fra siden med flat, vannrett skaftkant øverst. Tåa peker mot høyre. Lerretet er 3,6 bredt."""
    P = spline([(.35, h - .12), (.4, h * .5), (.3, .9), (.2, .5), (.35, .35), (3.2, .35), (3.5, .62), (3.4, 1.15), (2.75, 1.5), (2.32, 1.9), (2.22, max(h * .64, 2.25)), (2.35, h - .12)], True); P[:, 1] = np.clip(P[:, 1], .3, h - .05)
    solid(c, P, col, lo, d=.32, light=light)
    sole = sp((.12, .1), (.1, .5), (1, .55), (1.4, .42), (3.2, .5), (3.52, .5), (3.5, .12), (2, .06)); sole[:, 1] = np.clip(sole[:, 1], .05, 1)
    if kind == "fur":
        c.ink([(.4, 1.55), (1.4, 1.35), (2.35, 1.9)], .08, dry=0, smooth=True)
        for y in np.linspace(1.75, h - 1.3, 4): c.ink([(1.35, y), (2.25, y + .28)], .16, INK, dry=0); c.ink([(1.4, y + .02), (2.2, y + .27)], .08, GOLD, dry=0); c.wash(ellipse(1.35, y, .1), GOLD_HI, wob=0); 
        c.outline(P, .095)
        cuff = rect(.12, h - 1, 2.5, .95); c.wash(cuff, CREAM, wob=.03)
        for i in range(120):
            x, y = c.rng.uniform(.12, 2.6), c.rng.uniform(h - 1.1, h - .3); c.ink([(x, y), (x + c.rng.uniform(-.08, .08), y + .26)], .06, ("#fff6e2", "#c8b592", SOFT)[i % 3], dry=0, taper=(1, .1), alpha=.9)
        c.outline(sp((.14, h - .9), (.08, h - .3), (.2, h - .06), (2.5, h - .06), (2.64, h - .3), (2.6, h - .95), (1.4, h - 1.08)), .08, dry=.5)
    elif kind == "rubber":
        with inside(c, P): c.wash(rect(0, h - .75, 3, .42), PAPER, wob=.01); c.wash([ellipse(.5 + i * .5, h * .55 + .35 * (i % 2), .17) for i in range(4)], PAPER, wob=0); c.wash([ellipse(.8 + i * .6, 1.05 + .2 * (i % 2), .15) for i in range(4)], PAPER, wob=0)
        c.outline(P, .095)
    else:
        with inside(c, P):
            c.wash(rect(0, h - 1.75, 3, 1), RED); tibeb(c, .1, h - 1.7, 2.5, .9)
        c.ink([(.4, 1.5), (1.4, 1.3), (2.3, 1.85)], .07, dry=0, smooth=True); folds(c, [[(.6, 1.95), (1, 1.8), (1.35, 1.92)]])
        c.outline(P, .095)
    c.wash(sole, CLAY); c.outline(sole, .075)
    for x in np.arange(.4, 3.4, .36): c.ink([(x, .08), (x + .06, .28)], .08, SOFT, dry=0)


def boot_fur(c): boot(c, 3.6, "#8a5535", WOOD_LO, "#b98250", "fur")
def boot_red(c): boot(c, 3, "#b5332a", RED_LO, "#e2745a", "rubber")
def boot_felt(c): boot(c, 3.9, WOOL, COAL, "#a3b1b4", "felt")


def boot_beans(c):
    """Støvelen med de stjålne bønnene i."""
    q = sp((.6, 3.6), (.5, 4.5), (1, 5), (1.3, 5.45), (1.75, 5), (2.3, 4.5), (2.1, 3.6)); solid(c, q, "#c39a5c", WOOD_LO, d=.2); c.outline(q, .075); c.ink([(.8, 4.9), (1.35, 4.75), (1.9, 4.95)], .14, RED, dry=0, smooth=True)
    for x, y in ((.75, 3.95), (1.35, 4.15), (1.95, 3.98)): bean(c, x, y, .3)
    boot(c, 3.9, "#4f6f63", GREEN_LO, "#86a596", "felt")


def bean(c, x, y, r, a=.5):
    ca, sa = math.cos(a), math.sin(a); e = ellipse(0, 0, r, r * .68) @ np.float32([[ca, sa], [-sa, ca]]) + (x, y)
    c.shape(e, "#7a4526", r * .18, to=WOOD_LO); c.ink(np.float32([(-.8 * r, 0), (-.2 * r, .14 * r), (.2 * r, -.14 * r), (.8 * r, 0)]) @ np.float32([[ca, sa], [-sa, ca]]) + (x, y), r * .2, INK, dry=0, smooth=True)


def slippers(c):
    """Små innesko ved kommoden."""
    for x in (.05, 2.05):
        q = sp((x + .05, .35), (x + .1, 1), (x + .7, 1.1), (x + 1.4, .85), (x + 1.9, .5), (x + 1.85, .12), (x + .9, .06), (x + .15, .1)); solid(c, q, "#c9584a", RED_LO, d=.15); c.outline(q, .07); c.ink([(x + .1, .95), (x + .7, 1.02)], .16, CREAM, dry=0); c.shape(ellipse(x + 1.3, .85, .17), GOLD, .04)


def draftsnake(c):
    """Trekkstopper i vevd stoff, skjøvet til side fra døra."""
    P = sp((.15, .7), (.5, 1.45), (3, 1.25), (6, 1.5), (8, 1.3), (8.8, .95), (8.85, .4), (8, .08), (5.6, .2), (3, .06), (.6, .12)); solid(c, P, RED, RED_LO, d=.3)
    with inside(c, P):
        for i, x in enumerate(np.arange(.9, 8, .85)): c.wash(np.float32([(x, 0), (x + .4, 0), (x + .55, 1.7), (x + .15, 1.7)]), (GOLD, PAPER, GREEN)[i % 3], wob=.01)
    c.outline(P, .09)
    for y in (.95, .55): c.shape(ellipse(8.35, y + .05, .12), PAPER, .035); c.wash(ellipse(8.38, y + .05, .05), INK, wob=0)
    c.ink([(.2, .7), (.02, .4), (.06, .2)], .1, GOLD, dry=0)


def snowdrift(c):
    """Snø som har blåst inn under døra."""
    P = np.vstack([spline([(.1, .1), (1.2, .9), (3, .75), (4.8, 1.05), (7, .6), (9, 1.2), (10.9, .1)]), [(10.9, .05), (.1, .05)]]); c.wash(P, "#f7fafa", to="#9fb8c8", mottle=.2, tide=.08)
    c.ink(P[:-2], .06, "#5d7688", dry=.5); folds(c, [[(1.5, .5), (3, .4), (4, .5)], [(7.6, .5), (8.8, .75)]], .04, "#7d98ae")


# ---------- Forgrunnen ----------

def fg_sleeve(c):
    """Mørkt erme og skjerf som henger ned helt foran kameraet."""
    a = sp((-1, 15), (.4, 9), (1, 4.4), (.9, 2.6), (2, 2.1), (3.6, 2.5), (3.9, 4.6), (4.6, 9.4), (6, 15)); solid(c, a, "#3a2723", INK, d=.7, light="#6d4433"); folds(c, [[(1.4, 7.6), (2.4, 7), (3.4, 7.3)], [(1.6, 5.4), (2.6, 5)]], .1); c.outline(a, .16, dry=.5)
    c.shape(sp((3.2, 2.6), (4.6, 2.4), (5, 1.5), (4.4, 1), (3.2, 1.4)), "#5c1b1a", .15)
    q = sp((1.1, 3.3), (.8, 1.6), (1.4, .2), (2.8, .2), (3.6, 1.4), (3.7, 3.3), (2.4, 3.1)); c.shape(q, "#6a201d", .15); star(c, 2.25, 1.6, .85, "#a88a5c"); c.ink([(1, 3), (2.4, 2.8), (3.7, 3)], .35, "#8a6330", dry=.4, smooth=True)
    s = sp((5.6, 15), (5.2, 9), (5.7, 4.2), (8, 4.2), (8.2, 9.4), (8.8, 15)); solid(c, s, "#54201c", INK, d=.5)
    with inside(c, s):
        for y in np.arange(4.8, 15, 2.2): c.ink([(5, y), (9, y + .1)], .5, "#8a6330", dry=.5)
    c.outline(s, .15, dry=.5)
    for x in np.arange(5.9, 8, .4): c.ink([(x, 4.3), (x, 3)], .16, INK, dry=.1)


def fg_boot(c):
    """Mørk støvel i venstre hjørne."""
    P = sp((.2, 6.9), (.5, 4), (.3, 1.6), (.2, .3), (6.2, .15), (6.8, 1), (6.4, 2.2), (4.9, 2.8), (4.2, 3.8), (4.4, 6.9)); solid(c, P, "#33241f", INK, d=.6, light="#6d4a33"); c.outline(P, .16, dry=.5)
    for i in range(60):
        x, y = c.rng.uniform(.1, 4.4), c.rng.uniform(5.7, 6.4); c.ink([(x, y), (x + c.rng.uniform(-.2, .2), y + .55)], .15, ("#5d4636", INK, "#80624a")[i % 3], dry=0, taper=(1, .1))
    for y in (3.4, 4.3, 5.2): c.ink([(2.4, y), (4.2, y + .35)], .22, "#7a5a26", dry=.3)


def flake(c):
    for a in (0, 60, 120): c.ink([(.5 - .42 * math.cos(math.radians(a)), .5 - .42 * math.sin(math.radians(a))), (.5 + .42 * math.cos(math.radians(a)), .5 + .42 * math.sin(math.radians(a)))], .12, "#ffffff", dry=0, taper=(.4, .4))


def glow(c):
    """Rundt, varmt lys som spillet legger over lampa og lykta."""
    c.rgb[:] = rgb("#ffcc74"); yy, xx = np.mgrid[0:c.H, 0:c.W] / np.float32(c.W - 1) - .5
    c.a[:] = np.clip(1 - np.hypot(xx, yy) * 2, 0, 1) ** 2


def loose(c): bean(c, .5, .5, .42)


# ---------- Rommet: navn, x, y, bredde, høyde, dybde, piksler per enhet, rolle ----------
# rolle: vegg, gulv (vannrett, dybde = bakkant), pynt, stå (overkanten er en flate), støvel (kan flyttes), foran
LAYOUT = [
    ("outside", 44, -7, 62, 44, -24, 28, "vegg"), ("livingroom", -9, -4, 30, 28, -14, 40, "vegg"),
    ("background", -10, 0, 100, 46, -7, 40, "vegg"), ("frontdoor", 68.6, 2.6, 10.8, 19.4, -7.2, 80, "pynt"),
    ("floor", -10, 0, 100, 33, -7, 24, "gulv"), ("rug", 3, .02, 28, 7, -1, 60, "gulv"),
    ("puddle", 33, .03, 23, 12.4, -3.6, 70, "gulv"), ("doormat", 68.5, .02, 11, 5, -5.6, 70, "gulv"),
    ("snowdrift", 68.6, 0, 11, 1.4, -6.6, 80, "pynt"), ("curtain", 1.6, .1, 6, 22, -6.4, 80, "pynt"),
    ("radiator", 58, 1, 9, 6.4, -6, 80, "pynt"), ("skis", 53.2, 0, 6.2, 18, -5.2, 80, "pynt"),
    ("pegrail", 31, 17.8, 26, 1.5, -6.7, 60, "pynt"),
    ("coat_wool", 31.2, 3.4, 8, 15, -6, 90, "klær"), ("raincoat", 47.2, 5.4, 7.4, 13, -6, 90, "klær"),
    ("puffer", 38.2, 7.8, 9, 10.6, -5.4, 90, "klær"), ("netela", 36.6, 4.3, 5.2, 14, -4.8, 90, "klær"),
    ("snowsuit", 44.2, 6.4, 6.6, 12, -4.9, 90, "klær"),
    ("hatshelf", 31, 20, 26, 1.8, -3.6, 80, "stå"), ("scarf", 52.6, 5.6, 2.5, 16, -3.4, 110, "klatre"),
    ("blanket", 32, 21.8, 5.5, 2.5, -5, 80, "pynt"), ("furhat", 38.6, 21.8, 4.2, 3, -5, 90, "pynt"),
    ("beanie", 44, 21.8, 3.4, 4.5, -5, 90, "pynt"), ("basket", 48.4, 21.8, 4.4, 4.3, -5, 90, "pynt"),
    ("dresser", 17.4, 0, 12, 8.6, -3.8, 80, "stå"), ("bowl", 19, 8.6, 3, 2.3, -4.6, 110, "pynt"),
    ("lantern", 26, 8.6, 2.2, 4.6, -4.6, 110, "pynt"), ("lamp", 14.6, 19.5, 6, 12, -2, 80, "pynt"),
    ("slippers", 24.6, 0, 4.1, 1.2, -1.6, 110, "pynt"), ("draftsnake", 59.4, 0, 9, 1.6, -3.4, 90, "pynt"),
    ("boot_red", 35.4, 0, 3.6, 3, 2.4, 170, "støvel"), ("boot_felt", 40.8, 0, 3.6, 3.9, 2.4, 170, "støvel"),
    ("boot_beans", 46.2, 0, 3.6, 5.5, 2.4, 170, "støvel"), ("boot_fur", 51.6, 0, 3.6, 3.6, 2.4, 170, "støvel"),
    ("fg_sleeve", 25, 19.6, 9, 15, 11, 45, "foran"), ("fg_boot", 5, -.4, 7, 7, 11, 45, "foran"),
    ("glow", 0, 0, 1, 1, 0, 256, "løs"), ("flake", 0, 0, 1, 1, 0, 64, "løs"), ("loose", 0, 0, 1, 1, 0, 80, "løs"),
]
# Høyden på flaten hun kan stå på, målt fra gulvet
TOP = {"boot_felt": 3.9, "boot_red": 3, "boot_beans": 3.9, "boot_fur": 3.6, "dresser": 8.6, "hatshelf": 21.75}
GLOWS = [(17.6, 19.6, 17, -2.2, .3), (27.1, 10.6, 9, -4.7, .42)]  # x, y, diameter, dybde, styrke
# Pynt like bak spillaget dempes mot veggfargen, så hun synes godt når hun er liten
MUTED = {"skis": .16, "radiator": .16, "pegrail": .2}
ORIGIN = {"outside", "livingroom", "background"}  # disse males i rommets egne koordinater


def paint(job):
    i, (name, x, y, w, h, z, ppu, role), scale = job
    ox, oy = (x, y) if name in ORIGIN else (-10, 0) if name == "floor" else (0, 0)
    c = Canvas(w, h, ppu * scale, ox, oy, seed=100 + i)
    globals()[name](c)
    if role == "vegg" and name != "background": c.a[:] = 1
    mute = .16 if role == "klær" else MUTED.get(name, 0)
    if mute: c.haze(OCHRE, mute)
    c.save(OUT / f"hallway_{name}.png")
    return name


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]; scale = .5 if "--rask" in sys.argv else 1
    unknown = set(args) - {o[0] for o in LAYOUT}
    if unknown: sys.exit("Ukjent bilde: " + ", ".join(sorted(unknown)))
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(i, o, scale) for i, o in enumerate(LAYOUT) if not args or o[0] in args]
    jobs.sort(key=lambda j: -j[1][3] * j[1][4] * j[1][6] ** 2)
    with ProcessPoolExecutor(4) as pool:
        for name in pool.map(paint, jobs): print("malt:", name, flush=True)
    layers = []
    for name, x, y, w, h, z, ppu, role in LAYOUT:
        d = dict(name=f"hallway_{name}", x=x, y=y, w=w, h=h, z=z, role=role)
        if role == "gulv": d["flat"] = True
        if role == "foran": d["foreground"] = True
        if role in ("klær", "klatre") or name in ("lamp", "fg_sleeve"): d["swing"] = True
        if name in TOP: d["top"] = TOP[name]
        layers.append(d)
    glows = [dict(zip("xydzo", g)) for g in GLOWS]
    (OUT / "layers.json").write_text(json.dumps({"layers": layers, "glows": glows}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    cv2.setNumThreads(1)
    main()
