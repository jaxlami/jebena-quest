"""Mønstre og ting som går igjen i flere rom. Alt tegnes på et Canvas fra brush.py."""
import math

import numpy as np

from brush import *


def tibeb(c, x, y, w, h, step=None, base=RED, line=.05, pale=0.):
    """Vevd bord: grønn og gul kant, rød bunn, ruter og små kors mellom dem."""
    f = lambda col: mix(col, OCHRE, pale)
    step = w / max(1, round(w / (step or h * 1.05)))
    c.wash(rect(x, y, w, h), f(base), mottle=.3, edge=.2, wob=.01)
    for yy, hh, col in ((y, .1, GREEN), (y + h * .1, .06, GOLD), (y + h * .84, .06, GOLD), (y + h * .9, .1, GREEN)):
        c.wash(rect(x, yy, w, hh * h), f(col), wob=.004, edge=0, tide=0)
    n = int(round(w / step)); m = y + h / 2
    dia = lambda cx, r: np.array([(cx - r * .85, m), (cx, m + r), (cx + r * .85, m), (cx, m - r)])
    for r, col in ((.3, GOLD), (.2, GREEN), (.095, PAPER)):
        c.wash([dia(x + (i + .5) * step, r * h) for i in range(n)], f(col), wob=.004, edge=.1, tide=0, mottle=.2)
    if n > 1:
        a = h * .045
        c.wash([rect(x + i * step - a, m - h * .19, 2 * a, h * .38) for i in range(1, n)], f(GOLD), wob=.004, edge=0, tide=0)
        c.wash([rect(x + i * step - h * .12, m - a, h * .24, 2 * a) for i in range(1, n)], f(GOLD), wob=.004, edge=0, tide=0)
    if line:
        for yy in (y, y + h): c.ink([(x, yy), (x + w, yy)], line, mix(INK, OCHRE, pale), taper=(.8, .8), dry=.1)


def cross(c, x, y, r, col=GOLD, line=.04, ink=INK):
    """Flettet kors, som på etiopiske prosesjonskors."""
    arm = lambda a: [(x + r * (u * math.cos(a) - v * math.sin(a)), y + r * (u * math.sin(a) + v * math.cos(a)))
                     for u, v in ((.1, -.09), (.55, -.13), (.72, -.32), (.86, -.12), (1, 0), (.86, .12), (.72, .32), (.55, .13), (.1, .09))]
    ps = [np.array(arm(k * math.pi / 2), np.float32) for k in range(4)]
    c.wash(ps + [ellipse(x, y, r * .34)], col, wob=.005, mottle=.4)
    for p in ps: c.ink(p, line, ink, dry=0)
    c.outline(ellipse(x, y, r * .34), line, color=ink, dry=0)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        c.ink([(x - r * .2 * math.cos(a), y - r * .2 * math.sin(a)), (x + r * .2 * math.cos(a), y + r * .2 * math.sin(a))], line * .8, ink, dry=0)


def face(c, x, y, r, skin="#a9683f", halo=GOLD, wings=None, line=.06, ink=INK, look=0.):
    """Englehode som i takmaleriene i etiopiske kirker: glorie, store øyne og rolig blikk."""
    if wings is not None:
        for s in (-1, 1):
            for k, col in ((0, wings), (1, GOLD), (2, wings)):
                w = [(x + s * r * .8, y - r * (.1 + .25 * k)), (x + s * r * (1.6 - .1 * k), y + r * (.55 - .5 * k)), (x + s * r * (2.35 - .25 * k), y + r * (.35 - .5 * k)),
                     (x + s * r * (1.7 - .1 * k), y - r * (.25 + .32 * k)), (x + s * r * .8, y - r * (.55 + .2 * k))]
                p = spline(w, True); c.wash(p, col, wob=.01); c.outline(p, line * .7, color=ink, dry=0)
    h = ellipse(x, y + r * .1, r * 1.3); c.wash(h, halo, mottle=.35); c.outline(h, line, color=ink)
    hair = spline([(x - r * .8, y - r * .3), (x - r * .86, y + r * .5), (x, y + r * 1.12), (x + r * .86, y + r * .5), (x + r * .8, y - r * .3)], True)
    c.wash(hair, "#2b2226")
    p = spline([(x - r * .68, y + r * .3), (x - r * .55, y + r * .72), (x, y + r * .82), (x + r * .55, y + r * .72), (x + r * .68, y + r * .3), (x + r * .5, y - r * .5), (x, y - r * .92), (x - r * .5, y - r * .5)], True)
    c.wash(p, skin, to=mix(skin, RED_LO, .25)); c.outline(p, line, color=ink)
    for s in (-1, 1):
        ex, ey = x + s * r * .31, y + r * .16
        e = spline([(ex - r * .27, ey), (ex, ey + r * .17), (ex + r * .27, ey), (ex, ey - r * .13)], True)
        c.wash(e, "#fbf3df", mottle=.1, tide=0, wob=0); c.wash(ellipse(ex + look * r * .1, ey + r * .015, r * .12, r * .135), INK, wob=0, tide=0)
        c.outline(e, line * .7, color=ink, dry=0)
        c.ink([(ex - s * r * .3, ey + r * .24), (ex, ey + r * .33), (ex + s * r * .3, ey + r * .2)], line * .9, ink, dry=0, smooth=True)
    c.ink([(x - r * .05, y + r * .4), (x - r * .06, y - r * .16), (x - r * .13, y - r * .27), (x + r * .08, y - r * .3)], line * .7, ink, dry=0)
    c.ink([(x - r * .18, y - r * .53), (x, y - r * .5), (x + r * .18, y - r * .53)], line * .9, RED_LO, dry=0, smooth=True)


def basket_disc(c, x, y, r, cols=(RED, GOLD, GREEN), line=.07, ink=INK, petals=8, pale=0., seed=0):
    """Flettet fat (sefed) sett forfra, med stjernemønster i ringer."""
    f = lambda q: mix(q, OCHRE, pale)
    p = ellipse(x, y, r); c.wash(p, f("#e0b767"), mottle=.35)
    a, b, g = cols
    for r0, r1, col, n, tw in ((.93, .7, a, petals * 2, 0), (.72, .36, b, petals, .5), (.7, .45, g, petals, 0), (.4, .16, a, petals, .5)):
        tri = []
        for i in range(n):
            t = 2 * math.pi * (i + tw) / n + seed; d = math.pi / n * .92
            tri.append(np.array([(x + r * r1 * math.cos(t - d), y + r * r1 * math.sin(t - d)), (x + r * r0 * math.cos(t), y + r * r0 * math.sin(t)), (x + r * r1 * math.cos(t + d), y + r * r1 * math.sin(t + d))]))
        c.wash(tri, f(col), wob=.008, mottle=.35, tide=0)
    c.wash(ellipse(x, y, r * .15), f(GOLD), wob=.005)
    # Flettingen: tynne ringer og korte sting
    for k in np.linspace(.15, .96, max(5, int(r * 4.5))):
        c.ink(ellipse(x, y, r * k, a0=c.rng.uniform(0, 360), a1=c.rng.uniform(560, 700)) if 0 else close(ellipse(x, y, r * k)), line * .28, mix(ink, OCHRE, .25), dry=0, alpha=.5, taper=(1, 1))
    for i in range(int(r * 18)):
        t = 2 * math.pi * i / int(r * 18)
        c.ink([(x + r * .93 * math.cos(t), y + r * .93 * math.sin(t)), (x + r * math.cos(t + .05), y + r * math.sin(t + .05))], line * .4, ink, dry=0, alpha=.6)
    c.outline(p, line, color=ink)


def jebena(c, x, y, h, col=CLAY, line=.08, ink=INK, flip=1, shine=True, band=True):
    """Kaffekanne av svart leire. x er midten, y er bunnen, h er høyden."""
    s = h; X = lambda u: x + flip * u * s
    hd = [(X(-.09), y + .74 * s), (X(-.34), y + .72 * s), (X(-.42), y + .5 * s), (X(-.3), y + .33 * s)]
    c.ink(hd, line + .055 * s, ink, dry=0, smooth=True, taper=(.9, .9)); c.ink(hd, .05 * s, mix(col, CLAY_HI, .35), dry=0, smooth=True, taper=(.9, .9))
    sp = spline([(X(.2), y + .3 * s), (X(.34), y + .46 * s), (X(.5), y + .74 * s), (X(.57), y + .72 * s), (X(.46), y + .42 * s), (X(.28), y + .18 * s)], True)
    c.wash(sp, col, wob=.01); c.outline(sp, line, color=ink)
    b = lathe(x, y, [(.13 * s, 0), (.27 * s, .08 * s), (.335 * s, .24 * s), (.25 * s, .42 * s), (.1 * s, .54 * s), (.075 * s, .72 * s), (.085 * s, .9 * s), (.12 * s, .97 * s)])
    c.wash(b, col, to=mix(col, INK, .4), wob=.01, mottle=.5); c.outline(b, line, color=ink)
    if band:
        for k in (.6, .66): c.ink([(x - .085 * s, y + k * s), (x + .085 * s, y + k * s)], line * .7, GOLD, dry=0)
        for i in range(7):
            u = -.21 + i * .07; c.ink([(x + u * s, y + .33 * s), (x + (u + .035) * s, y + .375 * s), (x + (u + .07) * s, y + .33 * s)], line * .5, GOLD, dry=0, alpha=.85)
    top = lathe(x, y + .965 * s, [(.11 * s, 0), (.09 * s, .03 * s), (.03 * s, .05 * s), (.03 * s, .085 * s)], 5)
    c.wash(top, "#c9a15a", wob=.005); c.outline(top, line * .7, color=ink, dry=0)
    if shine:
        c.ink([(X(.2), y + .13 * s), (X(.265), y + .24 * s), (X(.2), y + .35 * s)], .028 * s, CLAY_HI, dry=.3, smooth=True, taper=(.05, .05))
        c.ink([(X(.235), y + .18 * s), (X(.27), y + .25 * s)], .012 * s, GOLD_HI, dry=0, taper=(.05, .05))


def cup(c, x, y, h, line=.06, ink=INK, r=.62):
    """Sini: liten kaffekopp uten hank, med rød og gyllen bord."""
    p = lathe(x, y, [(.3 * h, 0), (.32 * h, .1 * h), (.5 * h, .5 * h), (r * h, h)], 8)
    c.wash(p, PAPER, to=mix(PAPER, SHADE, .4), dir=(-1, -.4), wob=.006, mottle=.15)
    k = lambda v: np.interp(v, [0, .1, .5, 1], [.3, .32, .5, r]) * h
    for v0, v1, col in ((.86, .93, GOLD), (.5, .56, GOLD), (.58, .84, RED)):
        c.wash(np.array([(x - k(v0), y + v0 * h), (x + k(v0), y + v0 * h), (x + k(v1), y + v1 * h), (x - k(v1), y + v1 * h)]), col, wob=.003, tide=0)
    n = 5
    c.wash([np.array([(x + u - .06 * h, y + .71 * h), (x + u, y + .8 * h), (x + u + .06 * h, y + .71 * h), (x + u, y + .62 * h)]) for u in np.linspace(-.42 * h, .42 * h, n)], PAPER, wob=0, tide=0)
    c.outline(p, line, color=ink, dry=.1)


def planks(c, x, y, w, h, n, color, line=.05, ink=INK, vertical=True):
    """Bord med åretegning."""
    for i in range(n):
        a = (x + w * i / n, y, w / n, h) if vertical else (x, y + h * i / n, w, h / n)
        c.wash(rect(*a), mix(color, WOOD_LO, c.rng.uniform(-.12, .28)), mottle=.4, edge=.25, wob=.012)
        for _ in range(3):
            u = c.rng.uniform(.15, .85); s0, s1 = sorted(c.rng.uniform(0, 1, 2))
            pts = [(a[0] + a[2] * (u + .05 * math.sin(6 * t)), a[1] + a[3] * t) if vertical else (a[0] + a[2] * t, a[1] + a[3] * (u + .05 * math.sin(9 * t))) for t in np.linspace(s0, s1, 9)]
            c.ink(pts, line * .45, mix(ink, color, .3), dry=0, alpha=.6, smooth=True)
        e = [(a[0], y), (a[0], y + h)] if vertical else [(x, a[1]), (x + w, a[1])]
        if i: c.ink(e, line, ink, dry=.3, taper=(.8, .6))


def hanging(c, x, y, length, kind, line=.05, ink=INK, s=1.):
    """Snor med hvitløk, chili eller løk. x, y er kroken."""
    c.ink([(x, y), (x + .05 * s, y - length)], line * .8, mix(WOOD_LO, INK, .3), dry=0)
    n = int(length / ((.42 if kind == "chili" else .62) * s))
    for i in range(n):
        yy = y - length * (i + 1.2) / (n + .3)
        for sd in (-1, 1):
            if kind == "chili":
                a = c.rng.uniform(.2, .6); L = .95 * s * c.rng.uniform(.8, 1.1)
                q = [(x, yy + .1 * s), (x + sd * .26 * s, yy), (x + sd * (.3 + a * .5) * s, yy - L * .6), (x + sd * (.22 + a) * s, yy - L)]
                c.ink(q, .24 * s + line, ink, dry=0, smooth=True, taper=(.6, .15)); c.ink(q, .22 * s, [RED, "#c43a22", RED_LO][int(c.rng.integers(3))], dry=0, smooth=True, taper=(.5, .1))
            else:
                r = .36 * s * c.rng.uniform(.85, 1.1); bx = x + sd * .27 * s
                col = PAPER if kind == "garlic" else "#b06a3a"
                p = spline([(bx - r * .15, yy + r * 1.25), (bx - r, yy), (bx, yy - r * .9), (bx + r, yy), (bx + r * .15, yy + r * 1.25)], True)
                c.wash(p, col, to=mix(col, SHADE if kind == "garlic" else RED_LO, .45), wob=.01); c.outline(p, line, color=ink)
                for u in (-.45, 0, .45): c.ink([(bx, yy + r), (bx + u * r * 1.2, yy), (bx + u * r * .3, yy - r * .8)], line * .5, mix(ink, col, .35), dry=0, smooth=True)
