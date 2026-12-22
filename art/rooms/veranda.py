"""Verandaen i Jebena Quest, malt med kode: nordlys, snø, bålpanne, gjestene og skjæra.

    python3 art/rooms/veranda.py               # alle bildene
    python3 art/rooms/veranda.py snowman bird  # bare disse

Rommet lagres i art/renders/veranda/, og skjæra, fjæra og ilden, som brukes i alle
rommene, i art/renders/magpie/. Mål i spillenheter (1 enhet = 10 cm), y oppover.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from hallway import folds, inside, lerp, snow_cap, solid, sp, star
from motifs import *

RENDERS = Path(__file__).resolve().parents[1] / "renders"
PINE, DEEP, ICE = "#1f3f4d", "#122338", "#a9c1d4"


# ---------- Ute ----------

def outside(c):
    """Nordlys i grønt, gull og rødt over fjell og en liten bygd."""
    r = c.rng
    c.wash(rect(-30, -8, 140, 54), "#4d6f92", to=DEEP, dir=(0, 1), wob=0, edge=0, mottle=.35, cell=6, tide=.08)
    for _ in range(420):
        x, y = r.uniform(-30, 110), r.uniform(14, 46); q = r.uniform(.05, .15)
        c.wash(ellipse(x, y, q, n=8), "#fdf6dc", alpha=r.uniform(.4, 1), wob=0, tide=0, edge=0, mottle=0)
    # Nordlyset males som mange lodrette strøk langs en bølge
    for base, amp, col, h, a, ph in ((22, 3.2, "#46b985", 11, .34, 0), (27, 2.6, "#e9bd4e", 9, .25, 1.3), (31.5, 2.4, "#cf4a40", 9, .25, 2.4)):
        xs = np.arange(-32, 112, .8)
        wave = lambda x: base + amp * math.sin(x * .07 + ph) + amp * .5 * math.sin(x * .19 + ph * 2)
        for x in xs:
            y = wave(x); k = .55 + .45 * math.sin(x * .33 + ph * 5) * math.sin(x * .11)
            hh = h * (.6 + .6 * r.random())
            c.wash(np.float32([(x - .7, y), (x + .7, y), (x + 1.3, y + hh), (x + .1, y + hh)]), col, soft=.55, alpha=a * max(.25, k), wob=0, tide=0, edge=0, mottle=.2)
        for x in np.arange(-30, 110, 9): c.glow(x, wave(x) + 1, 7, col, .24, 3.4)
    c.glow(58, 36, 9, "#f3e3b0", .5); c.wash(ellipse(58, 36, 1.7), "#f6e9c4", wob=.02, mottle=.25)
    for y, amp, col, a in ((13, 7, "#3f5f80", .95), (9.5, 4.5, "#5d7f9c", .95)):
        xs = np.linspace(-31, 111, 44); ys = y + amp * (np.interp(xs, np.linspace(-31, 111, 17), r.random(17)) - .15)
        ridge = np.stack([xs, ys], 1); c.wash(np.vstack([ridge, [(111, -9), (-31, -9)]]), col, to=ICE, alpha=a, cell=7, tide=.3)
        c.ink(ridge, .16, DEEP, dry=.7, alpha=.6)
    hill = np.vstack([spline([(-31, 6), (-8, 8.4), (16, 6.6), (44, 8.8), (72, 6.4), (111, 8)]), [(111, -9), (-31, -9)]])
    c.wash(hill, "#dfe9ef", to="#8fa9c0", mottle=.25, cell=6)
    for i, (x, y, s) in enumerate(((-14, 6.4, .9), (3, 6.2, 1), (17, 5.2, .8), (33, 6.6, 1), (47, 7, .75), (62, 5.6, 1.05), (80, 5, .85), (95, 5.8, 1))):
        X, Y = (lambda u: x + u * s), (lambda v: y + v * s)
        c.glow(X(2.6), Y(1.6), 6 * s, "#ffbe5a", .5)
        c.shape(rect(X(0), Y(0), 5.4 * s, 3 * s), ("#8c2b25", "#c08a3a", "#34604f")[i % 3], .08, True)
        for wx in (.8, 3.2): c.shape(rect(X(wx), Y(.9), 1.3 * s, 1.3 * s), "#ffd77a", .07, True)
        snow_cap(c, sp((X(-.7), Y(2.8)), (X(.8), Y(4.9)), (X(4.6), Y(5)), (X(6.1), Y(2.8)), (X(2.7), Y(3.1))), .07)
    c.wash(rect(-30, -8, 140, 9), "#c9d8e2", soft=1.6, alpha=.6, wob=0, tide=0)


def spruce(c, x, y, h, col, snow=True):
    r = c.rng; c.ink([(x, y), (x, y + h)], .03 * h, col, taper=(1, .1)); n = int(7 + h * .8)
    for i in range(n):
        t = i / n; w = h * .27 * (1 - t) ** .85; yy = y + h * (.1 + .88 * t)
        for s in (-1, 1):
            q = [(x, yy + h * .05), (x + s * w * .55, yy - h * .005), (x + s * w * r.uniform(.85, 1.1), yy - h * .055)]
            c.ink(q, h * .05, col, taper=(.8, .1), dry=.6, smooth=True)
            if snow and r.random() < .7: c.ink([(q[1][0] - s * w * .1, q[1][1] + h * .02), (q[2][0], q[2][1] + h * .02)], h * .022, SNOW, dry=.3, taper=(.4, .1))


def trees(c):
    """Hagen like utenfor rekkverket."""
    r = c.rng
    for x, h, col in ((-6, 19, "#33566a"), (15, 15, "#33566a"), (23, 21, PINE), (29, 13, "#33566a"), (50, 14, "#33566a"), (57, 20, PINE), (66, 13, "#33566a"), (88, 22, PINE), (94, 15, "#33566a")): spruce(c, x, 2 + r.uniform(-.6, .6), h, col)
    front = np.vstack([spline([(-17, 4), (6, 5.6), (30, 4.2), (52, 5.4), (76, 4.4), (97, 5.6)]), [(97, -6), (-17, -6)]])
    c.wash(front, "#eef4f6", to="#9cb4c8", mottle=.25, cell=5); c.ink(spline([(-17, 4), (6, 5.6), (30, 4.2), (52, 5.4), (76, 4.4), (97, 5.6)]), .07, SOFT, dry=.6, alpha=.6)
    for i in range(16):  # spor etter skjæra
        x, y = 34 + i * 1.7, 2.6 + .7 * math.sin(i * .7)
        for a in (-.4, 0, .4): c.ink([(x, y), (x + .45 * math.cos(a), y + .45 * math.sin(a))], .06, "#6d8aa3", dry=0)


# ---------- Verandaen ----------

def wall(c):
    """Husveggen med ytterdøra. Hun kommer ut gjennom sprekken nederst."""
    planks(c, -12, 0, 23, 46, 13, "#a13a2f", .06)
    for y in (0,): c.wash(rect(-12, y, 23, 1.2), mix(WOOD_LO, INK, .3), wob=0)
    c.wash(rect(8.8, 0, 2.2, 46), PAPER, to=SHADE, dir=(1, 0), wob=0); c.ink([(8.8, 0), (8.8, 46)], .08, INK); c.ink([(10.95, 0), (10.95, 46)], .12, INK)
    # Dørkarm, dør og lys fra gangen under døra
    for q in (rect(-4.6, 0, 1.2, 22), rect(6.2, 0, 1.2, 22), rect(-5, 21.4, 12.8, 1.7)): c.shape(q, PAPER, .08, True, to=SHADE)
    tibeb(c, -5, 21.7, 12.8, 1.1)
    c.wash(rect(-3.4, 0, 9.6, 2.6), "#ffcf74", wob=0, edge=0); c.wash(rect(-3.4, 0, 9.6, .5), "#c98836", wob=0)
    planks(c, -3.4, 2.6, 9.6, 18.8, 6, "#2f6a55", .06); c.outline(rect(-3.4, 2.6, 9.6, 18.8), .09, True)
    for y in (4, 10.6): c.shape(rect(-2, y, 6.8, 5.2), "#39795f", .07, True); c.outline(rect(-1.6, y + .4, 6, 4.4), .05, True, color=GOLD)
    q = ellipse(1.4, 13.2, 2); c.wash(q, "#ffd98a"); c.outline(q, .08)
    for i in range(16):
        a = i * math.tau / 16; b = [(1.4 + .5 * math.cos(a), 6.6 + .5 * math.sin(a)), (1.4 + 2 * math.cos(a), 6.6 + 2 * math.sin(a))]; c.ink(b, .3, (RED, GOLD, GREEN)[i % 3], dry=.1, taper=(.4, .8))
    c.shape(ellipse(1.4, 6.6, .5), GOLD, .06)
    # Krans av gran og chili på døra
    for i in range(46):
        a = i * math.tau / 46 + c.rng.uniform(-.1, .1); x, y = 1.4 + 2.5 * math.cos(a), 13.2 + 2.5 * math.sin(a)
        for k in (-.7, .7): c.ink([(x, y), (x + .8 * math.cos(a + math.pi / 2 + k), y + .8 * math.sin(a + math.pi / 2 + k))], .17, ("#1d4439", "#2f6a55")[i % 2], taper=(1, .1), dry=.1)
    for i in range(9):
        a = i * math.tau / 9; x, y = 1.4 + 2.5 * math.cos(a), 13.2 + 2.5 * math.sin(a); c.ink([(x, y), (x + .2, y - .5), (x + .1, y - 1)], .26, RED, taper=(.8, .1), dry=0, smooth=True)
    c.shape(ellipse(5.2, 11, .4), GOLD, .07)
    snow_cap(c, sp((-5.4, 23), (-4, 23.9), (1, 24.2), (6, 23.8), (8.2, 23), (1.4, 22.9)), .07)
    # Utelampe
    c.glow(9.8, 17, 6, "#ffd27a", .5)


def floor(c):
    """Terrassebord med snø. y = 0 er nærmest kameraet."""
    for i in range(15):
        y = 33 * i / 15; x = -12 - c.rng.uniform(0, 10)
        while x < 92:
            w = c.rng.uniform(13, 22); c.wash(rect(x, y, w, 2.2), mix("#8d8780", "#6c7681", c.rng.random()), wob=.01, mottle=.45); c.ink([(x, y), (x, y + 2.2)], .07, SOFT, dry=.2); x += w
        c.ink([(-12, y), (92, y)], .09, INK, dry=.4, alpha=.8)
    c.glow(4, 27, 16, "#ffc766", .4, 9)
    for _ in range(46):
        x, y, w = c.rng.uniform(-10, 92), c.rng.uniform(1, 32), c.rng.uniform(3, 11)
        c.wash(sp((x - w, y), (x - w * .4, y + w * .13), (x + w * .5, y + w * .11), (x + w, y - .1), (x + w * .3, y - w * .1), (x - w * .5, y - w * .09)), "#eef4f6", soft=.25, alpha=.75, wob=.1, tide=.05)
    c.wash(rect(-12, 28.6, 104, 5), "#eef4f6", soft=1, alpha=.85, wob=.1)


def railing(c):
    """Rekkverk med utskjæringer: norsk løvsag og etiopiske ruter."""
    w = 80
    for x in np.arange(0, w, 1.6):
        c.wash(rect(x + .15, 1.2, 1.3, 6.3), "#e9dcc0", to="#b9b39f", mottle=.25, wob=.01); c.outline(rect(x + .15, 1.2, 1.3, 6.3), .05, True, color=SOFT)
        m = x + .8
        for y, q in ((4.6, .42), (2.5, .26), (6.4, .26)): c.wash(np.float32([(m - q, y), (m, y + q * 1.5), (m + q, y), (m, y - q * 1.5)]), (RED, GREEN)[int(x / 1.6) % 2] if q > .3 else "#6d8297", wob=0, tide=0)
    for y, h in ((.7, .7), (7.3, .9)): c.shape(rect(-.1, y, w + .2, h), "#a13a2f", .07, True)
    c.ink([(0, 7.75), (w, 7.75)], .16, GOLD, dry=.3)
    for x in np.arange(0, w + 1, 13.2):
        x = min(max(x, .1), w - 1.5); c.shape(rect(x, 0, 1.4, 8.7), "#8c2b25", .08, True); c.shape(ellipse(x + .7, 4.4, .42), GOLD, .05)
    top = [(0, 8.2)] + [(x, 8.7 + c.rng.uniform(0, .75)) for x in np.arange(.8, w - .6, 1.7)] + [(w, 8.2)]
    c.wash(np.vstack([spline(top), [(w, 8.1), (0, 8.1)]]), "#f4f8fa", to=SHADE, mottle=.12, tide=0); c.ink(spline(top), .06, SOFT, dry=.2)


def lights(c):
    """Lysslynge med små kurver som skjermer."""
    for i in range(5):
        x0 = i * 14.4; pts = [(x0 + 14.4 * t, 7.6 - 3.2 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)]; c.ink(pts, .1, CLAY, dry=0, taper=(1, 1))
        for t in (.12, .31, .5, .69, .88):
            x, y = x0 + 14.4 * t, 7.6 - 3.2 * math.sin(math.pi * t); k = int(t * 10)
            c.wash(ellipse(x, y - 1.2, 1.5), "#ffcf6a", soft=.5, alpha=.35, wob=0, edge=0, tide=0)
            q = np.float32([(x - .75, y - 1.3), (x + .75, y - 1.3), (x + .22, y - .2), (x - .22, y - .2)]); c.shape(q, (RED, GOLD, GREEN)[(k + i) % 3], .06, True)
            c.ink([(x - .55, y - .95), (x + .55, y - .95)], .1, GOLD_HI, dry=0); c.shape(ellipse(x, y - 1.55, .36, .42), "#fff0b8", .05)


def crate(c):
    planks(c, .05, .1, 4.5, 2.3, 3, "#b87a45", .06, vertical=False); c.outline(rect(.05, .1, 4.5, 2.3), .09, True)
    for x in (.3, 3.8): c.shape(rect(x, .1, .5, 2.3), WOOD, .06, True)
    snow_cap(c, sp((.05, 2.3), (1, 2.58), (3, 2.56), (4.55, 2.3), (3.4, 2.1), (1.4, 2.15)), .05)


def bench(c):
    """Benk med vevd teppe. Setet er 4,6 over gulvet."""
    for x in (.7, 10.3): c.shape(rect(x, 0, .9, 8.4), WOOD_LO, .08, True)
    for y in (5.9, 7.2): c.shape(rect(.2, y, 11.6, .95), "#b87a45", .08, True)
    c.shape(rect(.05, 3.8, 11.9, .78), "#c98b50", .09, True)
    q = np.float32([(1.8, 4.58), (6.6, 4.58), (6.5, 1.5), (1.9, 1.4)]); solid(c, q, "#f2e6cd", SHADE, d=.3)
    with inside(c, q): tibeb(c, 1.6, 1.8, 5.2, 1)
    c.outline(q, .08)
    for x in np.arange(2, 6.5, .22): c.ink([(x, 1.5), (x + .04, .95)], .05, CREAM, dry=0)
    snow_cap(c, sp((.2, 8.1), (2, 8.7), (7, 8.6), (11.8, 8.1), (8, 7.95), (3, 8)), .06)


def lantern(c):
    c.outline(ellipse(1, 3.2, .45, .4), .09, dry=0); c.shape(np.float32([(.25, 2.4), (1.75, 2.4), (1.3, 3), (.7, 3)]), RED, .07, True)
    c.wash(rect(.25, .4, 1.5, 2), "#ffd88a", alpha=.65, wob=0)
    c.shape(rect(.74, .4, .52, .7), PAPER, .05, True)
    for x in (.24, 1.76): c.ink([(x, .3), (x, 2.45)], .1, CLAY, dry=0, taper=(1, 1))
    c.shape(rect(.08, .04, 1.84, .4), CLAY, .07, True)


def planter(c):
    """Plantekasse med lyng og snø. Flat kant å gå på."""
    planks(c, .05, .05, 4.9, 2.3, 4, "#39795f", .06); c.outline(rect(.05, .05, 4.9, 2.3), .09, True); tibeb(c, .1, .7, 4.8, .8)
    c.shape(rect(.02, 2.15, 4.96, .42), "#4d9074", .07, True)


def heather(c):
    for i in range(38):
        x = c.rng.uniform(.3, 4.7); h = c.rng.uniform(.8, 1.9); q = [(x, 0), (x + c.rng.uniform(-.3, .3), h)]; c.ink(q, .07, GREEN_LO, dry=0)
        for t in np.linspace(.35, 1, 5): c.wash(ellipse(x + (q[1][0] - x) * t + c.rng.uniform(-.1, .1), h * t, .13, n=10), ("#b5486f", "#8d3a63", "#d98aa5")[i % 3], wob=0)
    for x in (1, 2.6, 4): snow_cap(c, sp((x - .7, 1.2), (x, 1.75), (x + .7, 1.3), (x, 1.1)), .04)


def snowlamp(c):
    """Snølykt av snøballer, med lys inni."""
    c.wash(ellipse(2.5, 1.3, 2.1, 1.3), "#ffc45e", wob=0); c.glow(2.5, 1.1, 2.4, "#fff0b0", .8)
    for row, (y, n, w) in enumerate(((.5, 5, 4.1), (1.35, 4, 3.3), (2.15, 3, 2.3))):
        for i in range(n):
            x = 2.5 - w / 2 + w * i / (n - 1); p = ellipse(x, y, .5, .46); solid(c, p, "#f6f9fa", ICE, d=.2, light="#ffe2a0" if (i + row) % 2 else None); c.outline(p, .055, color=SOFT)
    p = sp((1.2, 2.55), (1.4, 3.08), (3.6, 3.08), (3.8, 2.55), (2.5, 2.4)); solid(c, p, "#f6f9fa", ICE, d=.2); c.outline(p, .06, color=SOFT)


def woodpile(c):
    """Vedstabel. Endene er malt med årringer."""
    for row, n in enumerate((5, 4, 5)):
        for i in range(n):
            x = .58 + i * 1.06 + (row % 2) * .5; y = .52 + row * .92; p = ellipse(x, y, .54, .5); solid(c, p, ("#d9a566", "#c98b50", "#e2b47a")[(i + row) % 3], WOOD, d=.15); c.outline(p, .08, color=INK)
            for k in (.32, .16): c.outline(ellipse(x + .02, y, k, k * .9), .035, color=WOOD_LO, dry=0)
    snow_cap(c, sp((.05, 2.7), (1, 2.98), (4, 2.98), (5.35, 2.7), (4, 2.5), (1.6, 2.52)), .06)


def snowman(c):
    """Snømann med netela, chilinese og en kaffekopp."""
    for y, q in ((2.6, 2.7), (6.4, 2.05), (9.2, 1.5)):
        p = ellipse(3.6, y, q, q * .96); solid(c, p, "#f4f8fa", ICE, d=q * .28); c.outline(p, .09, color=SOFT)
    c.ink([(5.2, 6.8), (6.3, 7.4), (6.7, 8.4)], .2, WOOD_LO, smooth=True, taper=(1, .5)); c.ink([(6.4, 7.7), (7, 7.9)], .13, WOOD_LO)
    cup(c, 6.7, 8.3, 1.1, .05)
    c.ink([(2, 6.6), (.9, 5.6), (.5, 6.3)], .2, WOOD_LO, smooth=True, taper=(1, .4))
    sh = sp((1.9, 7.9), (3.6, 7.2), (5.3, 7.9), (5.4, 7.1), (3.6, 6.2), (1.8, 7.1)); solid(c, sh, "#f6eedb", SHADE, d=.2)
    with inside(c, sh): tibeb(c, 1.6, 6.3, 4, .7)
    c.outline(sh, .07); q = np.float32([(4.2, 6.7), (5.2, 6.8), (5.3, 3.9), (4.3, 3.8)]); c.shape(q, "#f6eedb", .07); tibeb(c, 4.3, 4.1, 1, .7)
    for x in np.arange(4.35, 5.3, .16): c.ink([(x, 3.9), (x, 3.4)], .05, CREAM, dry=0)
    for s in (-1, 1):
        e = spline([(3.6 + s * .55 - .38, 9.4), (3.6 + s * .55, 9.65), (3.6 + s * .55 + .38, 9.4), (3.6 + s * .55, 9.2)], True); c.wash(e, "#fffaf0", wob=0); c.wash(ellipse(3.66 + s * .55, 9.43, .17, .19), INK, wob=0); c.outline(e, .06, dry=0); c.ink([(3.6 + s * .2, 9.9), (3.6 + s * .55, 10.05), (3.6 + s * .95, 9.85)], .08, INK, smooth=True)
    c.ink([(3.65, 9.1), (4.5, 8.8), (5.1, 8.85)], .32, INK, taper=(1, .1), dry=0, smooth=True); c.ink([(3.65, 9.1), (4.5, 8.8), (5, 8.85)], .2, RED, taper=(1, .1), dry=0, smooth=True)
    c.ink([(3, 8.5), (3.6, 8.3), (4.2, 8.5)], .09, INK, smooth=True)
    basket = sp((2.2, 10.2), (3.6, 9.95), (5, 10.2), (4.5, 11.3), (3.6, 11.9), (2.7, 11.3)); solid(c, basket, "#e0b767", WOOD, d=.2)
    with inside(c, basket):
        for y, col in ((10.1, RED), (10.9, GREEN)): c.wash([np.float32([(2 + i * .5, y), (2.25 + i * .5, y + .6), (2.5 + i * .5, y)]) for i in range(7)], col)
    c.outline(basket, .08)
    for y in (3.4, 2.2, 5.4): bean(c, 3.5, y, .3)


def bean(c, x, y, r):
    p = ellipse(x, y, r, r * .72); c.wash(p, "#5b3018"); c.outline(p, .05); c.ink([(x - r * .8, y - r * .1), (x, y + r * .12), (x + r * .8, y - r * .05)], .06, INK, smooth=True, dry=0)


def firepan(c):
    """Bålpanne av jern med vedkubber."""
    for x, d in ((1.4, -.5), (5, .5)): c.ink([(x, 1.5), (x + d, .05)], .34, INK, dry=0, taper=(1, .8))
    for a, b in (((1.2, 2.2), (4.4, 3.2)), ((5.2, 2.2), (2.2, 3.3)), ((2.4, 2), (3.5, 3.45))): c.ink([a, b], .7, INK, dry=0, taper=(1, 1)); c.ink([a, b], .52, WOOD, dry=.2, taper=(1, 1))
    q = sp((.1, 2.45), (6.3, 2.45), (5.4, 1.1), (3.2, .7), (1, 1.1)); solid(c, q, CLAY, INK, d=.4, light=CLAY_HI); c.outline(q, .1)
    for i in range(9): c.wash(np.float32([(.9 + i * .53, 1.8), (1.1 + i * .53, 2.1), (1.3 + i * .53, 1.8), (1.1 + i * .53, 1.5)]), GOLD, wob=0)


def birch(c):
    """Bjørka der skjæra har reiret sitt."""
    trunk = [(4.6, 0), (4.3, 8), (5, 17), (4.7, 26), (5.4, 33.6)]
    c.ink(trunk, 2.1, INK, dry=0, smooth=True, taper=(1, .3)); c.ink(trunk, 1.85, "#e9ece4", dry=.1, smooth=True, taper=(1, .3))
    for i in range(30):
        y = .8 + i * 1.02; x = np.interp(y, [0, 8, 17, 26, 34], [4.6, 4.3, 5, 4.7, 5.4]); s = c.rng.choice((-1, 1)); c.ink([(x + s * .8, y), (x + s * c.rng.uniform(-.1, .4), y + .12)], c.rng.uniform(.12, .34), INK, dry=.4, taper=(1, .1))
    for y, dx, dy in ((13, -4.4, 5), (17.4, 5, 3), (19, -4.6, 3.4), (22, 6.4, 5.6), (25, -4.2, 5.2), (28, 4.6, 4)):
        x = np.interp(y, [0, 8, 17, 26, 34], [4.6, 4.3, 5, 4.7, 5.4]); q = spline([(x, y), (x + dx * .5, y + dy * .4), (x + dx * .85, y + dy)]); c.ink(q, .5, INK, taper=(1, .15))
        c.ink(q + (0, .16), .15, SNOW, dry=.2, taper=(.6, .1))
        for t in (.5, .75, .95):
            k = q[int(t * (len(q) - 1))]
            for d in (-.8, .7): c.ink([k, (k[0] + dx * .16 + d * .5, k[1] + 1.2 + d * .3), (k[0] + dx * .25 + d, k[1] + 1.5)], .12, INK, taper=(1, .1), smooth=True)


def nest(c):
    """Reir av kvister, pyntet med alt som glitrer."""
    q = sp((.4, 1.9), (1, .7), (3, .2), (5, .7), (5.7, 1.9), (3, 2.3)); c.wash(q, WOOD_LO)
    for i in range(80):
        a = c.rng.uniform(0, math.tau); x, y = 3 + 2.3 * math.cos(a) * c.rng.uniform(.4, 1), 1.3 + .8 * math.sin(a); d = c.rng.uniform(-.35, .35); L = c.rng.uniform(.7, 1.4)
        c.ink([(x - L, y - d), (x + L, y + d)], .12, (INK, WOOD_LO, WOOD, "#8a6a4a")[i % 4], dry=.1, taper=(.6, .2))
    for x, y in ((1.3, 1.9), (4.6, 2)): c.shape(ellipse(x, y, .34), GOLD, .06); c.wash(ellipse(x + .1, y + .1, .1), "#fff6cf", wob=0)
    cross(c, 3.6, 1.2, .5, GOLD_HI)
    c.ink([(2, 1.6), (1.8, .6)], .12, GOLD, dry=0); c.outline(ellipse(2, 1.9, .28), .09, color=GOLD, dry=0)


def fg_branch(c):
    """Mørk grangrein øverst til venstre."""
    for y0, y1 in ((10.8, 5.6), (11.4, 8.4)):
        main = spline([(0, y0), (9, (y0 + y1) / 2 + .8), (21, y1)]); c.ink(main, .5, "#101d22", taper=(1, .2), dry=.2)
        for i in range(8, len(main) - 1, 1):
            x, y = main[i]
            for s in (-1, 1): c.ink([(x, y), (x + .9, y + s * .9), (x + 2, y + s * 1.7)], .28, ("#13262b", "#1b343a")[i % 2], taper=(1, .1), dry=.4, smooth=True)
        c.ink(main[6:] + (0, .45), .5, "#8ea6b8", dry=.5, taper=(.5, .1))


def fg_snow(c):
    q = np.vstack([spline([(0, 1.6), (5, 3.6), (12, 3), (19, 4.4), (26, 2)]), [(26, 0), (0, 0)]]); c.wash(q, "#7f97ab", to="#3f566b", mottle=.3)
    c.ink(spline([(0, 1.6), (5, 3.6), (12, 3), (19, 4.4), (26, 2)]), .2, "#24374a", dry=.5)


# ---------- Festen ----------

def body(c, x, w, h, col, lo, width=.1):
    """Kropp: skuldre øverst på h, foten nederst."""
    p = spline([(x - w * .3, h), (x - w * .46, h - .9), (x - w * .42, h * .5), (x - w * .5, .5), (x, .2), (x + w * .5, .5), (x + w * .42, h * .5), (x + w * .46, h - .9), (x + w * .3, h)], True); solid(c, p, col, lo, d=.5); return p


def shoes(c, x, col):
    for s in (-1, 1): p = sp((x + s * .8 - .7, .1), (x + s * .8 - .6, .8), (x + s * .8 + .5, .8), (x + s * .8 + .8, .1)); c.shape(p, col, .07)


def arm_cup(c, x, y, s, col, skin):
    """Bøyd arm som holder en kopp."""
    q = [(x, y), (x + s * 1.1, y - 2), (x + s * .1, y - 2.7)]; c.ink(q, 1.35, INK, dry=0, wob=0, smooth=True, taper=(.9, .8)); c.ink(q, 1.15, col, dry=0, wob=0, smooth=True, taper=(.9, .8))
    c.shape(ellipse(x - s * .25, y - 2.75, .42), skin, .06); cup(c, x - s * .3, y - 2.6, 1, .05)


def smile(c, x, y, r, skin):
    """Gjør ansiktet fra motifs.face blidt: smil og røde kinn."""
    c.wash(ellipse(x, y - r * .5, r * .3, r * .12), mix(skin, RED_LO, .12), wob=0, tide=0, edge=0, soft=.04)
    for s in (-1, 1): c.wash(ellipse(x + s * r * .42, y - r * .22, r * .2, r * .13), RED, soft=.1, alpha=.4, wob=0, tide=0, edge=0)
    c.ink([(x - r * .3, y - r * .4), (x, y - r * .56), (x + r * .3, y - r * .4)], .1, RED_LO, dry=0, smooth=True, taper=(.4, .4))


def emama(c):
    """Bestemor i hvit kemis og netela."""
    k = "#8a5230"; shoes(c, 3.2, RED_LO); p = body(c, 3.2, 5, 9, "#f8f1e0", SHADE)
    with inside(c, p):
        tibeb(c, 0, .5, 6.4, 1.1)
        for y in np.arange(2, 8.6, 1.05): cross(c, 3.2, y, .4, RED if int(y * 2) % 2 else GREEN, .025)
    c.outline(p, .1); arm_cup(c, 1.5, 7.8, -1, "#f8f1e0", k)
    face(c, 3.2, 10.3, 1.4, skin=k, halo="#f8f1e0", look=.6); smile(c, 3.2, 10.3, 1.4, k)
    n = sp((1.2, 9.6), (3.2, 8.3), (5.3, 9.6), (5.7, 7), (3.6, 6.7), (.9, 7.4)); solid(c, n, "#f8f1e0", SHADE, d=.3)
    with inside(c, n): c.ink([(.6, 7.9), (3.2, 7.2), (6, 7.7)], .5, GREEN, dry=0, smooth=True); c.ink([(.6, 7.9), (3.2, 7.2), (6, 7.7)], .25, GOLD, dry=0, smooth=True)
    c.outline(n, .08)
    for s in (-1, 1): c.ink([(3.2 + s * .55, 11), (3.2 + s * .2, 11.15)], .03, INK); c.ink([(3.2 + s * .95, 10.1), (3.2 + s * .8, 9.95)], .04, INK)


def mama(c):
    k = "#9c5f38"; shoes(c, 3.2, GOLD); p = body(c, 3.2, 4.8, 10.6, "#fbf5e6", SHADE)
    with inside(c, p):
        tibeb(c, 0, .4, 6.4, 1.3); c.wash(rect(2.6, 1.6, 1.2, 9), RED, wob=0)
        for y in np.arange(2.3, 10.4, .85): c.wash(np.float32([(2.75, y), (3.2, y + .38), (3.65, y), (3.2, y - .38)]), GOLD_HI, wob=0)
        c.wash(rect(0, 6.2, 6.4, .6), RED); c.ink([(0, 6.5), (6.4, 6.5)], .14, GOLD, dry=0)
    c.outline(p, .1); arm_cup(c, 4.9, 9.4, 1, "#fbf5e6", k)
    face(c, 3.2, 12, 1.4, skin=k, halo="#2b2226", look=-.5); smile(c, 3.2, 12, 1.4, k)
    c.ink([(2, 12.9), (3.2, 13.5), (4.4, 12.9)], .1, GOLD, dry=0, smooth=True); c.shape(ellipse(3.2, 13.25, .2), GOLD_HI, .04)
    for i in range(9): a = math.pi * (1.12 + i * .095); c.wash(ellipse(3.2 + 1.5 * math.cos(a), 11 + .9 * math.sin(a), .14), (GOLD, RED)[i % 2], wob=0)


def papa(c):
    """Pappa i lusekofte."""
    k = "#7d4a2b"
    for s in (-1, 1): c.shape(rect(3.3 + s * 1 - .85, .5, 1.7, 5), "#3a4656", .08, True)
    shoes(c, 3.3, WOOD_LO); p = spline([(1.7, 11.2), (.8, 10.2), (1.1, 7), (1, 4.4), (3.3, 4.2), (5.6, 4.4), (5.5, 7), (5.8, 10.2), (4.9, 11.2)], True); solid(c, p, "#29313c", INK, d=.4)
    with inside(c, p):
        for y in np.arange(4.9, 8.2, .5):
            for x in np.arange(.8 + (int(y * 2) % 2) * .3, 6, .6): c.wash(ellipse(x, y, .08, .11, n=8), PAPER, wob=0, tide=0)
        c.wash(rect(0, 8.5, 6.6, 2.8), PAPER, wob=0)
        for x in np.arange(.9, 6.4, 1.2): star(c, x, 9.4, .55, RED)
        c.ink([(0, 8.6), (6.6, 8.6)], .16, RED, dry=0); c.ink([(0, 10.3), (6.6, 10.3)], .16, "#29313c", dry=0); c.wash(rect(0, 4.2, 6.6, .5), RED)
        c.ink([(3.3, 8), (3.3, 11.4)], .1, INK)
    c.outline(p, .1); arm_cup(c, 1.3, 9.9, -1, "#29313c", k)
    face(c, 3.3, 12.5, 1.4, skin=k, halo="#231c1f", look=.4); smile(c, 3.3, 12.5, 1.4, k)
    b = sp((2.4, 11.9), (2.5, 11.2), (3.3, 10.95), (4.1, 11.2), (4.2, 11.9), (3.7, 11.55), (2.9, 11.55)); c.wash(b, "#231c1f"); c.ink([(2.95, 11.95), (3.3, 12.02), (3.65, 11.95)], .13, "#231c1f", dry=0)


def neighbour(c):
    """Naboen fra det røde huset, med nisselue og kakeboks."""
    k = "#e6b592"
    for s in (-1, 1): c.shape(rect(3.2 + s * .95 - .8, .5, 1.6, 4.6), "#5d4a3a", .08, True)
    shoes(c, 3.2, CLAY); p = spline([(1.7, 10), (.7, 9), (1, 6), (.8, 3.6), (3.2, 3.4), (5.6, 3.6), (5.4, 6), (5.7, 9), (4.7, 10)], True); solid(c, p, "#3d7a63", GREEN_LO, d=.4)
    with inside(c, p):
        for y in (4.4, 6.4, 8.4):
            c.ink([(0, y), (6.4, y)], .5, PAPER, dry=0)
            for x in np.arange(.9, 6, .8): c.wash(np.float32([(x - .25, y), (x, y + .25), (x + .25, y), (x, y - .25)]), RED, wob=0)
    c.outline(p, .1)
    for s in (-1, 1): q = [(3.2 + s * 2, 9), (3.2 + s * 2.5, 6.9), (3.2 + s * 1.3, 6.3)]; c.ink(q, 1.3, INK, dry=0, wob=0, smooth=True, taper=(.9, .8)); c.ink(q, 1.1, "#3d7a63", dry=0, wob=0, smooth=True, taper=(.9, .8))
    c.shape(rect(1.6, 5.8, 3.2, 1.6), RED, .08, True); c.ink([(1.7, 7.1), (4.7, 7.1)], .12, GOLD, dry=0); star(c, 3.2, 6.45, .55)
    for s in (-1, 1): c.shape(ellipse(3.2 + s * 1.5, 6.3, .42), k, .06)
    face(c, 3.2, 11.3, 1.4, skin=k, halo="#e8dcc0", look=-.4)
    b = sp((2, 11.1), (2.3, 9.6), (3.2, 8.9), (4.1, 9.6), (4.4, 11.1), (3.7, 10.55), (2.7, 10.55)); solid(c, b, "#f3ead6", SHADE, d=.2); c.outline(b, .06); c.ink([(2.75, 10.45), (3.2, 10.15), (3.65, 10.45)], .12, RED_LO, dry=0, smooth=True)
    h = sp((1.4, 12.1), (3.2, 12.6), (5, 12.1), (4.6, 13.7), (5.5, 14.9), (3.9, 15.1), (2.3, 14)); solid(c, h, RED, RED_LO, d=.3); c.outline(h, .09)
    c.shape(ellipse(5.6, 14.5, .42), PAPER, .06); c.ink([(1.35, 12.1), (3.2, 12.6), (5.05, 12.1)], .6, INK, dry=0, smooth=True, taper=(1, 1)); c.ink([(1.4, 12.1), (3.2, 12.6), (5, 12.1)], .45, PAPER, dry=0, smooth=True, taper=(1, 1))


def table(c):
    """Rekebot: det lave kaffebordet med kopper, popkorn og himbasha."""
    for x in (.8, 9.8): c.shape(np.float32([(x, 0), (x + .8, 0), (x + .5, 2.6), (x + .1, 2.6)]), WOOD_LO, .08, True)
    c.shape(rect(.1, 2.4, 11.2, 1.1), "#b87743", .1, True); tibeb(c, .3, 2.55, 10.8, .75)
    for x in (1.2, 2.5, 3.8): cup(c, x, 3.5, 1, .05)
    b = lathe(9.2, 3.5, [(.8, 0), (1.3, .6), (1.5, 1.2)]); solid(c, b, "#d9a441", WOOD, d=.2); c.outline(b, .07); popheap(c, 9.2, 4.7, 1.3)
    q = ellipse(6.3, 4, 1.35, .5); solid(c, q, "#c98b45", WOOD_LO, d=.2); c.outline(q, .07)
    for a in np.linspace(.3, math.pi - .3, 5): c.ink([(6.3, 4.05), (6.3 + 1.2 * math.cos(a), 4 + .42 * math.sin(a))], .05, WOOD_LO, dry=0)


def popheap(c, x, y, w):
    for i in range(26): t = c.rng.uniform(-1, 1); popkernel(c, x + t * w * .9, y + (1 - t * t) * .75 * c.rng.random(), .23)


def popkernel(c, x, y, r):
    for a in c.rng.uniform(0, math.tau, 4): c.shape(ellipse(x + r * .5 * math.cos(a), y + r * .5 * math.sin(a), r * .6, n=14), "#fff7e0", r * .16, ink=SOFT)
    c.wash(ellipse(x, y, r * .22), GOLD, wob=0)


def popcorn(c): popkernel(c, .5, .5, .42)


# ---------- Skjæra ----------
BLACK, SHEEN = "#1d1f2b", "#2f6480"


def bird(c):
    """Kropp og hode, mot høyre. Vinge, hale og bein er egne deler."""
    b = sp((.7, 2.2), (1.5, 1.2), (2.9, .9), (4.1, 1.5), (4.6, 2.6), (4.3, 3.6), (3.2, 3.8), (1.8, 3.1)); solid(c, b, "#fbf6ea", SHADE, d=.3)
    with inside(c, b):
        c.wash(sp((.4, 2), (.6, 3), (3, 4.2), (5, 4.3), (5, 2.5), (4.1, 2.45), (3.2, 3), (1.8, 2.6)), BLACK, to=SHEEN, dir=(-1, 0)); c.wash(sp((.4, 2.6), (.5, 1.2), (1.6, .8), (1.5, 1.9)), BLACK)
    c.outline(b, .09)
    h = sp((3.3, 3.3), (3.3, 4.7), (4.4, 5.5), (5.6, 5), (5.9, 4), (5, 3.1), (4, 2.7)); solid(c, h, BLACK, INK, d=.25, light=SHEEN); c.outline(h, .09)


def bird_beak(c):
    """Øvre nebb og øye på hodet. Senter i hodet er 1,5 og 1,5."""
    e = spline([(.65, 1.7), (1.2, 2.15), (1.8, 1.7), (1.2, 1.35)], True); c.wash(e, "#fff8e4", wob=0); c.outline(e, .07, color=GOLD, dry=0); c.wash(ellipse(1.32, 1.74, .2, .23), INK, wob=0, tide=0); c.wash(ellipse(1.38, 1.83, .06), "#ffffff", wob=0, tide=0)
    c.ink([(.5, 1.95), (1.15, 2.42), (1.95, 2)], .09, GOLD_HI, dry=0, smooth=True)
    c.shape(sp((2.05, 1.75), (2.9, 1.55), (3.85, .98), (2.8, 1), (2.05, 1.05)), "#3a3338", .07); c.ink([(2.3, 1.5), (3, 1.35)], .07, "#8d8078", dry=0)


def bird_jaw(c): c.shape(sp((.1, .55), (.9, .5), (1.6, .3), (.8, .12), (.1, .15)), "#2c2529", .06)


def bird_wing(c):
    w = sp((3.9, 1.9), (3.4, 2.7), (2.2, 2.5), (.8, 1.4), (.1, .35), (1.4, .4), (2.9, .8)); solid(c, w, BLACK, INK, d=.2, light=SHEEN)
    with inside(c, w):
        c.wash(sp((3.6, 1.9), (3, 2.5), (2.3, 2.3), (2.9, 1.6)), "#fbf6ea")
        for i in range(5): c.ink([(2.6 - i * .16, 1.55 - i * .16), (.6 + i * .3, .35 + i * .02)], .1, ("#3f86a0", "#3a7a62")[i % 2], dry=.2)
    c.outline(w, .08)


def bird_tail(c):
    for k, (dy, col) in enumerate(((0, BLACK), (.3, "#24506a"), (.55, "#2c5f4d"))):
        q = sp((5, 1 + dy * .3), (3, .9 + dy), (.2, .25 + dy * 1.6), (.1, .6 + dy * 1.6), (3, 1.3 + dy), (5, 1.5)); c.shape(q, col, .07)


def bird_leg(c): c.ink([(.5, 1.5), (.45, .7), (.5, .15)], .13, INK, dry=0, smooth=True); [c.ink([(.5, .18), (.5 + d, .07)], .11, INK, dry=0) for d in (.45, .25, -.35)]


def pouch(c):
    """Den stjålne posen."""
    p = sp((.3, .8), (.5, .15), (1.5, .1), (1.75, .8), (1.3, 1.6), (.8, 1.6)); solid(c, p, "#d9b27a", WOOD, d=.2); c.outline(p, .07); bean(c, 1, .75, .34); c.ink([(.7, 1.6), (1.35, 1.6)], .16, RED, dry=0); c.shape(sp((.7, 1.7), (.5, 2.1), (1.05, 2), (1.6, 2.1), (1.35, 1.7)), "#d9b27a", .06)


def feather(c):
    """Gullfjær."""
    q = sp((.3, .9), (1.2, 1.7), (2.8, 1.75), (3.9, 1.1), (2.8, .55), (1.2, .4)); solid(c, q, GOLD, SIENNA, d=.15, light=GOLD_HI)
    c.ink([(.02, .75), (1.4, 1), (3.7, 1.1)], .09, INK, dry=0, smooth=True)
    for x in np.arange(.8, 3.5, .26):
        for s in (-1, 1): c.ink([(x, 1), (x + .35, 1 + s * .5)], .035, WOOD_LO, dry=0)
    c.outline(q, .07)


def fire(c):
    """Flamme i lag: rød, oransje og gul."""
    for s, col in ((1, "#c2392a"), (.74, "#ec8a2e"), (.46, "#ffd566")):
        w = 2.5 * s; p = spline([(2.7 - w, .3 + .9 * s), (2.7 - w * .85, 2.6 * s), (2.7 - w * .3, 3.3 * s), (2.7 - w * .32, 5 * s), (2.7 + w * .2, 5.9 * s), (2.7 + w * .3, 3.9 * s), (2.7 + w * .75, 3.6 * s), (2.7 + w, 1.4 * s), (2.7 + w * .5, .1), (2.7 - w * .5, .1)], True)
        c.wash(p, col, mottle=.35, wob=.05)
        if s > .5: c.outline(p, .08, color=RED_LO, dry=.4)


def flame(c): 
    for s, col in ((1, "#e2702a"), (.62, "#ffe08a")): p = sp((1 - .55 * s, .5), (1 - .4 * s, 1.1 * s), (1.05, 1.9 * s), (1 + .5 * s, .95 * s), (1 + .4 * s, .25), (1, .1)); c.wash(p, col, wob=.01)
    c.outline(sp((.45, .5), (.6, 1.1), (1.05, 1.9), (1.5, .95), (1.4, .25), (1, .1)), .05, color=RED_LO)


def note(c): 
    for x in (.45, 1.35): c.shape(ellipse(x, .4, .3, .22), GOLD, .06); c.ink([(x + .25, .45), (x + .3, 1.6)], .1, INK, dry=0, taper=(1, 1))
    c.ink([(.72, 1.6), (1.68, 1.68)], .2, INK, dry=0, taper=(1, 1))


def eye_white(c):
    """Engleøye uten pupill. Legges over øynene i maleriene, så blikket kan følge henne."""
    e = spline([(.04, .5), (.5, .8), (.96, .5), (.5, .24)], True); c.wash(e, "#fbf3df", mottle=.1, tide=0, wob=0); c.outline(e, .06, dry=0)


# ---------- Plassering: navn, x, y, bredde, høyde, dybde, piksler per enhet, rolle ----------
LAYOUT = [
    ("outside", -30, -8, 140, 54, -24, 22, "vegg"), ("trees", -16, -5, 112, 34, -13, 34, "vegg"), ("wall", -12, 0, 23, 46, -6.4, 44, "pynt"),
    ("floor", -12, 0, 104, 33, -7, 24, "gulv"), ("railing", 11, 0, 80, 9.6, -6, 46, "pynt"), ("lights", 11, 18, 72, 8, -5.4, 44, "pynt"),
    ("birch", 71, 0, 13, 34, -5, 60, "pynt"), ("nest", 73.2, 19.4, 6, 3, -4.6, 100, "pynt"), ("snowman", 28.4, 0, 7.4, 12.2, -4.4, 90, "pynt"),
    ("crate", 11.6, 0, 4.6, 2.6, -.4, 130, "stå"), ("bench", 17.4, 0, 12, 8.8, -.6, 90, "stå"), ("lantern", 25.6, 4.58, 2, 3.7, -.5, 150, "pynt"),
    ("heather", 35.5, 2.4, 5, 2.2, 3.2, 130, "pynt"), ("planter", 35.5, 0, 5, 2.6, 3.6, 130, "stå"), ("snowlamp", 45, 0, 5, 3.15, 3.6, 130, "stå"), ("woodpile", 54.4, 0, 5.4, 3, 3.6, 130, "stå"),
    ("firepan", 63.4, 0, 6.4, 3.6, 2.6, 110, "pynt"), ("fg_branch", -4, 19, 22, 12, 11, 40, "foran"), ("fg_snow", 62, -4.4, 26, 5, 11, 40, "foran"),
    ("emama", 0, 0, 6.4, 12.4, 0, 80, "løs"), ("mama", 0, 0, 6.6, 14, 0, 80, "løs"), ("papa", 0, 0, 6.6, 14.6, 0, 80, "løs"), ("neighbour", 0, 0, 6.4, 15.4, 0, 80, "løs"), ("table", 0, 0, 11.4, 6.2, 0, 80, "løs"),
]
MAGPIE = [("bird", 6.2, 5.8, 110), ("bird_beak", 4, 2.6, 130), ("bird_jaw", 1.7, .7, 130), ("bird_wing", 4.1, 2.9, 110), ("bird_tail", 5.2, 2.2, 110), ("bird_leg", 1.1, 1.6, 110), ("pouch", 2, 2.3, 110),
          ("feather", 4, 2, 90), ("fire", 5.4, 6.2, 70), ("flame", 2, 2, 80), ("note", 2, 2, 60), ("popcorn", 1, 1, 60), ("eye_white", 1, 1, 60)]
GLOWS = [(1.4, 1.6, 9, -6, .55, "#ffc56b"), (26.6, 6, 8, -.8, .5, "#ffbe5a"), (47.5, 1.4, 8, 3.4, .5, "#ffc05e")]
OWN = {"outside", "trees", "wall", "floor"}  # males i rommets egne koordinater


def paint(job):
    i, kind, o = job
    if kind == "room":
        name, x, y, w, h, z, ppu, role = o; c = Canvas(w, h, ppu, *((x, 0 if name == "floor" else y) if name in OWN else (0, 0)), seed=400 + i); path = RENDERS / f"veranda/veranda_{name}.png"
    else: name, w, h, ppu = o; c = Canvas(w, h, ppu, seed=500 + i, line=.07); path = RENDERS / f"magpie/{name}.png"
    globals()[name](c)
    if name == "outside": c.a[:] = 1
    if name in ("snowman", "birch"): c.haze("#6d8aa3", .12)
    c.save(path); return name


def main():
    args = set(sys.argv[1:])
    for d in ("veranda", "magpie"): (RENDERS / d).mkdir(parents=True, exist_ok=True)
    jobs = [(i, "room", o) for i, o in enumerate(LAYOUT)] + [(i, "bird", o) for i, o in enumerate(MAGPIE)]
    unknown = args - {j[2][0] for j in jobs}
    if unknown: sys.exit("Ukjent bilde: " + ", ".join(sorted(unknown)))
    with ProcessPoolExecutor(4) as pool:
        for name in pool.map(paint, [j for j in jobs if not args or j[2][0] in args]): print("malt:", name, flush=True)
    layers = []
    for name, x, y, w, h, z, ppu, role in LAYOUT:
        d = dict(name=f"veranda_{name}", x=x, y=y, w=w, h=h, z=z, role=role)
        if role == "gulv": d["flat"] = True
        if role == "foran": d["foreground"] = True
        if name == "lights": d["swing"] = True
        layers.append(d)
    save = lambda d, v: (RENDERS / d / "layers.json").write_text(json.dumps(v, indent=1, ensure_ascii=False), encoding="utf-8")
    save("veranda", {"layers": layers, "glows": [dict(zip(("x", "y", "d", "z", "o", "color"), g)) for g in GLOWS]})
    save("magpie", {"layers": [dict(name=n, w=w, h=h, role="løs") for n, w, h, _ in MAGPIE], "glows": []})


if __name__ == "__main__":
    cv2.setNumThreads(1)
    main()
