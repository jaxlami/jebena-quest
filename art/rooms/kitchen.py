"""Kjøkkenet i Jebena Quest, malt med kode.

    python3 art/rooms/kitchen.py [navn ...]

Lagrer bildene i art/renders/kitchen/. Navn og mål for de 16 første står i
game/README.md. Resten er pynt uten kollisjon, og LAYERS sier hvor den står.
"""
import json
import sys
from pathlib import Path

from motifs import *

OUT = Path(__file__).resolve().parents[1] / "renders/kitchen"
WALL = "#e6c283"


def P(*a):
    """Ett punkt som vektor, eller flere punkter som en form."""
    return np.array(a[0] if len(a) == 1 else a, np.float32)



pale = lambda col, t=.42: mix(col, WALL, t)


# ---------- Ute ----------

def spruce(c, x, y, h, col, snow=True):
    """Gran i tusj: korte penselstrøk nedover en stamme, med snø på greinene."""
    c.ink([(x, y), (x, y + h)], h * .05, col, dry=0, taper=(1, .1))
    n = max(5, int(h * 1.3))
    for i in range(n):
        t = i / n; w = h * .3 * (1 - t) ** .85 + .1; yy = y + h * (.1 + .86 * t)
        for s in (-1, 1):
            e = (x + s * w * c.rng.uniform(.8, 1.1), yy - w * .5)
            c.ink([(x, yy), (x + s * w * .5, yy - w * .12), e], h * .062 * (1.15 - t), col, dry=.35, smooth=True, taper=(.8, .1), alpha=.92)
            if snow and c.rng.random() < .75:
                c.ink([(x + s * w * .15, yy + h * .012), (x + s * w * .55, yy - w * .08), (e[0] - s * w * .1, e[1] + h * .03)], h * .026, SNOW, dry=.2, smooth=True, taper=(.2, .1), alpha=.85)


def outside():
    c = Canvas(54, 40, 28, 42, 6, seed=21)
    c.wash(rect(42, 6, 54, 40), NIGHT, to="#a9bccb", mottle=.3, edge=0, wob=0, cell=7, tide=.1)
    # Nordlys, veldig svakt
    for x, a in ((52, .22), (57, .3), (63, .2), (70, .28), (76, .18)):
        c.wash(spline([(x - 2, 28), (x - 1, 36), (x + 1.5, 45), (x + 5, 45), (x + 3, 36), (x + 1, 28)], True), "#7fc4a4", soft=1.1, alpha=a, mottle=.5, tide=0)
    for _ in range(90):
        x, y = c.rng.uniform(42, 96), c.rng.uniform(30, 46); c.glow(x, y, c.rng.uniform(.1, .28), "#fff6dc", .9)
    c.glow(66, 38, 5, "#f3e6c0", .55); c.wash(ellipse(66, 38, 1.7), "#f5ecd2", mottle=.25, edge=.1, soft=.04)
    # Fjell i tusj som løser seg opp i tåke
    for k, (base, col) in enumerate(((27, "#5c7895"), (23, "#476380"), (19.5, "#2f4a66"))):
        xs = np.linspace(40, 98, 15); top = [base + c.rng.uniform(-1.2, 3.8 - k) + 2.5 * math.sin(i * 1.7 + k * 2) for i in range(15)]
        r = spline(list(zip(xs, top)), n=8)
        c.wash(np.vstack([r, P((98, base - 9), (40, base - 9))]), col, to="#b4c4d0", mottle=.35, edge=.1, wob=.05, tide=.2)
        for i in range(0, len(r) - 9, 8):
            j = i + int(c.rng.integers(4, 9)); c.ink(r[i:j] + P((0, .05)), .28, SNOW, dry=.6, taper=(.1, .05), alpha=.8)
            a = r[i + 2]; c.ink([a, a + P((.5, -1.6)), a + P((1.6, -3.4))], .35, mix(col, NIGHT, .4), dry=.6, smooth=True, alpha=.45, taper=(.3, .05))
        c.wash(rect(40, base - 8, 58, 5), "#b9c8d3", soft=1.6, alpha=.6, tide=0, edge=0)
    # Bakken og et lite, rødt hus med lys i vinduene
    g = spline([(40, 13), (50, 15.5), (60, 14.2), (70, 16), (82, 14.5), (98, 16.5)], n=8)
    c.wash(np.vstack([g, P((98, 4), (40, 4))]), "#c5d3de", to="#90a7bd", mottle=.25, cell=5)
    for x, h in ((44, 9), (47.2, 12), (50.5, 8), (76.5, 10), (80, 14), (84, 11), (88, 15), (92, 10)):
        spruce(c, x, 13.2 + c.rng.uniform(-.8, 1), h, "#1d3140")
    hx, hy = 63, 14.4
    c.shape(rect(hx, hy, 7, 4.2), "#8a2c25", .12, ink=NIGHT)
    for i in range(1, 10): c.ink([(hx + i * .7, hy), (hx + i * .7, hy + 4.2)], .04, NIGHT, alpha=.5, dry=0)
    roof = P((hx - .8, hy + 4), (hx + 1, hy + 7.2), (hx + 6, hy + 7.2), (hx + 7.8, hy + 4)); c.shape(roof, SNOW, .12, ink=NIGHT, to="#a9bccb")
    c.shape(rect(hx + 4.6, hy + 6.4, .9, 2), "#6d3a30", .1, ink=NIGHT)
    for k in range(4): c.wash(ellipse(hx + 5.3 + k * .6, hy + 9 + k * 1.1, .6 + k * .25), "#d6dde2", soft=.35, alpha=.5 - k * .08, tide=0)
    for wx in (hx + .8, hx + 4.6):
        c.shape(rect(wx, hy + 1.4, 1.5, 1.6), "#ffd277", .09, ink=NIGHT, mottle=.15); c.ink([(wx + .75, hy + 1.4), (wx + .75, hy + 3)], .06, NIGHT, dry=0); c.glow(wx + .75, hy + 2, 2.8, "#ffb84d", .5)
    c.glow(hx + 3, hy - .6, 6, "#ffb84d", .25, 1.6)
    for x, h in ((57, 6.5), (59.6, 9), (73.5, 7)): spruce(c, x, 12.4, h, "#162735")
    # Gjerde og spor i snøen
    for i in range(16): c.ink([(48 + i * 2.6, 11), (48.1 + i * 2.6, 12.7)], .2, "#22323f", dry=.2)
    for y in (11.7, 12.3): c.ink([(47, y), (60, y + .15), (75, y - .1), (90, y + .1)], .13, "#22323f", smooth=True)
    for i in range(16): c.wash(ellipse(66.4 - i * .55 + .2 * (i % 2), 14 - i * .5, .16 + .012 * i, .09), "#7d97b0", wob=0, tide=0)
    return c


# ---------- Veggen ----------

def background():
    c = Canvas(100, 46, 40, -10, 0, seed=4, line=.07)
    c.wash(rect(-10, 0, 100, 46), "#dda960", to="#f0d29a", mottle=.28, edge=0, wob=0, cell=9, tide=.12)
    # Veggmaleri: høylandet i Etiopia som blek tusjmaling med tåke mellom fjellene
    for k, (base, col, amp) in enumerate(((31, "#d9ae74", 2.6), (27.5, "#cf9c60", 3), (23, "#c98f55", 2.2))):
        xs = np.linspace(-12, 92, 24)
        top = [base + amp * (math.sin(i * 1.3 + k * 2.1) + .6 * math.sin(i * 2.9 + k)) + (2.8 if (i + k) % 5 == 0 else 0) for i in range(24)]
        r = spline(list(zip(xs, top)), n=9)
        c.wash(np.vstack([r, P((92, base - 9), (-12, base - 9))]), col, to="#eccb91", mottle=.35, edge=.12, wob=.06, cell=4)
        for i in range(0, len(r) - 12, 9):
            j = i + int(c.rng.integers(5, 11)); c.ink(r[i:j], .12, "#a87443", dry=.7, taper=(.1, .05), alpha=.55)
            a = r[i + 3]
            for q in range(2): c.ink([a + P((q * .7, 0)), a + P((.4 + q * .8, -1.3)), a + P((1.2 + q, -3.2 - q))], .16, "#b98550", dry=.7, smooth=True, alpha=.4, taper=(.4, .05))
        c.wash(rect(-10, base - 9.5, 100, 6), "#efd19a", soft=1.8, alpha=.75, tide=0, edge=0, mottle=.15)
    for x, y, s in ((28.5, 24.4, 1.1), (39, 21.6, .8), (58, 36.5, .7), (18.5, 33.2, .8), (81.5, 21, 1)):  # akasietrær
        t = "#a26e3f"
        c.ink([(x, y), (x + .15 * s, y + 1.8 * s), (x - .3 * s, y + 3 * s)], .2 * s, t, smooth=True, alpha=.7); c.ink([(x + .1 * s, y + 1.4 * s), (x + 1.1 * s, y + 2.9 * s)], .14 * s, t, alpha=.7)
        for _ in range(9): c.wash(ellipse(x + c.rng.uniform(-2, 2.3) * s, y + c.rng.uniform(2.9, 3.6) * s, c.rng.uniform(.5, 1.2) * s, .28 * s), "#a98a52", alpha=.5, wob=.06, tide=0)
    for x, y in ((31, 33.5), (32.4, 34.2), (33.6, 33.4), (45, 33.7), (46.2, 34.3)):
        c.ink([(x - .7, y + .25), (x - .3, y + .35), (x, y), (x + .35, y + .35), (x + .75, y + .2)], .1, "#8b5a38", smooth=True, dry=0, alpha=.7)
    # Frise under taket: engler med store øyne, som i takmaleriene i Debre Berhan Selassie
    c.wash(rect(-10, 37.4, 100, 6.4), pale(BLUE, .3), to=pale(NIGHT, .22), mottle=.35, wob=.02)
    skins = ("#a9683f", "#8f5636", "#b97a4b")
    for i in range(14):
        x = -6.6 + i * 7.15
        face(c, x, 40.4, 1.62, pale(skins[i % 3], .12), pale(GOLD, .15), pale((RED, GREEN)[i % 2], .15), .07, SOFT, look=c.rng.uniform(-.8, .8))
        if i: cross(c, x - 3.57, 42.6, .5, pale(GOLD, .2), .04, SOFT)
    tibeb(c, -10, 35.9, 100, 1.55, pale=.14)
    planks(c, -10, 43.7, 100, 2.3, 2, "#7d4a2c", .09, SOFT, False)
    for x in range(-6, 90, 12): c.shape(rect(x, 43, 1.7, 3), "#6b3b24", .09, ink=INK, corners=True)
    c.wash(rect(-10, 34.4, 100, 1.5), "#b98552", glaze=True, soft=.5, alpha=.45)
    # Brystpanel med vevd bord
    planks(c, -10, .9, 100, 7.4, 46, "#b77a48", .05, SOFT)
    c.wash(rect(-10, 6, 100, 2.6), WOOD, glaze=True, soft=.5, alpha=.35)
    tibeb(c, -10, 8, 100, 1.05, pale=.3); c.shape(rect(-10.3, 0, 100.6, 1.1), "#7d4a2c", .06, ink=SOFT)
    # Fliser over benken
    for row in range(4):
        for i in range(26):
            x, y = 26.1 + i * 2, 9.2 + row * 1.6
            q = c.rng.random(); col = "#f0dcae" if q < .8 else pale(SAGE, .3) if q < .92 else pale(CLAY_HI, .55)
            c.wash(rect(x, y, 1.92, 1.52), col, mottle=.22, edge=.25, wob=.015, tide=.08)
            m = P((x + .96, y + .76)); t = "#c08a4e"
            if (i + row) % 2: c.outline([m + P((0, .5)), m + P((.55, 0)), m + P((0, -.5)), m + P((-.55, 0))], .045, color=t, dry=0, alpha=.7); c.wash(ellipse(*m, .13), t, wob=0, tide=0, alpha=.8)
            else:
                for a, b in ((.55, 0), (0, .5)): c.ink([m - P((a, b)), m + P((a, b))], .05, t, dry=0, alpha=.6)
    c.ink([(26, 15.65), (78, 15.65)], .12, SOFT, dry=.4)
    door(c); baskets(c); back_shelf(c); window(c); icon(c)
    # Varmt lys fra lampa, mørkere i hjørnene
    c.glow(34, 27, 24, "#ffdf9a", .16, 19); c.glow(9, 18, 9, "#ffdf9a", .12)
    c.wash(rect(-14, -2, 13, 50), "#a9683c", glaze=True, soft=3.5, alpha=.65, wob=0, tide=0); c.wash(rect(81, -2, 13, 50), "#a9683c", glaze=True, soft=3.5, alpha=.65, wob=0, tide=0)
    x0, y0, x1, y1 = WIN; c.erase(rect(x0, y0, x1 - x0, y1 - y0)); panes(c)
    return c


def door(c):
    x, w, h = 2, 13, 33
    c.wash(rect(x - 2.2, 0, w + 4.4, h + 2.2), "#9c6236", glaze=True, soft=.7, alpha=.6)
    c.shape(rect(x - 1.5, 0, w + 3, h + 1.6), "#c08a4a", .1, ink=INK, corners=True, to="#a5653a")
    for s in (0, 1):  # karmen: flettet bånd som i gamle håndskrifter
        bx = x - .75 + s * (w + 1.5)
        for ph in (0, math.pi):
            c.ink([(bx + .36 * math.sin(t * 1.5 + ph), t) for t in np.linspace(.6, h + .6, 130)], .3, (RED, GREEN)[ph > 0], dry=.1)
        for t in np.arange(1.4, h, 2.094): c.wash(ellipse(bx, t, .13), GOLD_HI, wob=0, tide=0)
    c.shape(rect(x, 0, w, h), "#8f2e25", .1, corners=True, to="#a63c2c", dir=(1, .4))
    for y, hh in ((1.4, 11), (13.6, 5), (19.8, 11.8)):
        c.wash(rect(x + 1.1, y, w - 2.2, hh), "#7a2320", mottle=.4); c.outline(rect(x + 1.1, y, w - 2.2, hh), .09, True)
        c.wash(rect(x + 1.6, y + .5, w - 3.2, hh - 1), "#b04a33", to="#93332a"); c.outline(rect(x + 1.6, y + .5, w - 3.2, hh - 1), .05, color=GOLD, corners=True)
    cx = x + w / 2
    cross(c, cx, 25.7, 4.1, GOLD, .07); cross(c, cx, 6.9, 3.6, GOLD, .07)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; cross(c, cx + 3.35 * math.cos(a), 25.7 + 3.7 * math.sin(a), .8, GOLD_HI, .04)
    tibeb(c, x + 1.7, 14.9, w - 3.4, 2.4)
    c.shape(rect(x + w - .95, 15, .7, 2.6), GOLD, .06); c.shape(ellipse(x + w - .6, 16.7, .42), GOLD_HI, .07); c.ink([(x + w - .6, 16.7), (x + w - 2, 16.6)], .3, INK, dry=0); c.ink([(x + w - .62, 16.72), (x + w - 1.95, 16.62)], .17, GOLD, dry=0)


def baskets(c):
    for x, y, r, cols, n in ((21.6, 26.6, 3.5, (RED, GOLD, GREEN), 8), (25.6, 20.6, 2.3, (GREEN, RED, CLAY_HI), 6), (18.4, 19.6, 1.55, (CLAY_HI, RED, GOLD), 6), (21.6, 17.4, 1.75, (RED, CLAY_HI, GOLD), 7), (27.4, 31.4, 1.9, (GOLD, GREEN, RED), 7)):
        c.wash(ellipse(x - .25, y - .35, r * 1.04), "#9c6236", glaze=True, soft=.3, alpha=.55)
        basket_disc(c, x, y, r, cols, .07, SOFT, n, .22, seed=x)


def back_shelf(c):
    """Hylle på veggen. Dus, så ingen tror at hun kan stå på den."""
    x, w, y = 30.6, 10.2, 27.2; ink = SOFT
    c.wash(rect(x, y - 1, w, 1), "#a9713f", glaze=True, soft=.4, alpha=.6)
    c.shape(rect(x, y, w, .6), pale(WOOD, .25), .06, ink=ink)
    for bx in (x + 1, x + w - 1.6): c.shape(P((bx, y), (bx + .6, y), (bx + .6, y - 1.2), (bx + .3, y - 1.5)), pale(WOOD, .25), .05, ink=ink)
    f = lambda q: pale(q, .34)
    jebena(c, x + 1.7, y + .6, 3.6, f(CLAY), .06, ink, shine=False)
    for k in range(5): c.shape(lathe(x + 4.6, y + .6 + k * .32, [(.5, 0), (1.25, .3)], 3), f((PAPER, "#c9d3cb")[k % 2]), .045, ink=ink)
    for k in range(2): cup(c, x + 6.7, y + .6 + k * .8, .95, .04, ink)
    p = lathe(x + 8.6, y + .6, [(.8, 0), (1, .3), (1, 1.7), (.7, 2.2)], 5); c.shape(p, f(GREEN), .06, ink=ink); c.shape(rect(x + 7.85, y + 2.7, 1.5, .4), f(GOLD), .05, ink=ink); cross(c, x + 8.6, y + 1.6, .55, f(GOLD_HI), .03, ink)
    hanging(c, x + .8, y - .1, 4.2, "garlic", .045, ink, .85); hanging(c, x + 9.4, y - .1, 4.6, "chili", .04, ink, .8)
    # Vaffeljern med hjerter, sleiv og kaffesil
    vx, vy = x + 5.1, y - 3.3
    c.ink([(vx, y), (vx, vy + 1.2)], .22, f(CLAY)); c.shape(ellipse(vx, vy, 1.45), f(CLAY_HI), .06, ink=ink)
    for k in range(5):
        a = math.pi / 2 + k * math.tau / 5; q = P((vx + .8 * math.cos(a), vy + .8 * math.sin(a))); d = P((math.cos(a), math.sin(a))); e = P((-d[1], d[0]))
        c.outline(spline([q - d * .6, q + e * .4 + d * .2, q + e * .2 + d * .48, q + d * .3, q - e * .2 + d * .48, q - e * .4 + d * .2], True), .05, color=PAPER, dry=0, alpha=.8)
    for lx, L in ((x + 2.6, 3.4), (x + 7.6, 3)):
        c.ink([(lx, y), (lx, y - L)], .16, f(WOOD_LO), dry=0); c.shape(ellipse(lx, y - L - .5, .5, .7), f(WOOD), .05, ink=ink)


WIN = (58.6, 16.4, 72, 33.6)


def window(c):
    x0, y0, x1, y1 = WIN; w, h = x1 - x0, y1 - y0
    c.wash(rect(x0 - 2, y0 - 2, w + 4, h + 4), "#9c6236", glaze=True, soft=.7, alpha=.5)
    c.shape(rect(x0 - 1.2, y0 - 1.2, w + 2.4, h + 2.4), pale(GREEN, .12), .09, corners=True, to=pale(GREEN_LO, .1))
    c.outline(rect(x0 - .35, y0 - .35, w + .7, h + .7), .08, color=GOLD, corners=True)
    for i in range(17):
        x = x0 - .3 + i * w / 16.
        c.wash(P((x - .28, y1 + .75), (x, y1 + 1.1), (x + .28, y1 + .75), (x, y1 + .4)), GOLD if i % 2 else CLAY, wob=0, tide=0)
    c.shape(rect(x0 - 1.9, y0 - 1.75, w + 3.8, .75), "#c49050", .08)


def panes(c):
    """Sprosser, rim i hjørnene og snø på karmen utenfor."""
    x0, y0, x1, y1 = WIN; w, h = x1 - x0, y1 - y0
    c.wash(rect(x0, y0, w, h), "#86a5c4", alpha=.1, wob=0, edge=0)
    for x in (x0, x0 + w / 2):
        for y, hh in ((y0, h * .62), (y0 + h * .62, h * .38)):
            X, Y = x + w / 2, y + hh
            drift = spline([(x, y + 1.5), (x + w * .1, y + .8), (x + w * .25, y + .45), (X - w * .1, y + .55), (X, y + 1.1)])
            c.wash(np.vstack([drift, P((X, y), (x, y))]), SNOW, to="#a9bed0", wob=.02, alpha=.95)
            for cx, cy, sx, sy in ((x, Y, 1, -1), (X, Y, -1, -1)):
                c.wash(P((cx, cy), (cx + sx * 2.4, cy), (cx, cy + sy * 2.6)), "#e6eff4", soft=.35, alpha=.5, tide=0)
                for _ in range(7):
                    a = c.rng.uniform(.1, 1.45); L = c.rng.uniform(1, 2.5); e = P((cx + sx * L * math.cos(a), cy + sy * L * math.sin(a)))
                    c.ink([(cx, cy), e], .06, "#f4f8fa", dry=0, alpha=.75, taper=(1, .1))
                    for t in (.45, .65, .85):
                        q = P((cx, cy)) * (1 - t) + e * t
                        for s in (-.6, .6): c.ink([q, q + .4 * (1.2 - t) * P((sx * math.cos(a + s), sy * math.sin(a + s)))], .04, "#f4f8fa", dry=0, alpha=.7)
    for r in (rect(x0 + w / 2 - .32, y0, .64, h), rect(x0, y0 + h * .62 - .3, w, .6)): c.shape(r, "#d8b06a", .08, corners=True)
    c.outline(rect(x0, y0, w, h), .12, True)


def icon(c):
    """Diptyk over hylla: to helgenfigurer med store øyne i en liten altertavle."""
    x, y = 73.9, 25.2; ink = SOFT
    c.wash(rect(x - .4, y - .5, 6.8, 8), "#9c6236", glaze=True, soft=.4, alpha=.55)
    for k in range(2):
        a = x + k * 3.05
        c.shape(np.vstack([P((a, y), (a + 2.95, y)), ellipse(a + 1.475, y + 5.6, 1.475, 1.7, 0, 180, 20)]), pale(WOOD, .1), .07, ink=ink)
        c.shape(np.vstack([P((a + .3, y + .35), (a + 2.65, y + .35)), ellipse(a + 1.475, y + 5.5, 1.17, 1.4, 0, 180, 20)]), pale((GREEN, GOLD)[k], .15), .05, ink=ink)
        rb = spline([(a + .5, y + .4), (a + .7, y + 2.6), (a + 1.475, y + 3.2), (a + 2.25, y + 2.6), (a + 2.45, y + .4)]); c.shape(rb, pale((RED, BLUE)[k], .1), .05, ink=ink)
        for u in (.9, 1.3, 1.7, 2.05): c.ink([(a + 1.475, y + 2.9), (a + u, y + .5)], .04, pale(GOLD_HI, .1), dry=0)
        face(c, a + 1.475, y + 4.4, .92, pale("#a9683f", .05), pale((GOLD, RED)[k], .1), None, .05, ink, look=(.6, -.6)[k])


# ---------- Møblene ----------

def cabinet_door(c, x, y, w, h, col, frame, line=.09, sym="diamond", knob=1):
    c.shape(rect(x, y, w, h), col, line, True, to=mix(col, INK, .22), dir=(.3, -1))
    c.wash(rect(x + .45, y + .45, w - .9, h - .9), mix(col, INK, .3), mottle=.35); c.wash(rect(x + .6, y + .6, w - 1.2, h - 1.2), mix(col, PAPER, .1), to=col, dir=(-.4, -1))
    c.outline(rect(x + .45, y + .45, w - .9, h - .9), line * .7, True); c.outline(rect(x + .8, y + .8, w - 1.6, h - 1.6), line * .5, True, color=frame, dry=.1)
    m = P((x + w / 2, y + h / 2)); r = min(w * .8, h) / 2 - 1.1
    if sym == "cross":
        cross(c, *m, r, GOLD, line * .6)
        for s in (-1, 1):
            for t in (-1, 1): c.wash(ellipse(m[0] + s * r * .62, m[1] + t * r * .62, r * .1), GOLD_HI, wob=0, tide=0)
    else:
        for k, q in ((1, GOLD), (.76, RED if col != RED else GREEN), (.5, GOLD), (.3, PAPER)):
            d = P((m[0] - r * .72 * k, m[1]), (m[0], m[1] + r * k), (m[0] + r * .72 * k, m[1]), (m[0], m[1] - r * k)); c.shape(d, q, line * .5, tide=0, wob=.01)
    for s in (-1, 1):
        for t in (-1, 1):
            q = P((x + w / 2 + s * (w / 2 - 1.05), y + h / 2 + t * (h / 2 - 1.05))); c.ink([q, q - P((s * .5, 0)), q - P((s * .75, t * .35))], line * .6, frame, dry=0, smooth=True); c.ink([q, q - P((0, t * .5)), q - P((s * .35, t * .75))], line * .6, frame, dry=0, smooth=True)
    k = P((x + (w - .25 if knob > 0 else .25), y + h / 2)); c.shape(ellipse(*k, .24), GOLD, line * .7); c.wash(ellipse(k[0] + .06, k[1] + .08, .08), GOLD_HI, wob=0, tide=0)


def counter():
    c = Canvas(52, 9, 78, seed=8)
    c.wash(rect(0, 0, 52, 9), GREEN, to=GREEN_LO, wob=0, cell=3)
    c.wash(rect(0, 0, 52, .95), "#33211b", wob=0); c.ink([(0, .95), (52, .95)], .1)
    # Mørkt felt der spillet setter inn de to skuffene
    c.shape(rect(1.4, 1.1, 12, 6.2), "#2a1a16", .1, True, mottle=.5)
    for y in (3.05, 4.9): c.ink([(1.6, y), (13.2, y)], .1, WOOD_LO, dry=.5)
    for i, x in enumerate(np.linspace(14.3, 45, 6)):
        if i == 3:  # komfyr med vindu inn til gloa
            c.shape(rect(x - .1, 1.15, 5.7, 6.35), CLAY, .1, True, to="#3a2c2b"); c.shape(rect(x + .55, 1.9, 4.4, 3.5), "#5c1f14", .09, True)
            c.glow(x + 2.75, 2.5, 3, "#ff9a3c", .85, 2.3)
            bread = np.vstack([ellipse(x + 2.75, 2.55, 1.55, 1.35, 0, 180, 24)]); c.shape(bread, "#c98836", .07, to="#8a4a20"); c.ink([(x + 2, 3.2), (x + 2.7, 3.55), (x + 3.5, 3.2)], .07, WOOD_LO, smooth=True, dry=0)
            for y in (2.45, 4.3): c.ink([(x + .6, y), (x + 4.9, y)], .06, CLAY_HI, dry=0)
            c.ink([(x + .7, 5.95), (x + 4.8, 5.95)], .24, INK, dry=0); c.ink([(x + .75, 5.98), (x + 4.75, 5.98)], .13, GOLD, dry=0)
            for k in range(4): c.shape(ellipse(x + .9 + k * 1.25, 6.85, .3), GOLD, .06); c.ink([(x + .9 + k * 1.25, 6.85), (x + .9 + k * 1.25 + .12, 7.08)], .06, dry=0)
        else:
            cabinet_door(c, x, 1.25, 5.5, 6.15, ("#3a7a62", "#2f6a55")[i % 2], GOLD, sym=("diamond", "cross")[i % 2], knob=1 if i % 2 == 0 else -1)
    # Kjøkkenhåndkle med tibeb over komfyrhåndtaket
    tx = 34.4
    t = spline([(tx, 6.1), (tx - .05, 4.6), (tx + .05, 2.6), (tx + 1.0, 2.5), (tx + 2, 2.65), (tx + 1.95, 4.6), (tx + 1.9, 6.1)]); c.shape(t, PAPER, .07, to=mix(PAPER, SHADE, .4), dir=(-1, -.5))
    tibeb(c, tx + .03, 2.85, 1.94, .55, line=.03); c.wash(rect(tx + .02, 3.6, 1.95, .1), RED, wob=0)
    for u in (.5, 1.3): c.ink([(tx + u, 5.9), (tx + u + .1, 3.8)], .035, SHADE, dry=0)
    c.wash(rect(0, 6.7, 52, 1), INK, glaze=True, soft=.3, alpha=.4)
    # Benkeplaten: lys kant som hun går på
    planks(c, 0, 7.55, 52, 1.45, 1, "#e0b878", .06, INK, False)
    tibeb(c, 0, 7.55, 52, .62, line=.05); c.wash(rect(0, 8.62, 52, .38), "#f8e6bb", wob=0, tide=0, mottle=.2)
    c.ink([(0, 8.95), (52, 8.95)], .1, taper=(1, 1), dry=.1); c.ink([(0, 7.55), (52, 7.55)], .1, taper=(1, 1)); c.ink([(.05, 0), (.05, 9)], .12, taper=(1, 1)); c.ink([(51.95, 0), (51.95, 9)], .12, taper=(1, 1))
    return c


def cupboard():
    c = Canvas(15, 10, 100, seed=9)
    c.wash(rect(0, 0, 15, 10), RED, to=RED_LO, wob=0)
    for x, k in ((.55, 1), (7.75, -1)): cabinet_door(c, x, 2, 6.7, 6.65, "#a83328", GOLD, sym="cross", knob=k)
    tibeb(c, 0, .15, 15, 1.5); c.wash(rect(0, 8.95, 15, 1.05), "#c0452f", wob=0)
    for i in range(20): c.shape(np.vstack([ellipse(.375 + i * .75, 8.95, .375, .33, 180, 360, 10)]), (GOLD, GREEN)[i % 2], .045, tide=0)
    c.wash(rect(0, 9.62, 15, .38), "#e2934f", wob=0, tide=0); c.ink([(0, 8.95), (15, 8.95)], .07)
    c.ink([(0, 9.95), (15, 9.95)], .1, taper=(1, 1), dry=.1)
    for a, b in (((.05, 0), (.05, 10)), ((14.95, 0), (14.95, 10)), ((0, .05), (15, .05))): c.ink([a, b], .11, taper=(1, 1))
    return c


def drawer():
    c = Canvas(5.4, 2.4, 120, seed=10)
    planks(c, 0, 0, 5.4, 2.4, 1, "#b87542", .05, INK, False)
    c.wash(rect(.35, .32, 4.7, 1.65), WOOD_LO, mottle=.4); c.wash(rect(.45, .42, 4.5, 1.45), "#c98a50", to=WOOD); c.outline(rect(.35, .32, 4.7, 1.65), .06, True); c.outline(rect(.6, .55, 4.2, 1.2), .035, True, color=GOLD)
    for s in (-1, 1): cross(c, 2.7 + s * 1.62, 1.15, .42, GOLD, .03)
    c.shape(spline([(1.9, 1.3), (2.7, 1.52), (3.5, 1.3), (3.3, .95), (2.7, .72), (2.1, .95)], True), GOLD, .06); c.wash(spline([(2.15, 1.2), (2.7, 1.33), (3.25, 1.2), (2.7, .98)], True), INK, wob=0); c.ink([(2.2, 1.36), (2.7, 1.44), (3.1, 1.38)], .05, GOLD_HI, dry=0, smooth=True)
    c.wash(rect(0, 2.12, 5.4, .28), "#e8b678", wob=0, tide=0)
    for a, b in (((0, 2.355), (5.4, 2.355)), ((0, .045), (5.4, .045)), ((.045, 0), (.045, 2.4)), ((5.355, 0), (5.355, 2.4))): c.ink([a, b], .09, taper=(1, 1), dry=.1)
    return c


def shelf():
    c = Canvas(7, .8, 120, seed=11, line=.06)
    c.wash(rect(0, 0, 7, .8), "#c48a50", to=WOOD, wob=0); tibeb(c, 0, .04, 7, .5, line=.03); c.wash(rect(0, .58, 7, .22), "#f0c98c", wob=0, tide=0)
    c.ink([(0, .57), (7, .57)], .04)
    for a, b in (((0, .765), (7, .765)), ((0, .03), (7, .03)), ((.03, 0), (.03, .8)), ((6.97, 0), (6.97, .8))): c.ink([a, b], .065, taper=(1, 1), dry=.1)
    return c


def spice_rack():
    c = Canvas(8, 2.1, 120, seed=12, line=.05)
    c.wash(rect(0, 1.3, 8, .8), "#c48a50", to=WOOD, wob=0)
    for i in range(16): c.wash(P((.25 + i * .5 - .2, 1.62), (.25 + i * .5, 1.8), (.25 + i * .5 + .2, 1.62), (.25 + i * .5, 1.44)), (RED, GREEN)[i % 2], wob=0, tide=0)
    c.wash(rect(0, 1.88, 8, .22), "#f0c98c", wob=0, tide=0)
    for a, b in (((0, 2.065), (8, 2.065)), ((0, 1.33), (8, 1.33)), ((.03, 1.3), (.03, 2.1)), ((7.97, 1.3), (7.97, 2.1))): c.ink([a, b], .065, taper=(1, 1), dry=.1)
    hanging(c, .7, 1.3, 1.05, "chili", .035, s=.42); hanging(c, 7.3, 1.3, 1.15, "garlic", .035, s=.5)
    for i, col in enumerate(("#c0391f", "#d99a2b", "#7d8a3c", "#8a4a20", "#c9682b")):
        x = 1.75 + i * 1.12; c.ink([(x, 1.3), (x, 1.12)], .05, dry=0)
        c.shape(lathe(x, .12, [(.24, 0), (.36, .1), (.36, .62), (.24, .76)], 5), "#e9e2c8", .045, alpha=.85); c.wash(lathe(x, .16, [(.22, 0), (.32, .08), (.32, .46)], 4), col, wob=.01); c.shape(rect(x - .27, .86, .54, .22), WOOD_LO, .04)
        c.ink([(x + .22, .3), (x + .23, .72)], .04, "#fffdf0", dry=0, alpha=.8)
    c.ink([(.7, .1), (.72, 0)], .03); return c


# ---------- Tingene på benken ----------

def berbere_jar():
    c = Canvas(1.7, 1.8, 240, seed=13, line=.05)
    b = lathe(.85, .02, [(.68, 0), (.81, .1), (.81, 1.02), (.66, 1.3)], 8)
    c.wash(b, "#e9e2c8", alpha=.9, wob=.004); c.wash(lathe(.85, .07, [(.6, 0), (.74, .08), (.74, .98)], 6), "#b5301c", to="#8a1f14", mottle=.6, cell=.4, wob=.02)
    for _ in range(150): c.wash(ellipse(c.rng.uniform(.18, 1.52), c.rng.uniform(.14, 1), .014), ("#e0672f", "#5f120d")[int(c.rng.integers(2))], wob=0, tide=0, edge=0)
    c.shape(rect(.36, .34, .98, .46), PAPER, .035); cross(c, .85, .57, .2, RED, .018)
    c.ink([(1.48, .3), (1.5, .95)], .07, "#fff8ea", dry=0, alpha=.75); c.ink([(.24, .85), (.25, 1.08)], .04, "#fff8ea", dry=0, alpha=.6)
    c.outline(b, .055); c.shape(rect(.13, 1.3, 1.44, .47), "#c98836", .055, True, to=WOOD, wob=.004); tibeb(c, .16, 1.33, 1.38, .26, line=.02); c.ink([(.14, 1.775), (1.56, 1.775)], .055, taper=(1, 1), dry=0)
    return c


def cup_():
    c = Canvas(1.7, 1.3, 240, seed=14, line=.05); cup(c, .85, .02, 1.255, .055, r=.655); c.ink([(.04, 1.275), (1.66, 1.275)], .05, taper=(.9, .9), dry=0); return c


def injera():
    c = Canvas(5, 1.6, 128, seed=15, line=.06, size=(640, 204))
    p = lathe(2.5, .02, [(1.6, 0), (2.42, .12), (2.44, .24)], 4); c.shape(p, "#c98836", .06); tibeb(c, .3, .05, 4.4, .16, line=.0)
    for i in range(8):
        y = .27 + i * .155; w = 2.3 + c.rng.uniform(-.1, .06); dx = c.rng.uniform(-.05, .05)
        q = spline([(2.5 + dx - w, y + .06), (2.5 + dx - w + .12, y + .16), (2.5, y + .19), (2.5 + dx + w - .12, y + .16), (2.5 + dx + w, y + .06), (2.5 + dx + w - .15, y - .02), (2.5, y - .03), (2.5 + dx - w + .15, y - .02)], True)
        c.shape(q, ("#e3c596", "#d6b27e", "#ead2a8")[i % 3], .035, to="#b98d58", wob=.012, mottle=.35, cell=.5)
        for _ in range(26): c.wash(ellipse(2.5 + c.rng.uniform(-w + .2, w - .2), y + .07 + c.rng.uniform(-.04, .06), .022, .014), "#9a6b3c", wob=0, tide=0, edge=0, alpha=.8)
    c.ink([(.32, 1.565), (4.68, 1.565)], .05, taper=(.3, .3), dry=.1); return c


def mesob_lid():
    c = Canvas(5.8, 5, 120, seed=16, line=.07)
    def half(y): return np.interp(y, [0, .5, 1, 2.2, 3.4, 4.15, 4.35, 4.6, 5], [2.86, 2.84, 2.62, 1.9, .95, .4, .3, .42, .2])
    ys = np.linspace(.03, 4.96, 60); L = np.stack([2.9 - half(ys), ys], 1); R = np.stack([2.9 + half(ys), ys], 1)[::-1]; body = np.vstack([L, R])
    c.wash(body, "#e0b767", to="#c08a42", dir=(-1, -.6), wob=.01)
    def band(y0, y1, col): c.wash(P((2.9 - half(y0), y0), (2.9 + half(y0), y0), (2.9 + half(y1), y1), (2.9 - half(y1), y1)), col, wob=.006, mottle=.35, tide=0)
    band(.55, .95, RED); band(3.35, 3.6, RED); band(4.2, 4.34, GREEN)
    def zig(y0, y1, n, col, up=True):
        t = []
        for i in range(n):
            a, b, m = (2 * i / n - 1), (2 * (i + 1) / n - 1), (2 * (i + .5) / n - 1); s = lambda u: math.sin(u * math.pi / 2)
            lo, hi = (y0, y1) if up else (y1, y0); t.append(P((2.9 + s(a) * half(lo), lo), (2.9 + s(m) * half(hi), hi), (2.9 + s(b) * half(lo), lo)))
        c.wash(t, col, wob=.008, tide=0, mottle=.35)
    zig(1, 2, 9, RED); zig(2.05, 1.15, 9, GREEN, True); zig(2.15, 3.3, 7, CLAY_HI); zig(3.3, 2.5, 7, GOLD); zig(.08, .5, 14, GREEN)
    for y in np.arange(.14, 4.9, .145): c.ink([(2.9 + half(y) * math.sin(u) , y - .09 * math.cos(u)) for u in np.linspace(-1.55, 1.55, 14)], .025, WOOD_LO, dry=0, alpha=.6, taper=(1, 1))
    for y in np.arange(.2, 4.2, .29):
        for u in np.linspace(-.95, .95, int(half(y) * 9)): c.ink([(2.9 + half(y) * u, y - .05), (2.9 + half(y) * u + .05, y + .06)], .022, WOOD_LO, dry=0, alpha=.5)
    c.wash(np.vstack([L, P((2.9 - .1, 4.9), (1.6, 0))]), WOOD, glaze=True, soft=.25, alpha=.45); c.ink([(4.75, .9), (4.2, 2.1), (3.6, 3.2)], .12, GOLD_HI, dry=.5, smooth=True, alpha=.5, taper=(.1, .1))
    c.outline(body, .075); c.ink([(.05, .04), (5.75, .04)], .07, taper=(1, 1)); return c


def mitad():
    c = Canvas(6.4, 6.4, 100, seed=17, line=.08); m = 3.2
    c.shape(ellipse(m, m, 3.15), CLAY, .08, to="#40322f", mottle=.5); c.wash(ellipse(m, m, 2.75), "#3a2d2b", to="#241b1c", mottle=.6); c.outline(ellipse(m, m, 2.75), .06)
    for r in (2.3, 1.8, 1.3, .8): c.ink(ellipse(m, m, r, a0=c.rng.uniform(0, 90), a1=c.rng.uniform(260, 340)), .035, CLAY_HI, dry=.3, alpha=.6)
    c.ink(ellipse(m, m, 2.96, a0=10, a1=85), .1, "#a07a58", dry=.4, taper=(.05, .05)); c.ink(ellipse(m, m, 2.5, a0=20, a1=70), .05, GOLD, dry=.3, alpha=.6, taper=(.05, .05))
    for i in range(24):
        a = i * math.tau / 24; c.wash(ellipse(m + 2.95 * math.cos(a), m + 2.95 * math.sin(a), .045), GOLD, wob=0, tide=0, alpha=.8)
    return c


def beans():
    c = Canvas(2.2, 2.3, 200, seed=18, line=.055)
    for x, y, a in ((.2, .13, .4), (1.98, .12, -.5), (1.72, .1, .2)): bean(c, x, y, .15, a)
    p = spline([(.32, .03), (.08, .5), (.22, 1.1), (.72, 1.5), (.5, 2.05), (.75, 2.2), (1.1, 2.27), (1.5, 2.2), (1.72, 2.02), (1.48, 1.5), (1.95, 1.1), (2.1, .5), (1.88, .03), (1.1, .03)], True)
    c.wash(p, "#cfa468", to="#a8743f", dir=(-.7, -1), cell=.6)
    c.clipped(lambda: [c.ink([(.1, v), (2.1, v + .05)], .012, WOOD_LO, dry=0, alpha=.22) for v in np.linspace(.1, 2.2, 26)])
    c.outline(p, .06)
    for a, b in (((.75, 1.42), (.5, .8)), ((.98, 1.42), (.9, .7)), ((1.25, 1.42), (1.4, .8)), ((1.42, 1.42), (1.72, .95)), ((.8, 1.65), (.72, 2.05)), ((1.1, 1.65), (1.1, 2.15)), ((1.38, 1.65), (1.5, 2.05))): c.ink([a, b], .035, WOOD_LO, dry=0)
    c.wash(rect(.66, 1.44, .9, .17), RED, wob=.01); c.outline(rect(.66, 1.44, .9, .17), .035)
    c.ink([(1.4, 1.5), (1.75, 1.25), (1.68, 1)], .06, RED, dry=0, smooth=True)
    bean(c, 1.1, .68, .38, .5); return c


def bean(c, x, y, r, a):
    p = ellipse(0, 0, r, r * .68); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]], np.float32); f = lambda q: np.asarray(q, np.float32) @ R.T + P((x, y))
    c.shape(f(p), "#5a2f1a", max(.03, r * .13), wob=.004, tide=0); c.ink(f([(-r * .8, 0), (-r * .3, r * .14), (r * .3, -r * .14), (r * .8, 0)]), r * .13, dry=0, smooth=True); c.ink(f([(-r * .4, r * .42), (r * .3, r * .46)]), r * .08, "#b87a4a", dry=0)


# ---------- Flatene sett ovenfra ----------

def floor():
    c = Canvas(100, 33, 24, seed=19, line=.1)
    for r in range(11):
        x = -c.rng.uniform(0, 12)
        while x < 100:
            w = c.rng.uniform(13, 24); y = r * 3
            c.wash(rect(x, y, w, 3), mix("#a8663a", ("#7a4527", "#c4864e")[int(c.rng.integers(2))], c.rng.uniform(0, .5)), wob=0, mottle=.4, cell=3)
            for _ in range(5):
                a, b, v = x + c.rng.uniform(0, w * .5), x + w * c.rng.uniform(.55, 1), y + c.rng.uniform(.4, 2.6); c.ink([(a, v), ((a + b) / 2, v + c.rng.uniform(-.3, .3)), (b, v)], .07, "#6b3b24", dry=.4, smooth=True, alpha=.5)
            if c.rng.random() < .5:
                k = P((x + w * c.rng.uniform(.2, .8), y + 1.5)); [c.outline(ellipse(*k, q, q * .5), .06, color="#6b3b24", alpha=.6, dry=0) for q in (.3, .6)]
            c.ink([(x, y), (x, y + 3)], .1); x += w
        c.ink([(0, r * 3), (50, r * 3 + .05), (100, r * 3)], .11, dry=.3, taper=(1, 1))
    c.wash(rect(-2, 27, 104, 8), "#6b3b24", glaze=True, soft=1.6, alpha=.65, wob=0)
    c.glow(42, 16, 34, "#ffcf80", .28, 15)
    return c


def counter_top():
    c = Canvas(52, 6.9, 48, seed=20, line=.06, size=(2496, 332))
    for r in range(3): planks(c, 0, r * 2.3, 52, 2.3, 1, ("#e6c388", "#dfb877", "#e9cb95")[r], .05, INK, False); c.ink([(0, r * 2.3), (52, r * 2.3)], .06, SOFT, taper=(1, 1))
    c.wash(rect(-1, 5, 54, 3), WOOD, glaze=True, soft=.7, alpha=.5, wob=0)
    for _ in range(60): c.wash(ellipse(c.rng.normal(33.5, 2), c.rng.uniform(1, 4.6), c.rng.uniform(.02, .06)), RED, wob=0, tide=0, alpha=.8)
    c.outline(ellipse(24, 2.4, .7, .6), .06, color=WOOD_LO, alpha=.5); return c


# ---------- Pynt uten kollisjon ----------

def curtain(side):
    c = Canvas(4.6, 22, 60, seed=30 + side, line=.07); f = (lambda x: x) if side == 0 else (lambda x: 4.6 - x); q = lambda pts: [(f(x), y) for x, y in pts]
    p = spline(q([(.1, 21.6), (.15, 14), (.1, 9), (.3, .35), (1.4, .15), (2.6, .4), (3, 4), (2.2, 8.4), (3, 13), (4.4, 21.6)]))
    c.wash(p, PAPER, to=mix(PAPER, SHADE, .45), dir=(1 if side == 0 else -1, -.3), alpha=.96)
    for a in ([(.9, 21.3), (.8, 15), (.9, 9)], [(2, 21.3), (1.6, 15), (1.3, 9.2)], [(3.2, 21.3), (2.4, 14), (1.7, 9.2)]):
        c.wash(P(*[(f(x - .25), y) for x, y in a] + [(f(x + .25), y) for x, y in a[::-1]]), SHADE, glaze=True, soft=.12, alpha=.6); c.ink(q(a), .05, SOFT, smooth=True, dry=.3)
    for a in ([(.9, 8), (.9, 4), (1, .4)], [(1.7, 8), (1.9, 4), (1.9, .4)]): c.ink(q(a), .05, SOFT, smooth=True, dry=.3)
    x0 = .3 if side == 0 else 4.6 - 2.72; tibeb(c, x0, 1.1, 2.42, 1.15, line=.04); c.wash(rect(x0, 2.5, 2.45, .12), RED, wob=0); c.wash(rect(x0, 2.75, 2.5, .08), GOLD, wob=0)
    for i in range(16): u = x0 + .05 + i * .155; c.ink([(u, .3), (u + .03, 0.02)], .035, PAPER, dry=0)
    c.outline(p, .075); c.shape(spline(q([(.05, 8.3), (1.1, 8.1), (2.35, 8.4), (2.3, 9), (1.1, 8.75), (.05, 9)]), True), RED, .06)
    return c


def valance():
    c = Canvas(18.6, 4, 60, seed=33, line=.07)
    c.ink([(.2, 3.5), (18.4, 3.5)], .42, INK, dry=0, taper=(1, 1)); c.ink([(.25, 3.53), (18.35, 3.53)], .26, GOLD, dry=.1, taper=(1, 1))
    for x in (.3, 18.3): c.shape(ellipse(x, 3.5, .3), GOLD_HI, .06)
    n = 6; w = 17 / n
    for i in range(n):
        x = .8 + i * w; e = [(x + w * t, 1.6 - .95 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 14)]
        c.wash(np.array([(x, 3.7), (x + w, 3.7)] + e[::-1]), PAPER, to=mix(PAPER, SHADE, .4), wob=.01)
        for d, col in ((.28, RED), (.44, GOLD), (.54, GREEN)): c.ink([(a, b + d) for a, b in e], .12, col, dry=0, taper=(1, 1))
        for t in (.25, .5, .75): c.ink([(x + w * t, 3.6), (x + w * (.5 + (t - .5) * .6), 2.1)], .04, SOFT, dry=.2)
        c.ink(e, .07, taper=(1, 1)); c.ink([(x, 3.7), (x, 1.6)], .06); c.ink([(x + w, 3.7), (x + w, 1.6)], .06)
        for k in range(4): a = e[2 + k * 3]; c.ink([a, (a[0], a[1] - .3)], .05, RED, dry=0)
    return c


def sill():
    """Vinduskarmen: sjuarmet adventsstake og basilikum (besobila) i krukke."""
    c = Canvas(15, 7.4, 80, seed=34, line=.06)
    for k in range(7):  # stake
        u = k - 3; x = 6.6 + u * .95; top = 1.9 + (3 - abs(u)) * .62
        if u: c.ink([(6.6, .5 + (3 - abs(u)) * .12), (6.6 + u * .6, .6 + (3 - abs(u)) * .2), (x, top - .25)], .26, INK, dry=0, smooth=True, taper=(1, 1)); c.ink([(6.6, .5 + (3 - abs(u)) * .12), (6.6 + u * .6, .6 + (3 - abs(u)) * .2), (x, top - .25)], .14, RED, dry=0, smooth=True, taper=(1, 1))
        else: c.ink([(x, .3), (x, top)], .3, INK, dry=0, taper=(1, 1)); c.ink([(x, .3), (x, top)], .18, RED, dry=0, taper=(1, 1))
        c.shape(rect(x - .32, top - .2, .64, .22), GOLD, .05); c.shape(rect(x - .16, top + .02, .32, 1), PAPER, .05)
    for k in range(7):
        x, top = 6.6 + (k - 3) * .95, 1.9 + (3 - abs(k - 3)) * .62 + 1.05
        c.wash(ellipse(x, top + .28, .62), "#ffc65a", soft=.28, alpha=.55, tide=0); c.shape(spline([(x - .13, top + .15), (x, top + .02), (x + .13, top + .15), (x, top + .62)], True), "#ffe08a", .035, ink=SIENNA, tide=0)
    c.shape(P((5.2, 0.02), (8, 0.02), (7.5, .5), (5.7, .5)), RED, .06); tibeb(c, 5.6, .1, 2, .3, line=.02)
    for px, s in ((12.4, 1), (1.7, .8)):
        for i in range(34):
            a = c.rng.uniform(.1, math.pi - .1); L = c.rng.uniform(1.2, 3.4) * s; b = P((px, 1.7 * s)); e = b + P((L * math.cos(a) * .75, L * math.sin(a))); 
            c.ink([b, (b + e) / 2 + P((0, .3)), e], .05, GREEN_LO, dry=0, smooth=True)
            d = (e - b) / max(L, .1); nrm = P((-d[1], d[0])); r = .42 * s
            c.shape(spline([e - d * r, e + nrm * r * .5, e + d * r, e - nrm * r * .5], True), ("#4f8a52", GREEN, "#78a05a")[i % 3], .04, tide=0, wob=.01); c.ink([e - d * r * .8, e + d * r * .7], .025, GREEN_LO, dry=0)
        c.shape(lathe(px, .03, [(.75 * s, 0), (1.05 * s, 1.35 * s)], 3), "#b8562f", .07, to="#8a3a22"); c.shape(rect(px - 1.2 * s, 1.35 * s, 2.4 * s, .42 * s), "#c9683b", .06)
        c.ink([(px - .85 * s + i * .24 * s, (.75 + .16 * (i % 2)) * s) for i in range(8)], .05, GOLD_HI, dry=0)
    return c


def lamp():
    c = Canvas(9, 18, 60, seed=35, line=.08)
    c.ink([(4.5, 18), (4.5, 6)], .1, INK, taper=(1, 1), dry=0)
    half = lambda y: np.interp(y, [.8, 1.6, 3, 4.6, 5.7, 6.2], [3.9, 3.75, 3.1, 1.9, .8, .4])
    c.wash(ellipse(4.5, .95, 3.6, .62), "#ffe7a3", soft=.12, tide=0); ys = np.linspace(.8, 6.2, 40); p = np.vstack([np.stack([4.5 - half(ys), ys], 1), np.stack([4.5 + half(ys), ys], 1)[::-1]])
    c.wash(p, "#eec573", to="#c08a42", dir=(0, 1))
    for y0, y1, n, col in ((1, 2.1, 12, RED), (2.4, 3.4, 10, GREEN), (3.7, 4.8, 8, CLAY_HI)):
        s = lambda u: math.sin(u * math.pi / 2); c.wash([P((4.5 + s(2 * i / n - 1) * half(y0), y0), (4.5 + s((2 * i + 1) / n - 1) * half(y1), y1), (4.5 + s((2 * i + 2) / n - 1) * half(y0), y0)) for i in range(n)], col, wob=.01, tide=0)
    for y in np.arange(1, 6, .22): c.ink([(4.5 + half(y) * math.sin(u), y - .12 * math.cos(u)) for u in np.linspace(-1.55, 1.55, 14)], .035, WOOD_LO, dry=0, alpha=.6, taper=(1, 1))
    c.glow(4.5, .9, 3.6, "#ffe7a3", .5, 1.6); c.outline(p, .09); c.wash(ellipse(4.5, .72, .62, .55), "#fff2c4", wob=0, tide=0)
    for i in range(19): u = -1 + i / 9; c.ink([(4.5 + 3.85 * u, .85 - .3 * math.sqrt(max(0, 1 - u * u))), (4.5 + 3.85 * u, .3 - .3 * math.sqrt(max(0, 1 - u * u)))], .06, RED if i % 2 else GOLD, dry=0)
    return c


def pot():
    """Gryte med doro wot på kokeplata."""
    c = Canvas(6.4, 5, 100, seed=36, line=.07)
    c.shape(rect(.5, .03, 5.4, .4), CLAY, .06)
    for s in (-1, 1): c.outline(ellipse(3.2 + s * 2.65, 2.5, .5, .42), .22, dry=0); c.outline(ellipse(3.2 + s * 2.65, 2.5, .5, .42), .1, color=GOLD, dry=0)
    c.shape(lathe(3.2, .42, [(2.1, 0), (2.5, .25), (2.6, 1.5), (2.5, 2.7)], 7), "#b8472e", .08, to="#7a2320", dir=(-1, -.6)); tibeb(c, .72, 1.5, 4.96, .75, line=.03)
    c.ink([(5.3, .9), (5.42, 1.35)], .1, "#f3b08a", dry=.3); c.shape(rect(.55, 3, 5.3, .3), GOLD, .06)
    sauce = spline([(.8, 3.3), (1.4, 3.62), (2.4, 3.5), (3.2, 3.75), (4.2, 3.55), (5, 3.66), (5.6, 3.3)]); c.shape(sauce, "#a02a16", .07, to="#c4481f")
    c.shape(ellipse(2.2, 3.62, .5, .36), PAPER, .06); c.shape(ellipse(3.9, 3.66, .46, .33), PAPER, .06); c.ink([(3, 3.65), (4.3, 4.9)], .3, dry=0, taper=(1, 1)); c.ink([(3, 3.65), (4.28, 4.88)], .18, WOOD, dry=0, taper=(1, 1))
    c.haze("#d9b57c", .16); return c


def back_jars():
    """Rekke med krukker bakerst på benken, i skyggen under skapet."""
    c = Canvas(12.6, 4.3, 90, seed=37, line=.06); x = .2
    kinds = [("#d9a441", 1.7, 2.6), ("#7a8a45", 1.4, 3.3), ("#8a4a20", 1.9, 2.2), ("#b5301c", 1.5, 3), ("#e3c596", 1.8, 3.6), ("#4a2a1c", 1.5, 2.4)]
    for i, (col, w, h) in enumerate(kinds):
        m = x + w / 2; r = w / 2 - .06
        c.wash(lathe(m, .03, [(r * .85, 0), (r, .15), (r, h - .8), (r * .75, h - .45)], 5), "#d8d2b4", alpha=.88); c.wash(lathe(m, .08, [(r * .78, 0), (r * .9, .12), (r * .9, h * .62)], 4), col, mottle=.55, cell=.5, wob=.03)
        for _ in range(28): c.wash(ellipse(m + c.rng.uniform(-r * .8, r * .8), c.rng.uniform(.25, h * .6), .05, .035), mix(col, (INK, PAPER)[int(c.rng.integers(2))], .4), wob=0, tide=0, edge=0)
        c.outline(lathe(m, .03, [(r * .85, 0), (r, .15), (r, h - .8), (r * .75, h - .45)], 5), .065); c.shape(rect(m - r * .85, h - .48, r * 1.7, .5), (WOOD, RED, GREEN)[i % 3], .06, True)
        c.ink([(m + r * .68, .5), (m + r * .7, h * .6)], .06, "#fff8ea", alpha=.6, dry=0); x += w + .1
    jebena(c, 11.35, .03, 3.4, line=.06); c.haze("#d9b57c", .42); return c


def onions():
    """Flettet kurv med løk, tomat og ingefær."""
    c = Canvas(6, 3.8, 90, seed=38, line=.06)
    for x, y, r, col in ((1.4, 2, .75, "#a8475a"), (2.6, 2.4, .85, "#c98836"), (3.9, 2.3, .8, "#a8475a"), (4.8, 1.9, .65, "#c43a22"), (3.2, 1.9, .7, "#c43a22")):
        p = spline([(x, y + r * 1.35), (x - r * .35, y + r * .85), (x - r, y), (x, y - r * .9), (x + r, y), (x + r * .35, y + r * .85)], True) if col != "#c43a22" else ellipse(x, y, r, r * .85)
        c.shape(p, col, .06, to=mix(col, RED_LO, .5)); 
        if col != "#c43a22": [c.ink([(x, y + r), (x + u * r, y), (x + u * r * .4, y - r * .7)], .035, mix(col, INK, .5), dry=0, smooth=True) for u in (-.6, -.1, .4)]
        c.ink([(x + r * .45, y + r * .45), (x + r * .62, y + r * .1)], .07, "#f7dcae", dry=.2, smooth=False)
    b = lathe(3, .03, [(1.9, 0), (2.5, .7), (2.75, 1.7)], 6); c.wash(b, "#d9ae60", to="#b07a38"); h = lambda y: np.interp(y, [0, .7, 1.7], [1.9, 2.5, 2.75])
    for y in np.arange(.15, 1.7, .22):
        c.ink([(3 - h(y), y), (3 + h(y), y)], .035, WOOD_LO, dry=0, alpha=.8, taper=(1, 1))
        for u in np.linspace(-.95, .95, 22): c.ink([(3 + u * h(y), y), (3 + u * h(y) + .08, y + .2)], .035, WOOD_LO, dry=0, alpha=.6)
    c.wash([P((3 + (i - 7) * .36 - .16, .75), (3 + (i - 7) * .36, 1.25), (3 + (i - 7) * .36 + .16, .75)) for i in range(15)], RED, wob=.01, tide=0); c.outline(b, .07); c.shape(rect(.2, 1.62, 5.6, .26), "#c98836", .06); c.haze("#d9b57c", .16); return c


def teff_sack():
    """Sekk med teff, kost og en liten krakk ved veggen."""
    c = Canvas(10, 9.6, 80, seed=39, line=.08)
    c.ink([(8.6, 1.6), (9.2, 9.4)], .4, dry=0, taper=(1, 1)); c.ink([(8.6, 1.6), (9.2, 9.35)], .24, WOOD, dry=0, taper=(1, 1))
    for i in range(16): c.ink([(8.65, 2.2), (8.3 + i * .05, 1.3), (7.7 + i * .125, .08)], .1, ("#c98836", "#a5653a", "#dcae5c")[i % 3], dry=.2, smooth=True)
    c.ink([(8.2, 1.9), (9.1, 1.9)], .2, RED, dry=0); 
    p = spline([(.4, .05), (.1, 1.8), (.45, 4.4), (.9, 5.6), (1.3, 6.1), (3, 5.85), (4.8, 6.15), (5.3, 5.5), (5.7, 4.2), (6, 1.7), (5.6, .05), (3, .05)], True); c.shape(p, "#dcc08a", .09, to="#a98350", dir=(-.7, -1))
    c.wash(spline([(1.1, 5.95), (2, 6.7), (3.1, 6.95), (4.3, 6.6), (5, 5.95), (3, 5.6)], True), "#b98a58", mottle=.6, cell=.5); c.outline(spline([(1.1, 5.95), (2, 6.7), (3.1, 6.95), (4.3, 6.6), (5, 5.95), (3, 5.6)], True), .07)
    for _ in range(80): c.wash(ellipse(c.rng.normal(3, .9), c.rng.uniform(5.9, 6.6), .05), "#7a4f2c", wob=0, tide=0, edge=0)
    c.shape(spline([(.8, 5.7), (3, 5.35), (5.3, 5.75), (5.4, 5.2), (3, 4.85), (.7, 5.2)], True), "#ead2a0", .07)
    c.clipped(lambda: [c.ink([(.1, v), (3, v - .12), (6, v)], .025, WOOD_LO, smooth=True, dry=0, alpha=.4) for v in np.linspace(.4, 4.7, 17)])
    cross(c, 3, 2.7, 1.35, RED, .05); 
    for a in ([(1, 5), (.8, 3.4), (1.1, 1)], [(5.1, 5), (5.3, 3.2), (4.9, .9)], [(1.8, 4.9), (1.7, 4.2)]): c.ink(a, .06, WOOD_LO, smooth=True, dry=.3)
    return c


def stool():
    """Trebeint krakk (berchuma) med en ullsokk som tørker."""
    c = Canvas(5.6, 5, 80, seed=40, line=.08)
    for a, b in (((1.2, 3.9), (.5, .1)), ((4.4, 3.9), (5.1, .1)), ((2.8, 3.9), (2.85, .5))): c.ink([a, b], .62, dry=0, taper=(1, .8)); c.ink([a, b], .45, WOOD_LO, dry=.1, taper=(1, .8))
    c.shape(spline([(.2, 4.4), (.5, 3.85), (2.8, 3.6), (5.1, 3.85), (5.4, 4.4), (4.8, 4.75), (2.8, 4.9), (.8, 4.75)], True), WOOD, .08, to=WOOD_LO)
    c.wash(ellipse(2.8, 4.45, 2, .26), "#c98a50", wob=.02); c.ink([(.6 + i * .3, 4.02 - .22 * math.sin(math.pi * i / 15) + .13 * (i % 2)) for i in range(16)], .06, GOLD, dry=0); return c


def rug():
    c = Canvas(20, 6, 40, seed=41, line=.07)
    c.wash(rect(.6, 0, 18.8, 6), "#8e2a26", wob=.02); 
    for y in (0, 5.1): tibeb(c, .6, y, 18.8, .9, line=.04)
    for i in range(6):
        m = P((2.2 + i * 3.12, 3))
        for r, col in ((1.75, GOLD), (1.4, GREEN), (1, "#c9a15a"), (.6, RED), (.25, PAPER)): c.wash(P(m - (r * .85, 0), m + (0, r), m + (r * .85, 0), m - (0, r)), col, wob=.01, tide=0)
    for y in np.arange(.1, 6, .16): c.ink([(.6, y), (19.4, y)], .025, INK, dry=0, alpha=.18, taper=(1, 1)); [c.ink([(a, y), (b, y + .03)], .05, PAPER, dry=0) for a, b in ((.6, .02), (19.4, 19.98))]
    c.outline(rect(.6, .04, 18.8, 5.92), .08, True); return c


def glow():
    c = Canvas(4, 4, 64); d = np.hypot(*(np.mgrid[0:256, 0:256] - 127.5)) / 127.5; t = np.clip(1 - d, 0, 1); c.rgb[:] = rgb("#ffcc74"); c.a[:] = (t * t * (3 - 2 * t)) ** 1.4 * .8; return c


def side():
    """Vask i grått som spillet farger, til sidene og toppen på skap, skuffer og hyller."""
    c = Canvas(4, 4, 64, seed=42, line=.05); c.wash(rect(0, 0, 4, 4), "#ece6de", mottle=.7, edge=.0, wob=0, cell=1.3, tide=.25)
    for y in (.7, 1.5, 2.2, 3.1): c.ink([(0, y), (2, y + c.rng.uniform(-.12, .12)), (4, y)], .04, "#8a7f78", smooth=True, dry=.4, alpha=.6)
    c.outline(rect(.03, .03, 3.94, 3.94), .07, True, taper=(1, 1)); return c


# ---------- Forgrunnen: nesten svart ----------

DARK = "#2b1a17"


def foreground_left():
    c = Canvas(12, 4, 80, seed=50, line=.14)
    f = lambda x: 3.86 - .010 * x * x - .0011 * x ** 3.2
    top = [(x, f(x)) for x in np.linspace(0, 10.6, 30)]; p = np.array(top + [(11.9, .02), (0, .02)], np.float32)
    c.wash(p, "#3a221b", to=DARK, wob=.01)
    for r in range(5):
        y = 2.9 - r * .85; n = 12
        c.wash([P((i - .45, y - r * .0 - .008 * i * i - .32), (i, y - .008 * i * i + .32), (i + .45, y - .008 * i * i - .32)) for i in range(n - r // 2)], ("#6d1a1c", "#5b3b1d", "#23382f")[r % 3], wob=.02, tide=0)
    for k in range(9): c.ink([(x, f(x) - .3 - k * .42) for x in np.linspace(0, 11.5 - k * .1, 20)], .05, INK, dry=0, alpha=.7)
    m = c.a.copy(); ok = c._mask([c.px(p)], (0, 0, c.W, c.H)); c.a = np.minimum(m, ok)
    c.ink(top, .2, INK, taper=(1, .3)); c.ink([(x, f(x) - .16) for x in np.linspace(0, 9, 20)], .07, "#a8743f", dry=.5, taper=(.6, .05)); c.a = np.maximum(c.a, 0); return c


def foreground_right():
    c = Canvas(7, 6.5, 80, seed=51, line=.12); jebena(c, 3.02, .03, 5.98, "#2a1c1a", .12, INK, band=True); return c


def foreground_hang():
    """Tørkede urter og chili som henger nær kameraet."""
    c = Canvas(9, 12, 50, seed=52, line=.12); hanging(c, 2, 12, 9.5, "chili", .09, INK, 1.8); hanging(c, 6.6, 12, 7.6, "garlic", .09, INK, 1.7)
    c.wash(rect(0, 0, 9, 12), "#3b241d", glaze=True, alpha=.86, wob=0, edge=0); return c


# ---------- Lagre ----------

GAME = {  # navn: (funksjon, piksler) som i game/README.md
    "background": (background, (4000, 1840)), "mitad": (mitad, (640, 640)), "floor": (floor, (2400, 792)), "counter_top": (counter_top, (2496, 332)),
    "injera": (injera, (640, 204)), "mesob_lid": (mesob_lid, (696, 600)), "berbere_jar": (berbere_jar, (408, 432)), "cup": (cup_, (408, 312)), "beans": (beans, (440, 460)),
    "shelf": (shelf, (840, 96)), "spice_rack": (spice_rack, (960, 252)), "counter": (counter, (4056, 702)), "cupboard": (cupboard, (1500, 1000)), "drawer": (drawer, (648, 288)),
    "foreground_left": (foreground_left, (960, 320)), "foreground_right": (foreground_right, (560, 520)),
}
# Pynt: navn, funksjon, x, y, bredde, høyde, dybde. flat = ligger på gulvet, fra dybde z og bakover.
LAYERS = [
    ("outside", outside, 42, 10, 54, 40, -24, {}),
    ("sill", sill, 58, 15.4, 15, 7.4, -6.6, {}),
    ("curtain_left", lambda: curtain(0), 56.6, 14.2, 4.6, 22, -6.4, {}),
    ("curtain_right", lambda: curtain(1), 69.6, 14.2, 4.6, 22, -6.4, {}),
    ("valance", valance, 56, 32.6, 18.6, 4, -6.3, {}),
    ("teff_sack", teff_sack, 15.6, 0, 10, 9.6, -5.6, {}),
    ("stool", stool, -1.2, 0, 5.6, 5, -4.4, {}),
    ("rug", rug, 1.5, .02, 20, 6, 1.5, {"flat": True}),
    ("onions", onions, 26.15, 9, 3.8, 2.4, -5.6, {}),
    ("pot", pot, 34.4, 9, 6.4, 5, -5.2, {"steam": [3.2, 4.4]}),
    ("back_jars", back_jars, 43.2, 9, 12.6, 4.3, -5.8, {}),
    ("lamp", lamp, 29.5, 31.6, 9, 18, -3.4, {"swing": True}),
    ("foreground_hang", foreground_hang, 14.5, 31, 9, 12, 9, {"foreground": True, "swing": True}),
]
GLOWS = [(34, 32.2, 18, -3.2, .4), (64.6, 20.6, 11, -6, .55)]  # x, y, diameter, dybde, styrke


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = {k: v[0] for k, v in GAME.items()} | {l[0]: l[1] for l in LAYERS} | {"glow": glow, "side": side}
    for n in names or jobs:
        c = jobs[n]()
        if n in GAME: assert (c.W, c.H) == GAME[n][1], (n, c.W, c.H)
        c.save(OUT / f"kitchen_{n}.png"); print(n, c.W, c.H)
    layers = [dict(name=f"kitchen_{n}", x=x, y=y, w=w, h=h, z=z, **o) for n, _, x, y, w, h, z, o in LAYERS]
    (OUT / "layers.json").write_text(json.dumps({"layers": layers, "glows": [dict(zip("xydzo", g)) for g in GLOWS]}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
