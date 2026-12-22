"""Stua i Jebena Quest, malt med tusj og pigment i egne lag.

    python3 art/rooms/living.py                 # alt, til art/renders/livingroom/
    python3 art/rooms/living.py --rask          # halv oppløsning
    python3 art/rooms/living.py mesob sofa      # bare noen av bildene

Tegnes i verdenskoordinater: 100 tegneenheter = 1 spillenhet (10 cm), gulvet er
y = 0 og opp er negativ y. Hvert bilde beskjæres til motivet, og plassen i
rommet skrives til layers.json, i samme format som kjøkkenet. Penslene er de samme som helten bruker (art/ink).
"""
import json
import math
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ink'))
from ink import Sheet as Ark, along, oval, rgb, smooth  # noqa: E402

OUT = HERE.parent / 'renders/livingroom'
FAST = '--rask' in sys.argv
PIECES = {}

WALL, WALL_LO = '#e2bd7c', '#c08f4e'
PANEL, PANEL_LO, PANEL_HI = '#7f9c86', '#4c6b5c', '#a9bda2'
CREAM, STRAW, STRAW_LO = '#ecdcb6', '#dfb765', '#a9793a'
WEAVE = ['#e5c27c', 'red', '#2f6a55', '#3a2430', '#d98a1f', '#7c2a4d']
NIGHT = ['#1c2f52', '#31507c', '#6d8cab', '#b9c9d3']


def piece(name, box, z, scale=1., seed=1, crop=True, fade=None, lift=0, **info):
    """box er (x0, y0, x1, y1) i spillenheter med y opp."""
    def deco(fn):
        PIECES[name] = dict(fn=fn, box=box, z=z, scale=scale, seed=seed, crop=crop, fade=.10 if fade is None and isinstance(z, (int, float)) and -7 < z < -4 else fade or 0, lift=lift, info=info)
        return fn
    return deco


class Sheet(Ark):
    """Som arket til helten, men rolig strek også når arket er grovt (vegg, gulv, ute)."""
    soft_ink = None

    def inks(self, lines, width=5, color='ink', taper=(.25, .25), dry=0., closed=False, opacity=1., raw=False, clip=False, rough=1.):
        if self.s < .7:
            dry, rough = 0, .35
        if self.soft_ink and color == 'ink':
            color, opacity = self.soft_ink, opacity*.85
        super().inks(lines, width, color, taper, dry, closed, opacity, raw, clip, rough)


# ---------- Små hjelpere ----------
def rect(x0, y0, x1, y1):
    return [(x0, y0, 1), (x1, y0, 1), (x1, y1, 1), (x0, y1, 1)]


def flatten(pts):
    return [(p[0], p[1]) for p in pts]


def wob(s, pts, a):
    """Litt ujevn, som tegnet for hånd."""
    return [(p[0] + s.rng.uniform(-a, a), p[1] + s.rng.uniform(-a, a), *p[2:]) for p in pts]


def block(s, x0, y0, x1, y1, color, w=7, dens=1., var=.35, edge=.5, a=2, dry=.3, line='ink'):
    p = wob(s, rect(x0, y0, x1, y1), a)
    m = s.wash(flatten(p), color, dens, var, edge)
    if w:
        for i in range(4):
            s.ink([p[i], p[(i+1) % 4]], w, line, (.04, .04), dry=dry if i % 2 else 0)
    return m


def shape(s, pts, color, w=7, dens=1., closed=True, **k):
    f = smooth(pts, True)
    m = s.wash(f, color, dens, **k)
    if w:
        s.ink(pts, w, closed=closed)
    return m


def grid(s):
    y, x = np.mgrid[0:s.h, 0:s.w].astype(np.float32)
    return x/s.s + s.box[0], y/s.s + s.box[1]


def gradient(s, stops, m=1., opacity=1.):
    """Bokashi: loddrett fargeovergang. stops er [(y, farge), ...]."""
    _, y = grid(s)
    y = y + (s.low - .5)*120
    ys = [q[0] for q in stops]
    col = np.dstack([np.interp(y, ys, [rgb(q[1])[c] for q in stops]) for c in range(3)]).astype(np.float32)
    col *= (1 + .10*(s.mid - .5) + .08*(s.paper - .5))[..., None]
    s._over(np.clip(col, 0, 1), np.ones_like(s.a)*m*opacity)


def woven(s, cx, prof, r, reps, pattern, sag=20, stitch=11, soft=(.55, .75)):
    """Flettet kurv: rader med sting rundt en form. prof er [(y, halv bredde), ...].
    pattern(rad, vinkel 0-1) gir nummeret på fargen i WEAVE."""
    X, Y = grid(s)
    ys, hs = [p[0] for p in prof], [p[1] for p in prof]
    hw = np.interp(Y, ys, hs)
    u = np.clip((X - cx)/np.maximum(hw, 1), -1, 1)
    th = np.arcsin(u)
    c = np.cos(th)
    V = Y - sag*c*hw/max(hs)
    hw2 = np.interp(V, ys, hs)
    inside = (np.abs(X - cx) <= hw) & (Y >= ys[0]) & (Y <= ys[-1] + sag*c*hw/max(hs))
    row = np.floor((V - ys[0])/r)
    n = np.maximum(8, np.round(np.pi*hw2.max()/stitch))
    st = np.floor((th/np.pi + .5)*n + (row % 2)*.5)
    phase = ((st + .5)/n*reps) % 1
    idx = pattern(row, phase)
    m = inside.astype(np.float32)
    jit = (np.sin(row*12.99 + st*78.2)*43758.5) % 1
    s.wash(m, WEAVE[0], .95, var=.25, edge=0)
    for k in range(1, len(WEAVE)):
        mk = m*(idx == k)
        if mk.any():
            s.wash(mk, WEAVE[k], .95, var=.3, edge=0, clip=True)
    fr = ((V - ys[0])/r) % 1
    fs = ((th/np.pi + .5)*n + (row % 2)*.5) % 1
    relief = np.clip(np.abs(fr - .5)*2, 0, 1)**4*.55 + np.clip(np.abs(fs - .5)*2, 0, 1)**5*.32*(c > .25) + jit*.16
    s.glaze(m*relief, '#4a2a1c', soft[0], 0, 0)
    s.glaze(m*np.clip(np.abs(u - .25)*1.05 - .28, 0, 1)**1.5, '#5a3020', soft[1], 0, 0)
    s.rgb += ((np.array([1, .93, .72], np.float32) - s.rgb)
              * (m*np.exp(-((u - .32)/.2)**2)*np.clip(1 - np.abs(fr - .42)*3, 0, 1)*.30)[..., None])
    return m


def tri(p):
    return np.abs(2*p - 1)


def outline(s, cx, prof, w=9, sag=20, bottom=True, top=True):
    mx = max(p[1] for p in prof)
    for sg in (-1, 1):
        s.ink([(cx + sg*h, y) for y, h in prof], w, taper=(.06, .06), dry=.35)
    for y, h, on in ((*prof[-1], bottom), (*prof[0], top)):
        if on:
            s.ink([(cx - h, y), (cx - h*.6, y + sag*.8*h/mx), (cx, y + sag*h/mx), (cx + h*.6, y + sag*.8*h/mx), (cx + h, y)], w*.9, taper=(.06, .06))


def cup(s, x, y, k=1., band=True, tilt=0):
    """Liten sini, kaffekopp uten hank. y er bunnen."""
    f = lambda pts: [(x + a*k, y + b*k, *q) for a, b, *q in pts]
    body = f([(-62, -92, 1), (-56, -50), (-36, -14), (-28, 0, 1), (28, 0, 1), (36, -14), (56, -50), (62, -92, 1)])
    m = s.wash(smooth(body, True), '#f4ead2', .95, var=.2)
    s.glaze(f([(-70, -92), (-30, -92), (-22, 0), (-40, 0)]), 'cloth_blue', .75, 6*k, within=m)
    s.glaze(f([(40, -92), (70, -92), (50, 0), (22, 0)]), 'cloth_lo', .6, 6*k, within=m)
    if band:
        s.tibeb(f([(-59, -64), (0, -55), (59, -64)]), 26*k, 8, simple=True)
        s.ink(f([(-46, -28), (0, -22), (46, -28)]), 2.6*k, 'gold', (0, 0), clip=True)
    s.ink(f([(-62, -92), (-56, -50), (-36, -14), (-28, 0)]), 6*k, taper=(.05, .1))
    s.ink(f([(62, -92), (56, -50), (36, -14), (28, 0)]), 5.5*k, taper=(.05, .1))
    s.ink(f([(-30, -1), (30, -1)]), 5.5*k, taper=(.1, .1))
    rim = f(oval(0, -92, 62, 9, n=20))
    s.wash(rim, '#4a2417', 1.1)
    s.ink(rim, 4.6*k, closed=True)


def netela_cloth(s, form, shade=(), w=6):
    m = s.wash(smooth(form, True), 'cloth', .9, var=.25, edge=.6)
    for g in shade:
        s.glaze(g, 'cloth_blue', .6, 12, within=m)
    return m


def grass(s, x, y, h, lean, w=7, color='#6f8a3c', line='ink', tip=.0):
    """Ett strå, malt i ett drag som bambusblader i tusjmaleri."""
    a = [(x - w, y), (x - w*.8 + lean*.25, y - h*.45), (x + lean, y - h, 1), (x + w*.9 + lean*.32, y - h*.42), (x + w, y)]
    s.wash(smooth(a, True), color, 1., var=.5, edge=.7)
    if line:
        s.ink([a[0], a[1], a[2]], max(2.4, w*.42), line, (.05, .4))
        s.ink([a[4], a[3], a[2]], max(2., w*.34), line, (.05, .4))
        s.ink([(x, y), (x + lean*.28, y - h*.44), (x + lean*.8, y - h*.86)], max(1.2, w*.16), 'green_lo', (.2, .6), opacity=.6)


# ---------- Ute ----------
@piece('outside', (18, -2, 78, 27), -24, .4, 3, crop=False, lift=8)
def outside(s):
    gradient(s, [(-2700, '#1c3150'), (-1900, '#35547c'), (-1400, '#8fa9c0'), (-1150, '#d9b58e'), (200, '#b9c9d3')])
    moon = oval(5650, -2130, 120, 120)
    s.light(oval(5650, -2130, 330, 330), '#f1e4c0', .35, 90)
    s.wash(moon, '#f7ecd0', .9, edge=.2)
    r = s.rng
    s.dots([(r.uniform(1800, 7800), r.uniform(-2650, -1750)) for _ in range(90)], 5, '#fdf5dd', .8)
    # Fjell i lag med tåke mellom, som i kinesiske landskap
    for k, (base, amp, col) in enumerate([(-1330, 420, '#8fa5b8'), (-1130, 330, '#5f7b98'), (-930, 210, '#3f5c7e')]):
        ridge = []
        x = 1700
        while x < 7900:
            ridge.append((x, base - amp*abs(math.sin(x/ (610 - k*90) + k*1.7))*r.uniform(.75, 1.05) - r.uniform(0, 40)))
            x += r.uniform(110, 210)
        f = smooth(ridge, step=12)
        m = s.wash(f + [(7900, 100), (1700, 100)], col, .95, var=.5, edge=.3)
        s.ink(ridge, 9 - k, 'ink', (.02, .02), dry=.8, opacity=.75)
        caps = []
        for i in range(1, len(ridge)-1):
            if ridge[i][1] < ridge[i-1][1] and ridge[i][1] < ridge[i+1][1]:
                x, y = ridge[i]
                caps.append(smooth([(x, y+6, 1), (x+70, y+95), (x+22, y+70), (x-12, y+125), (x-34, y+72), (x-80, y+100)], True))
        if caps:
            s._over(np.ones_like(s.rgb)*np.array([.93, .95, .95], np.float32), s.mask(*caps)*m*.85)
        s.light(rect2(1700, base+40, 7900, base+300), '#d5dde0', .55, 70, m)
    # Bakke og hus med lys i vinduene
    hill = [(1700, -640), (3200, -720), (4200, -640), (5200, -730), (6200, -650), (7900, -720)]
    s.wash(smooth(hill, step=12) + [(7900, 200), (1700, 200)], '#dfe6e6', .95, var=.4)
    s.ink(hill, 7, 'ink_soft', (.02, .02), dry=.8)
    for x, y, k, col in ((2450, -650, 1.1, '#c9973f'), (6950, -610, 1.2, 'red'), (3500, -640, 1.0, 'red'), (4080, -590, 1.25, '#c9973f'), (4830, -640, 1.1, 'red'), (5500, -600, 1.3, '#3c5f63'), (6350, -630, 1., 'red')):
        w, h = 170*k, 150*k
        block(s, x-w, y-h, x+w, y+20, col, 6, a=3)
        s.inks([[(x-w+i*w/5, y-h), (x-w+i*w/5, y+16)] for i in range(1, 10)], 1.8, 'ink', opacity=.4, clip=True)
        roof = [(x-w-34*k, y-h+8, 1), (x, y-h-135*k, 1), (x+w+34*k, y-h+8, 1)]
        shape(s, roof + [(x+w+20*k, y-h+34*k), (x, y-h+22*k), (x-w-20*k, y-h+34*k)], '#eef0ea', 6)
        for wx in (-.5, .45):
            s.light(oval(x+wx*w, y-h*.5, 120*k, 100*k), '#ffcf70', .4, 30)
            block(s, x+wx*w-34*k, y-h*.72, x+wx*w+34*k, y-h*.26, '#ffd67d', 4)
            s.ink([(x+wx*w, y-h*.72), (x+wx*w, y-h*.26)], 3)
    # Snødekte graner
    for x, y, k in ((3050, -560, 1.5), (3270, -520, 1.1), (4460, -520, 1.35), (5180, -500, 1.2), (5980, -480, 1.6), (6700, -540, 1.3)):
        s.ink([(x, y), (x+3, y-420*k)], 16*k, taper=(0, .8))
        lines, snow = [], []
        for i in range(13):
            t = i/13
            w = (1-t)*130*k + 12
            yy = y - 60*k - t*330*k
            for sg in (-1, 1):
                lines.append([(x, yy-12*k), (x+sg*w*.55, yy+10*k), (x+sg*w, yy+34*k)])
                snow.append([(x+sg*w*.2, yy-12*k), (x+sg*w*.6, yy+3*k), (x+sg*w*.95, yy+24*k)])
        s.inks(lines, 21*k, '#1f3d3a', (.1, .5), dry=.5)
        s.inks(snow, 9*k, '#eef3f0', (.2, .5))
    s.wash(smooth([(1700, -380), (3300, -450), (4500, -370), (5700, -440), (7900, -380)], step=12) + [(7900, 200), (1700, 200)], '#eef1ec', .95, var=.4)
    s.glaze(rect2(1700, -260, 7900, 200), '#93a9bd', .5, 60)
    s.dots([(r.uniform(1800, 7800), r.uniform(-2650, 0)) for _ in range(330)], 7, '#ffffff', .85)


def rect2(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def planks(s, x0, x1, color):
    s.wash(rect2(x0, 0, x1, 520), color, .95, var=.3, edge=0)
    s.inks([[(x0, y), (x1, y)] for y in (0, 60, 135, 230, 345, 480)], 7, 'ink', (0, 0))


# ---------- Gløtt inn i naborommene ----------
@piece('kitchen_glimpse', (-6, -5, 13, 23), -14, .4, 5, crop=False)
def kitchen_glimpse(s):
    gradient(s, [(-2300, '#e0a654'), (-900, '#edc47e'), (0, '#a8673a')])
    s.light(oval(400, -1700, 600, 700), '#ffe6a6', .6, 160)
    block(s, -700, -900, 1400, 0, '#3f6a5c', 8)
    block(s, -700, -960, 1400, -890, '#ecd9ab', 7)
    for x in (-100, 330, 760):
        block(s, x+20, -830, x+390, -80, '#4a7867', 6)
        s.ink([(x+350, -520), (x+350, -430)], 14, 'gold')
    block(s, -700, -1500, 1400, -1455, 'wood', 7)
    for i, c in enumerate(['red', '#d98a1f', 'red', '#6d3f25', '#c98836', 'red']):
        x = 90 + i*145
        block(s, x, -1640, x+100, -1500, c, 6)
        block(s, x+8, -1670, x+92, -1640, 'gold', 5)
    shape(s, [(330, -960, 1), (300, -1060), (560, -1060), (530, -960, 1)], '#d9b27a', 6)
    s.ink([(430, -2300), (430, -2010)], 7)
    shape(s, [(330, -1880, 1), (380, -2010), (480, -2010), (530, -1880, 1)], 'red', 7)
    s.light(oval(430, -1830, 200, 130), '#fff2c0', .7, 50)
    planks(s, -700, 1400, '#a8673a')


@piece('hall_glimpse', (67, -5, 86, 23), -14, .4, 6, crop=False)
def hall_glimpse(s):
    gradient(s, [(-2300, '#5a7488'), (-900, '#8398a0'), (0, '#59656b')])
    for i in range(20):
        s.ink([(6700+i*100, -2300), (6700+i*100, 0)], 4, 'ink', opacity=.25, dry=.5)
    block(s, 6700, -1640, 8600, -1570, 'wood', 7)
    for x, w, h, c in ((7120, 260, 900, '#2f4d6b'), (7430, 240, 760, 'red'), (7720, 270, 960, '#39473c')):
        shape(s, [(x+w*.3, -1580), (x+w*.7, -1580), (x+w, -1440), (x+w*1.04, -1580+h, 1), (x-w*.04, -1580+h, 1), (x, -1440)], c, 8)
        s.ink([(x+w*.5, -1560), (x+w*.52, -1600+h)], 5, dry=.6)
        s.glaze([(x, -1500), (x+w*.35, -1500), (x+w*.25, -1580+h), (x, -1580+h)], 'ink', .4, 18)
        s.inks([[(x+w*.2, -1500), (x+w*.12, -1200)], [(x+w*.8, -1500), (x+w*.86, -1240)]], 4, dry=.5)
    for x in (7180, 7360, 7600):
        shape(s, [(x, -300, 1), (x+110, -300, 1), (x+110, -120), (x+200, -80), (x+206, 0, 1), (x, 0, 1)], '#3a2c2a', 7)
    planks(s, 6600, 8700, '#7d6250')
    s.glaze(rect2(6700, -2300, 8600, 500), '#5b7690', .3, 0, 0)


# ---------- Veggen ----------
WIN = (3850, -2180, 5250, -1040)
DOORS = ((110, 830), (7170, 7890))
DOOR_H = -2010


@piece('wall', (-10, 0, 90, 46), -7, .4, 9, crop=False)
def wall(s):
    s.soft_ink = 'ink_soft'
    full = rect2(-1000, -4600, 9000, 0)
    m = s.wash(full, WALL, .8, var=.28, edge=0)
    r = s.rng
    # Lyset er varmest rundt lampa og over sofaen
    s.light(oval(1500, -1700, 1500, 1100), '#f7dc9f', .6, 260)
    s.light(oval(6100, -1700, 1200, 900), '#f3d596', .45, 260)
    s.glaze(rect2(-1000, -4600, 9000, -2900), WALL_LO, .75, 160, 60)
    # Penselskyer og et svakt, håndstemplet mønster av kors
    for _ in range(34):
        x, y = r.uniform(-900, 8900), r.uniform(-3000, -950)
        s.glaze(oval(x, y, r.uniform(160, 420), r.uniform(50, 130)), '#d2a25e', r.uniform(.12, .3), 34, 30)
    cross = []
    for iy, y in enumerate(range(-2440, -960, 185)):
        for x in range(-1000, 9000, 220):
            x0 = x + (iy % 2)*110
            q = 24
            cross += [[(x0, y-q), (x0+q*.34, y-q*.34), (x0+q, y), (x0+q*.34, y+q*.34), (x0, y+q), (x0-q*.34, y+q*.34), (x0-q, y), (x0-q*.34, y-q*.34)]]
    s.wash(s.mask(*cross), '#b9813f', .9, var=1.2, edge=0, opacity=.24, clip=True)
    # Vevd border under taket
    s.tibeb([(-1000, -2660), (4000, -2664), (9000, -2660)], 190, 54, raw=False)
    for y in (-2760, -2562):
        s.ink([(-1000, y), (2000, y+4), (5000, y-3), (9000, y)], 11, taper=(0, 0), dry=.4)
    # Brystpanel i norsk stil
    s.wash(rect2(-1000, -900, 9000, 0), PANEL, .85, var=.2, edge=0)
    boards = [-1000 + i*92 for i in range(110)]
    for x in boards:
        if r.random() < .4:
            s.glaze(rect2(x, -900, x+92, 0), PANEL_LO if r.random() < .6 else PANEL_HI, .25, 3, 2)
    s.inks([[(x+r.uniform(-3, 3), -880), (x, -430), (x+r.uniform(-3, 3), -110)] for x in boards], 5, 'ink', (.02, .1), dry=.7, opacity=.75)
    s.inks([[(x+12, -870), (x+11, -430), (x+12, -120)] for x in boards], 4, PANEL_HI, (.02, .2), dry=.7, opacity=.6)
    s.glaze(rect2(-1000, -260, 9000, 0), PANEL_LO, .6, 50)
    block(s, -1010, -950, 9010, -880, '#93ab93', 9, a=0)
    block(s, -1010, -110, 9010, 4, '#6b8773', 9, a=0)
    s.glaze(rect2(-1000, -878, 9000, -830), 'green_lo', .5, 10)
    # Vindu og dører: karm rundt, hull i midten
    holes = []
    x0, y0, x1, y1 = WIN
    block(s, x0-120, y0-120, x1+120, y1+110, '#efe2bf', 11)
    block(s, x0-170, y1+70, x1+170, y1+140, '#f3e8c9', 10)
    holes.append((x0, y0, x1, y1))
    for a, b in DOORS:
        block(s, a-120, DOOR_H-130, b+120, 10, '#efe2bf', 11)
        block(s, a-150, DOOR_H-190, b+150, DOOR_H-120, '#d9b77a', 10)
        s.tibeb([(a-110, DOOR_H-155), (b+110, DOOR_H-155)], 46, 14, simple=True)
        holes.append((a, DOOR_H, b, 60))
    s.a *= 1 - s.mask(*[rect2(*h) for h in holes])
    for i, (a, t, b, bt) in enumerate(holes):
        s.ink([(a, bt, 1), (a, t, 1), (b, t, 1), (b, bt, 1)], 10, closed=i == 0, taper=(0, 0), dry=.3)
    # Sprosser
    cx = (x0+x1)/2
    block(s, cx-26, y0, cx+26, y1, '#efe2bf', 8)
    block(s, x0, y0+330, x1, y0+374, '#efe2bf', 8)
    # Snø i hjørnene av rutene
    for a in (x0, cx+26):
        b = a + (x1-x0)/2 - 26
        shape(s, [(a, y1, 1), (a, y1-120), (a+130, y1-60), (a+330, y1-44), (b-160, y1-52), (b, y1-104), (b, y1, 1)], '#eef3f2', 5)


@piece('window_light', (36, 8, 55, 25), -6.9, .15, 2, crop=False)
def window_light(s):
    s.rgb[:] = rgb('#9fc0d8')
    s.a = gaussian_filter(s.mask(oval(4550, -1620, 480, 420)), 180*s.s)*.35


# ---------- På veggen ----------
def angel(s, x, y, k, turn, wing, hair='hair'):
    """Bevinget hode med store øyne, som i taket i Debre Berhan Selassie."""
    f = lambda pts: [(x + a*k, y + b*k, *q) for a, b, *q in pts]
    cols = wing
    for sg in (-1, 1):
        for i, (dy, L) in enumerate(((66, 122), (26, 146), (-22, 140))):
            w = f([(sg*50, dy-6), (sg*L*.7, dy-46), (sg*L, dy-20-i*14, 1), (sg*L*.72, dy+16), (sg*46, dy+30)])
            s.wash(smooth(w, True), cols[i], 1., edge=.7)
            s.ink(w, 5*k, closed=True)
            s.inks([f([(sg*(66+j*24), dy-14-j*3), (sg*(80+j*24), dy+8-j*3)]) for j in range(4)], 2.6*k, 'ink', (.1, .4), opacity=.8)
    s.wash(smooth(f(oval(0, -18, 76, 80, n=16)), True), hair, 1.05)
    s.ink(f(oval(0, -18, 76, 80, n=16)), 5*k, closed=True)
    face = f([(-52, -20), (-44, 34), (0, 74), (44, 34), (52, -20), (30, -60), (-30, -60)])
    m = s.wash(smooth(face, True), 'skin', .9)
    s.glaze(f([(-60, -70), (-26, -60), (-24, 74), (-60, 60)]), 'skin_lo', .7, 6*k, within=m)
    s.ink(face, 5*k, closed=True)
    for sg in (-1, 1):
        e = f([(sg*6, -4), (sg*24, -20), (sg*46, -6), (sg*24, 8)])
        s.wash(smooth(e, True), 'eye', .95, edge=.1)
        s.ink(e, 4*k, closed=True)
        s.wash(oval(x + (sg*25 + turn*8)*k, y - 6*k, 9.5*k, 11.5*k), 'ink')
        s.ink(f([(sg*4, -26), (sg*24, -40), (sg*48, -26)]), 4.6*k, taper=(.1, .5))
    s.ink(f([(4*turn, -26), (6*turn, 20), (-6*turn, 28)]), 3.4*k)
    s.ink(f([(-14, 46), (0, 50), (14, 46)]), 4*k, 'lip')


def frame(s, x0, y0, x1, y1, t=46, color='gold', line=9):
    block(s, x0, y0, x1, y1, color, line, a=3)
    s.glaze(rect2(x0, y1-t*.5, x1, y1), 'wood_lo', .5, 8)
    for a, b in (((x0, y0), (x0+t, y0+t)), ((x1, y0), (x1-t, y0+t)), ((x0, y1), (x0+t, y1-t)), ((x1, y1), (x1-t, y1-t))):
        s.ink([a, b], 4)
    n = int((x1-x0)/70)
    s.dots([(x0+t*.5 + (x1-x0-t)*i/n, y) for i in range(n+1) for y in (y0+t*.5, y1-t*.5)], 7, 'red')
    return x0+t, y0+t, x1-t, y1-t


@piece('angel_painting', (15, 13, 32, 24), -6.7, .9, 12)
def angel_painting(s):
    s.inks([[(1950, -2130), (2310, -2340)], [(2670, -2130), (2310, -2340)]], 5)
    x0, y0, x1, y1 = frame(s, 1620, -2150, 3000, -1390, 52)
    m = block(s, x0, y0, x1, y1, '#e7bd62', 7, var=.5)
    s.glaze(rect2(x0, y0+300, x1, y1), '#d98a3a', .45, 40, within=m)
    wings = [('red', 'green', 'gold'), ('#2b4f78', 'red', 'gold'), ('green', '#d98a1f', 'red')]
    for j in range(2):
        for i in range(4 - j):
            angel(s, x0 + 175 + i*322 + j*161, y0 + 165 + j*275, 1.16, (1, -1, 1, -1)[(i+j) % 4], wings[(i + j) % 3], ('hair', '#4a2a20')[(i+j) % 2])
    s.tibeb([(x0, y1-28), (x1, y1-28)], 52, 24, simple=True)


@piece('portrait', (29.5, 13, 35, 22), -6.7, 1., 13)
def portrait(s):
    cx, cy = 3215, -1790
    for rx, ry, c in ((196, 262, 'wood_lo'), (168, 232, 'gold'), (146, 208, '#7da092')):
        p = oval(cx, cy, rx, ry, n=30)
        m = s.wash(p, c, 1.)
        s.ink(p, 7, closed=True, taper=(0, 0))
    s.dots([(cx + 182*math.cos(a), cy + 247*math.sin(a)) for a in np.linspace(0, math.tau, 30)], 7, 'gold')
    f = lambda pts: [(cx + a, cy + b, *q) for a, b, *q in pts]
    # Bestemor med netela over håret
    shape(s, f([(-126, 118), (-96, 40), (-84, -50), (-50, -118), (10, -134), (66, -104), (88, -30), (98, 44), (128, 112), (70, 182), (0, 204), (-70, 184)]), 'cloth', 6)
    s.glaze(f([(-120, 110), (-80, 0), (-60, 0), (-70, 180), (-110, 150)]), 'cloth_blue', .7, 9)
    fm = shape(s, f([(-54, -40), (-46, 26), (0, 76), (46, 26), (56, -40), (30, -84), (-28, -84)]), 'skin', 5, .95)
    s.glaze(f([(-60, -90), (-28, -90), (-24, 80), (-60, 60)]), 'skin_lo', .7, 7, within=fm)
    s.wash(smooth(f([(-54, -44), (-30, -90), (30, -92), (58, -42), (24, -66), (-20, -66)]), True), '#8b8580', 1.)
    for sg in (-1, 1):
        e = f([(sg*6, -14), (sg*25, -29), (sg*46, -15), (sg*25, -3)])
        s.wash(smooth(e, True), 'eye', .95, edge=.1)
        s.ink(e, 3.6, closed=True)
        s.wash(oval(cx + sg*25 + 3, cy-15, 8.5, 10.5), 'ink')
        s.ink(f([(sg*4, -36), (sg*24, -48), (sg*48, -37)]), 3.6, taper=(.1, .5))
        s.inks([f([(sg*44, -4), (sg*52, 2)]), f([(sg*20, 22), (sg*30, 40)])], 2.4, 'ink_soft')
    s.ink(f([(3, -34), (6, 12), (-6, 20)]), 3)
    s.ink(f([(-20, 40), (0, 47), (22, 38)]), 4, 'lip')
    s.tibeb(f([(-104, 104), (0, 196), (108, 100)]), 30, 13, simple=True)
    s.inks([f([(-84, -40), (-74, 40), (-20, 100)]), f([(84, -30), (70, 46), (20, 98)])], 3.4, 'ink_soft')


def wall_basket(s, cx, cy, R, seed, reps):
    X, Y = grid(s)
    d = np.hypot(X-cx, Y-cy)
    a = np.arctan2(Y-cy, X-cx)/math.tau + .5
    m = np.clip((R-d)*s.s, 0, 1)
    r = R/19
    row = np.floor(d/r + a)
    n = np.maximum(6, np.round(row*4.2))
    st = np.floor(a*n)
    ph = ((st+.5)/n*reps) % 1
    v = row/19
    if seed % 3 == 0:
        k = np.where(tri((ph + v*.9) % 1) < .36, 1, np.where(tri((ph + v*.9 + .5) % 1) < .3, 2, 0))
    elif seed % 3 == 1:
        k = np.where(tri(ph) + np.abs(v-.55)*2.3 < .8, 1, np.where(tri((ph+.5) % 1) + np.abs(v-.62)*2.6 < .72, 4, 0))
        k = np.where(tri(ph) + np.abs(v-.55)*2.3 < .35, 3, k)
    else:
        k = np.where((np.floor(ph*4) + np.floor(row/3)) % 2 == 0, 5, np.where(np.floor(row/3) % 3 == 1, 4, 0))
    k = np.where(row >= 17, np.where(st % 4 < 2, 1, 3), k)
    k = np.where(row <= 1, 1, k)
    s.wash(m, WEAVE[0], .95, edge=0)
    for i in range(1, len(WEAVE)):
        s.wash(m*(k == i), WEAVE[i], .95, edge=0, clip=True)
    fr, fs = (d/r + a) % 1, (a*n) % 1
    s.glaze(m*(np.abs(fr-.5)**3*4.5 + np.abs(fs-.5)**4*6 + .15*((np.sin(row*13+st*78)*43758) % 1)), '#4a2a1c', .6, 0, 0)
    s.glaze(m*np.clip(((cx-X) + (Y-cy))/R*.5, 0, 1), '#5a3020', .55, 0, 0)
    s.ink(oval(cx, cy, R, R, n=36), 8, closed=True, taper=(0, 0))


@piece('wall_baskets', (55, 11, 65, 25), -6.6, 1., 14)
def wall_baskets(s):
    for cx, cy, R, sd, rp in ((5860, -2010, 235, 3, 9), (6230, -1720, 165, 4, 6), (5790, -1530, 150, 5, 6)):
        s.glaze(oval(cx-26, cy+32, R, R), 'wood_lo', .5, 16)
        wall_basket(s, cx, cy, R, sd, rp)


@piece('curtains', (33, 0, 58, 26), -6.2, .75, 15)
def curtains(s):
    for sg in (-1, 1):
        cx = 4550
        X = lambda v: cx + sg*v
        form = [(X(520), -2400, 1), (X(980), -2400, 1), (X(1000), -1700), (X(985), -1180), (X(1040), -700), (X(1030), -430, 1),
                (X(800), -410), (X(690), -430, 1), (X(740), -760), (X(840), -1160), (X(700), -1600), (X(545), -2050)]
        m = s.wash(smooth(form, True), 'red', .95, var=.3)
        for v, o in ((600, .7), (760, .8), (915, .7)):
            s.glaze([(X(v), -2400), (X(v+60), -2400), (X(890+(v-760)*.25), -1190), (X(v+130), -420), (X(v+70), -420), (X(870+(v-760)*.2), -1190)], 'red_lo', o, 16, 12, within=m)
        for v in (690, 850):
            s.light([(X(v), -2400), (X(v+34), -2400), (X(885+(v-760)*.25), -1190), (X(v+90), -430), (X(v+60), -430), (X(865+(v-760)*.2), -1190)], '#d8604a', .5, 12, m)
        s.inks([[(X(v), -2380), (X(v+(885-v)*.35), -1800), (X(880+(v-760)*.22), -1190)] for v in (590, 680, 770, 860, 930)], 6, 'ink', (.05, .2), dry=.6)
        s.inks([[(X(880+(v-860)*.25), -1160), (X(v-10), -800), (X(v), -440)] for v in (750, 830, 910, 980)], 6, 'ink', (.1, .1), dry=.6)
        s.tibeb([(X(696), -486), (X(800), -470), (X(1030), -490)], 74, 8)
        s.ink(form, 10, closed=True, taper=(0, 0), dry=.4)
        tie = [(X(800), -1190), (X(890), -1150), (X(1010), -1196)]
        s.tibeb(tie, 62, 8, clip=False, simple=True)
        s.ink([(a, b-32) for a, b in tie], 6)
        s.ink([(a, b+32) for a, b in tie], 6)
        s.inks([[(X(990+d), -1165), (X(1000+d*1.6), -1090), (X(996+d*2), -1010)] for d in (-12, -4, 4, 12)], 7, 'gold')
        s.inks([[(X(990+d), -1165), (X(1000+d*1.6), -1090), (X(996+d*2), -1010)] for d in (-18, 18)], 4)
    # Kappe med sort gulltråd, og stang
    val = [(3500, -2440, 1), (5600, -2440, 1), (5600, -2250, 1)] + [(5600 - i*175 - (87 if j else 0), -2250 + (0 if j == 0 else 60)) for i in range(12) for j in (0, 1)] + [(3500, -2250, 1)]
    m = s.wash(smooth(val, True), 'red', 1., var=.5)
    s.glaze(rect2(3500, -2440, 5600, -2390), 'red_lo', .8, 12, within=m)
    s.tibeb([(3505, -2305), (4550, -2300), (5595, -2305)], 84, 24)
    s.ink(val, 9, closed=True, taper=(0, 0))
    s.inks([[(3512 + i*29, -2222 + 26*abs(math.sin(i*.52))), (3510 + i*29, -2176 + 26*abs(math.sin(i*.52)))] for i in range(72)], 6, 'gold', (0, .4))
    block(s, 3420, -2478, 5680, -2438, 'wood', 8)
    for x in (3400, 5700):
        shape(s, oval(x, -2458, 40, 40, n=14), 'gold', 7)


@piece('star_lamp', (42, 12, 49, 22), -6.75, 1., 16, glow=dict(x=45.5, y=16.6, r=6, color='#ffb55a', strength=.75))
def star_lamp(s):
    cx, cy = 4550, -1660
    s.ink([(cx, -2180), (cx, cy-150)], 5, taper=(0, 0))
    P = [(cx + (210 if i % 2 == 0 else 92)*math.sin(i*math.pi/7), cy - (210 if i % 2 == 0 else 92)*math.cos(i*math.pi/7)) for i in range(14)]
    m = s.wash(P, '#f0a640', .85, var=.5, edge=.9)
    s.light(oval(cx, cy, 120, 120), '#fff0b8', .95, 40, m)
    for i in range(0, 14, 2):
        s.glaze([(cx, cy), P[i], P[(i+1) % 14]], 'red', .42, 2, 0, within=m)
        s.ink([(cx, cy), P[i]], 3.5, 'ink')
        s.ink([(cx, cy), P[i+1]], 3, 'ink_soft')
    s.ink([(*p, 1) for p in P], 7, closed=True, taper=(0, 0))
    s.dots([(cx + r*math.sin(a+.22), cy - r*math.cos(a+.22)) for r in (52, 84, 118) for a in np.arange(0, math.tau, math.tau/7)], 6, '#fff3c4')


@piece('window_sill', (37, 9, 54, 15), -6.5, 1., 17)
def window_sill(s):
    y = -1020
    # Adventsstake
    cx = 4270
    pts = [(cx-250, y, 1), (cx-250, y-34, 1), (cx-170, y-34), (cx, y-190), (cx+170, y-34), (cx+250, y-34, 1), (cx+250, y, 1)]
    shape(s, pts, 'wood', 7)
    for i in range(7):
        d = i - 3
        x, yy = cx + d*70, y - 40 - (3-abs(d))*50 - (6 if d == 0 else 0)
        block(s, x-12, yy-88, x+12, yy, 'cloth', 4.5)
        s.light(oval(x, yy-120, 52, 60), '#ffca62', .9, 12)
        s.wash(smooth([(x, yy-150, 1), (x+15, yy-112), (x, yy-92), (x-15, yy-112)], True), '#ffd873', .8)
        s.ink([(x, yy-150), (x+15, yy-112), (x, yy-92), (x-15, yy-112)], 3.4, 'ink_soft', closed=True)
    # Potteplante med røde blader, julestjerne
    px = 4960
    r = s.rng
    for i in range(24):
        a = r.uniform(-math.pi*.98, -.02)
        L = r.uniform(80, 165)
        x, yy = px + math.cos(a)*L, y - 165 + math.sin(a)*L*.8
        w = r.uniform(24, 34)
        col = 'red' if i > 9 else 'green'
        tip = (x + math.cos(a)*52, yy + math.sin(a)*46, 1)
        nx, ny = -math.sin(a)*w, math.cos(a)*w
        leaf = [(x - math.cos(a)*45, yy - math.sin(a)*40, 1), (x+nx, yy+ny), tip, (x-nx, yy-ny)]
        shape(s, leaf, col, 4.4)
        s.ink([leaf[0], tip], 2.4, 'ink')
    s.dots([(px + r.uniform(-34, 34), y - 205 + r.uniform(-24, 24)) for _ in range(12)], 8, 'gold')
    shape(s, [(px-90, y-140, 1), (px+90, y-140, 1), (px+62, y, 1), (px-62, y, 1)], '#c06a3c', 7)
    s.tibeb([(px-80, y-94), (px+80, y-94)], 36, 7, simple=True)


# ---------- Møbler bak spillaget ----------
def cushion(s, cx, cy, w, h, rot, color, kind):
    c, q = math.cos(rot), math.sin(rot)
    f = lambda pts: [(cx + a*w*c - b*h*q, cy + a*w*q + b*h*c, *t) for a, b, *t in pts]
    P = f([(-1, -1, 1), (0, -.86), (1, -1, 1), (.88, 0), (1, 1, 1), (0, .88), (-1, 1, 1), (-.88, 0)])
    m = s.wash(smooth(P, True), color, .95, var=.4)
    if kind == 'tibeb':
        s.tibeb(f([(0, -1), (.02, 0), (0, 1)]), w*.72, 5)
        for sg in (-.42, .42):
            s.ink(f([(sg, -.9), (sg*1.03, 0), (sg, .9)]), 4)
    elif kind == 'cross':
        for r, col in ((.62, 'gold'), (.5, color), (.36, 'gold'), (.2, 'red')):
            s.wash(f([(0, -r), (r, 0), (0, r), (-r, 0)]), col, 1.)
        s.ink(f([(0, -.62, 1), (.62, 0, 1), (0, .62, 1), (-.62, 0, 1)]), 4, closed=True)
        s.dots(f([(a, b) for a in (-.66, .66) for b in (-.62, .62)]), 11, 'gold')
    else:
        s.inks([f([(-.9, v), (0, v+.03), (.9, v)]) for v in (-.6, -.3, 0, .3, .6)], 13, 'gold', (.02, .02))
        s.inks([f([(-.9, v), (0, v+.03), (.9, v)]) for v in (-.45, .15, .45)], 7, 'cloth', (.02, .02))
    s.glaze(f([(-1, -1), (-.55, -1), (-.6, .5), (1, .6), (1, 1), (-1, 1)]), 'ink', .30, 16, within=m)
    s.ink(P, 8, closed=True, taper=(0, 0), dry=.3)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.inks([f([(a, b), (a*1.09 + d, b*1.16)]) for d in (-.05, 0, .05)], 6, 'gold', (0, .4))


@piece('sofa', (12, -.2, 37, 12), -4.6, 1., 21, surfaces=[dict(x=15, w=19, y=4.7, what='sete'), dict(x=13, w=2.7, y=7, what='armlene'), dict(x=33.4, w=2.7, y=7, what='armlene')])
def sofa(s):
    g, glo, ghi = '#35604f', '#1c3c33', '#6d9478'
    # Rygg med svungen treramme
    back = [(1440, -300, 1), (1440, -820), (1560, -940), (1900, -960), (2200, -1040), (2455, -1080), (2710, -1040), (3010, -960), (3350, -940), (3470, -820), (3470, -300, 1)]
    m = s.wash(smooth(back, True), 'wood', 1., var=.5)
    s.ink(back, 10, taper=(.02, .02), dry=.3)
    inner = [(1510, -300, 1), (1510, -790), (1600, -880), (1920, -900), (2220, -970), (2455, -1005), (2690, -970), (2990, -900), (3310, -880), (3400, -790), (3400, -300, 1)]
    m = s.wash(smooth(inner, True), g, .95, var=.3)
    s.glaze([(1500, -620), (3410, -620), (3410, -300), (1500, -300)], glo, .8, 50, within=m)
    s.light([(1700, -860), (2455, -960), (3200, -860), (3100, -780), (2455, -850), (1800, -780)], ghi, .55, 40, m)
    s.ink(inner, 6, taper=(.02, .02))
    for i in range(9):
        for j in range(2):
            x, y = 1650 + i*201 + (j*100 if i < 8 else -40), -780 + j*130 - 70*math.exp(-((i-4)/2.2)**2)
            s.dots([(x, y)], 11, 'gold')
            s.inks([[(x, y), (x+58, y+46)], [(x, y), (x-58, y+46)], [(x, y), (x+48, y-40)], [(x, y), (x-48, y-40)]], 4, 'ink', (0, .7), opacity=.7)
    crest = [(2300, -1050), (2380, -1110), (2455, -1135, 1), (2530, -1110), (2610, -1050), (2455, -1020)]
    shape(s, crest, 'wood', 7)
    for sg in (-1, 1):
        s.ink([(2455, -1050), (2455+sg*50, -1080), (2455+sg*90, -1052), (2455+sg*60, -1040)], 5, 'gold')
    # Netela lagt over ryggen
    cloth = [(2050, -1010, 1), (2860, -1010, 1), (2880, -760), (2800, -640), (2700, -700), (2560, -600), (2440, -690), (2300, -600), (2180, -690), (2080, -640), (2030, -780)]
    cloth = [(x, y + (-20 if y == -1010 else 0)) for x, y, *_ in cloth]
    m = netela_cloth(s, cloth, [[(2060, -1000), (2130, -1000), (2170, -650), (2060, -650)], [(2380, -1000), (2450, -1000), (2460, -660), (2370, -640)], [(2760, -1000), (2830, -1000), (2880, -650), (2790, -620)]])
    s.tibeb([(2030, -735), (2180, -745), (2300, -680), (2440, -745), (2560, -680), (2700, -755), (2885, -720)], 62, 22)
    s.ink(cloth, 7, closed=True, taper=(0, 0), dry=.4)
    s.inks([[(x, -980), (x+r, -860), (x+r*2, -780)] for x, r in ((2140, 9), (2290, -8), (2400, 10), (2540, -6), (2660, 9), (2780, -8))], 4, 'ink_soft', (.1, .5), dry=.6)
    # Sete
    for x0, x1 in ((1560, 2140), (2140, 2770), (2770, 3350)):
        p = [(x0, -300, 1), (x0-4, -440), (x0+40, -474), ((x0+x1)/2, -486), (x1-40, -474), (x1+4, -440), (x1, -300, 1)]
        m = shape(s, p, g, 8, var=.3)
        s.light(rect2(x0+40, -474, x1-40, -440), ghi, .75, 12, m)
        s.glaze(rect2(x0, -370, x1, -300), glo, .8, 18, within=m)
        s.ink([(x0+20, -398), ((x0+x1)/2, -404), (x1-20, -398)], 4, dry=.5)
    m = block(s, 1480, -305, 3430, -150, 'wood', 9, var=.5)
    s.tibeb([(1500, -228), (2455, -224), (3410, -228)], 92, 26)
    # Frynser
    s.inks([[(1500+i*19, -150), (1498+i*19, -92)] for i in range(101)], 7, 'gold', (0, .4))
    s.inks([[(1500+i*19, -146), (1498+i*19, -90)] for i in range(0, 101, 3)], 3, 'ink_soft', (0, .4))
    for x in (1530, 3380):
        shape(s, [(x-50, -150, 1), (x+50, -150, 1), (x+34, -70), (x+48, 0, 1), (x-48, 0, 1), (x-34, -70)], 'wood_lo', 8)
    # Armlener med snirkler
    for sg, x in ((-1, 1440), (1, 3470)):
        f = lambda pts: [(x + sg*a, b, *q) for a, b, *q in pts]
        p = f([(-110, -150, 1), (-120, -560), (-150, -640), (-90, -706), (40, -712), (130, -660), (120, -570), (56, -540), (60, -150, 1)])
        m = shape(s, p, g, 9, var=.3)
        s.glaze(f([(-110, -150), (-110, -540), (60, -540), (60, -150)]), glo, .55, 30, within=m)
        s.light(f([(-120, -690), (40, -705), (90, -670), (-100, -650)]), ghi, .8, 14, m)
        roll = oval(x + sg*52, -626, 58, 60, n=16)
        shape(s, roll, 'wood', 7)
        s.ink([(x + sg*52 + math.cos(t*sg)*44*(1-t/9), -626 + math.sin(t*sg)*44*(1-t/9)) for t in np.linspace(0, 8, 30)], 4.5, 'ink')
        s.tibeb(f([(-24, -540), (-24, -350), (-24, -155)]), 58, 6)
    cushion(s, 1730, -600, 150, 140, -.13, 'red', 'cross')
    cushion(s, 1985, -582, 128, 122, .1, 'cloth', 'tibeb')
    cushion(s, 3190, -600, 150, 140, .14, '#2b4f78', 'stripe')
    cushion(s, 2965, -575, 118, 112, -.1, 'ochre', 'cross')


@piece('floor_lamp', (8.2, -.2, 14, 20), -5.4, 1., 22, glow=dict(x=11.2, y=16.4, r=9, color='#ffc56b', strength=.8))
def floor_lamp(s):
    cx = 1120
    shape(s, [(cx-150, 0, 1), (cx-120, -40), (cx, -66), (cx+120, -40), (cx+150, 0, 1)], 'wood_lo', 8)
    s.ink([(cx, -60), (cx+4, -800), (cx, -1420)], 30, taper=(0, 0))
    s.ink([(cx+4, -60), (cx+8, -800), (cx+4, -1420)], 11, 'wood', (0, 0))
    for y in (-360, -800, -1200):
        shape(s, oval(cx, y, 32, 24, n=12), 'gold', 6)
    shade = [(cx-120, -1860, 1), (cx+120, -1860, 1), (cx+180, -1620), (cx+255, -1410, 1), (cx, -1380), (cx-255, -1410, 1), (cx-180, -1620)]
    m = s.wash(smooth(shade, True), '#f0b95c', .85, var=.4, edge=.8)
    s.light(oval(cx, -1560, 130, 170), '#fff0bd', .95, 55, m)
    s.inks([[(cx + v*110, -1856), (cx + v*165, -1620), (cx + v*245, -1396)] for v in (-.66, -.33, 0, .33, .66)], 4, 'ink_soft', (.05, .05), dry=.5)
    s.tibeb([(cx-242, -1446), (cx, -1418), (cx+242, -1446)], 62, 11)
    s.ink(shade, 9, closed=True, taper=(0, 0))
    s.ink([(cx-120, -1858), (cx, -1846), (cx+120, -1858)], 8)
    s.inks([[(cx-250+i*20, -1402 + 22*(1-((i-12.5)/12.5)**2)), (cx-250+i*20, -1350 + 22*(1-((i-12.5)/12.5)**2))] for i in range(26)], 6, 'red', (0, .3))


@piece('plant', (47, -.2, 58, 16), -5.1, 1., 23)
def plant(s):
    """Ensete, den etiopiske bananplanten, som stueplante."""
    cx, r = 5290, s.rng
    leaves = [(-430, -900, .7), (420, -960, .7), (-330, -1220, .85), (310, -1270, .85), (-150, -1420, 1.), (120, -1500, 1.), (-420, -640, .6), (430, -680, .6)]
    for dx, y, k in leaves:
        tip = (cx+dx, y + abs(dx)*.55)
        mid = (cx+dx*.62, y)
        base = (cx+dx*.05, -330)
        line = smooth([base, (cx+dx*.28, (y-330)*.62), mid, tip], step=8)
        n, up, dn = 26, [], []
        for i in range(n+1):
            t = .28 + .72*i/n
            p, nn = along(line, t)
            w = 96*k*math.sin(math.pi*min(1, (i/n)**.75))**.8 + 2
            tear = 1 - .20*(i % 4 == 2)
            up.append(tuple(p + nn*w*tear))
            dn.append(tuple(p - nn*w*tear))
        form = up + dn[::-1]
        m = s.wash(form, r.choice(['green', '#3f7a52', '#54853f']), .95, var=.7, edge=.8)
        s.glaze(up + [tuple(along(line, .28 + .72*i/n)[0]) for i in range(n, -1, -1)], 'green_lo', .6, 6, within=m)
        s.inks([[tuple(along(line, .3 + .68*i/n)[0]), tuple(np.array(e[i]))] for i in range(2, n, 2) for e in (up, dn)], 2.4, 'ink', (.1, .5), opacity=.6)
        s.ink([tuple(along(line, t)[0]) for t in np.linspace(0, 1, 9)], 13, 'ink', (.05, .7))
        s.ink([tuple(along(line, t)[0]) for t in np.linspace(0, .9, 9)], 5.5, '#c65a3a', (.05, .7))
        s.ink(up, 5.5, 'ink', (.1, .1), dry=.5)
        s.ink(dn, 5, 'ink', (.1, .1), dry=.5)
    pot = [(cx-215, -400, 1), (cx+215, -400, 1), (cx+190, -200), (cx+130, 0, 1), (cx-130, 0, 1), (cx-190, -200)]
    prof = [(-400, 215), (-200, 190), (0, 130)]
    woven(s, cx, prof, 21, 7, lambda row, ph: np.where(tri(ph) < np.abs(((row-1) % 12)/6 - 1), 0, np.where(row % 12 < 7, 1, 3)), sag=16)
    outline(s, cx, prof, 9, 16)
    s.wash(oval(cx, -400, 215, 16), '#3a2622', 1.)
    s.ink(oval(cx, -400, 215, 16, n=24), 7, closed=True, taper=(0, 0))


@piece('cabinet', (63, -.2, 72, 19), -5.5, 1., 24)
def cabinet(s):
    x0, x1 = 6420, 7010
    for x in (x0+50, x1-50):
        shape(s, [(x-40, -90, 1), (x+40, -90, 1), (x+24, 0, 1), (x-24, 0, 1)], 'wood_lo', 7)
    block(s, x0, -1660, x1, -80, 'wood', 10, var=.35)
    top = [(x0-50, -1660, 1), (x0-50, -1710, 1), (x0+110, -1720), (6715, -1840), (x1-110, -1720), (x1+50, -1710, 1), (x1+50, -1660, 1)]
    shape(s, top, 'wood', 9, var=.5)
    # Kors i toppstykket
    c = (6715, -1755)
    s.wash([(c[0], c[1]-44), (c[0]+14, c[1]-14), (c[0]+44, c[1]), (c[0]+14, c[1]+14), (c[0], c[1]+44), (c[0]-14, c[1]+14), (c[0]-44, c[1]), (c[0]-14, c[1]-14)], 'gold', 1.)
    s.tibeb([(x0+10, -1625), (x1-10, -1625)], 50, 10, simple=True)
    m = block(s, x0+55, -1580, x1-55, -640, '#5b3526', 8, var=.4)
    s.light(oval(6715, -1130, 260, 420), '#d79a52', .6, 90, m)
    r = s.rng
    for y in (-1290, -960, -665):
        block(s, x0+55, y, x1-55, y+26, 'wood', 6)
    for i in range(4):
        cup(s, x0+122+i*116, -1292, .72)
        cup(s, x0+122+i*116 + 6, -1292-68, .70) if i in (0, 2) else None
    # Tallerkener og en liten jebena
    for i, col in enumerate(('red', 'green', '#2b4f78')):
        cx = x0+140+i*90
        for R, cc in ((86, 'cloth'), (62, col), (46, 'cloth'), (20, 'gold')):
            s.wash(oval(cx, -1048, R*.9, R), cc, .95)
        s.ink(oval(cx, -1048, 77, 86, n=20), 5, closed=True, taper=(0, 0))
        s.ink(oval(cx, -1048, 55, 62, n=20), 2.6, closed=True, taper=(0, 0))
    j = (6880, -962)
    f = lambda pts: [(j[0]+a, j[1]+b, *q) for a, b, *q in pts]
    s.ink(f([(-26, -196), (-92, -170), (-84, -100), (-50, -80)]), 15)
    jm = shape(s, f([(-22, -250, 1), (22, -250, 1), (18, -170), (62, -110), (64, -50), (30, 0, 1), (-30, 0, 1), (-64, -50), (-62, -110), (-18, -170)]), 'clay', 5)
    s.ink(f([(40, -120), (76, -180), (84, -200)]), 18, 'clay', (0, .2))
    s.light(f(oval(28, -70, 14, 34)), 'clay_hi', .9, 7, jm)
    # Nederste hylle: kurv og bøker
    woven(s, 6590, [(-820, 105), (-740, 118), (-670, 96)], 16, 5, lambda row, ph: np.where(tri(ph) < (row % 8)/8, 1, 0), 10)
    outline(s, 6590, [(-820, 105), (-740, 118), (-670, 96)], 6, 10)
    for i, col in enumerate(('red', 'ochre', 'green', '#2b4f78', 'red_lo', 'gold')):
        h = r.uniform(180, 235)
        block(s, 6738+i*34, -668-h, 6768+i*34, -668, col, 4.5)
        s.ink([(6742+i*34, -668-h*.75), (6764+i*34, -668-h*.75)], 3, 'gold')
    # Glassdører
    for a, b in ((x0+55, 6715), (6715, x1-55)):
        s.light([(a+30, -1570), (a+110, -1570), (b-90, -650), (b-170, -650)], '#e9f0ea', .20, 10, m)
        for q in ((a, b),):
            s.ink([(q[0]+14, -1566, 1), (q[1]-14, -1566, 1), (q[1]-14, -652, 1), (q[0]+14, -652, 1)], 15, 'wood', closed=True, taper=(0, 0))
            s.ink([(q[0]+26, -1554, 1), (q[1]-26, -1554, 1), (q[1]-26, -664, 1), (q[0]+26, -664, 1)], 4, closed=True, taper=(0, 0))
    s.ink([(6715, -1580), (6715, -640)], 6, taper=(0, 0))
    for x in (6690, 6740):
        s.wash(oval(x, -1060, 13, 13), 'gold')
        s.ink(oval(x, -1060, 13, 13, n=12), 4, closed=True)
    for a, b in ((x0+45, 6705), (6725, x1-45)):
        mm = block(s, a, -590, b, -130, '#8a4f2f', 7, var=.35)
        q = ((a+b)/2, -360)
        for R, col in ((120, 'gold'), (92, 'red'), (50, 'gold')):
            s.wash([(q[0], q[1]-R*1.35), (q[0]+R*.8, q[1]), (q[0], q[1]+R*1.35), (q[0]-R*.8, q[1])], col, 1., clip=True)
        s.ink([(q[0], q[1]-162, 1), (q[0]+96, q[1], 1), (q[0], q[1]+162, 1), (q[0]-96, q[1], 1)], 5, closed=True, taper=(0, 0))
    s.glaze(rect2(x0-10, -1660, x0+90, -80), 'wood_lo', .5, 30)


# ---------- Gulvet, sett rett ovenfra ----------
@piece('floor', (-10, 0, 90, 33), 'flat', .24, 31, crop=False, z_back=-7, z_front=26)
def floor(s):
    r = s.rng
    s.wash(rect2(-1000, -3300, 9000, 0), '#b57a48', .95, var=.5, edge=0)
    y = -3300
    while y < 0:
        x = -1000 - r.uniform(0, 900)
        while x < 9000:
            L = r.uniform(1100, 2100)
            s.glaze(rect2(x, y, x+L, y+150), r.choice(['wood_lo', 'ochre', 'wood', '#d9a064']), r.uniform(.1, .45), 6, 6)
            s.ink([(x, y), (x, y+150)], 10, taper=(0, 0))
            gl = [[(x+60, y+q), (x+L*.5, y+q+r.uniform(-12, 12)), (x+L-60, y+q)] for q in (40, 78, 116)]
            s.inks(gl, 5, 'wood_lo', (.3, .5), dry=.8, opacity=.6)
            x += L
        s.ink([(-1000, y), (4000, y+r.uniform(-4, 4)), (9000, y)], 11, taper=(0, 0), dry=.5)
        y += 150
    s.glaze(rect2(-1000, -3300, 9000, -2900), '#4a2a1c', .6, 60)
    s.light(oval(4500, -1900, 2400, 700), '#f0c27c', .35, 200)


@piece('rug', (13, 4, 70, 22), 'flat', .3, 32, crop=False, z_back=-4, z_front=14)
def rug(s):
    x0, y0, x1, y1 = 1450, -2050, 6850, -550
    s.inks([[(x0+20, y0+20+i*36), (x0-110, y0+20+i*36+s.rng.uniform(-14, 14))] for i in range(41)], 13, 'cloth', (0, .3))
    s.inks([[(x1-20, y0+20+i*36), (x1+110, y0+20+i*36+s.rng.uniform(-14, 14))] for i in range(41)], 13, 'cloth', (0, .3))
    m = s.wash(rect2(x0, y0, x1, y1), 'red', .95, var=.6)
    for d, col in ((70, 'gold'), (100, '#2b2226'), (250, 'gold'), (280, '#8c2420')):
        s.wash(rect2(x0+d, y0+d, x1-d, y1-d), col, 1., var=.5, edge=0)
    tr = []
    for i in range(43):
        x = x0+190+i*120
        for y, sg in ((y0+240, -1), (y1-240, 1)):
            tr.append([(x-48, y), (x+48, y), (x, y+sg*120)])
    for i in range(9):
        y = y0+270+i*121
        for x, sg in ((x0+240, -1), (x1-240, 1)):
            tr.append([(x, y-48), (x, y+48), (x+sg*120, y)])
    s.wash(s.mask(*tr), 'ochre', 1., edge=0)
    cy = (y0+y1)/2
    for i in range(7):
        cx = x0 + 700 + i*667
        for R, col in ((400, 'gold'), (365, '#2f5d50'), (280, 'gold'), (250, '#2b2226'), (170, 'red'), (90, 'gold')):
            st = 6
            P = []
            for q in range(4):
                for k in range(st):
                    a, b = (k/st, 1-k/st)
                    a2 = (k+1)/st
                    P += [[(a, -b), (a2, -b)], [(b, a), (b, a2)], [(-a, b), (-a2, b)], [(-b, -a), (-b, -a2)]][q]
            s.wash([(cx+u*R*.82, cy+v*R*1.05) for u, v in P], col, 1., var=.5, edge=0)
    s.inks([[(x0, y), (x1, y)] for y in range(int(y0), int(y1), 26)], 4, 'ink', (0, 0), opacity=.22, raw=False, clip=True)
    s.ink(rect(x0, y0, x1, y1), 14, closed=True, taper=(0, 0), dry=.4)


@piece('straw_floor', (12, 4, 74, 22), 'flat', .3, 33, crop=False, z_back=-5, z_front=13)
def straw_floor(s):
    r = s.rng
    for col, n in (('#5f7a34', 230), ('#8a9a45', 210), ('#b5a552', 110)):
        L = []
        for _ in range(n):
            x, y = r.gauss(4400, 1500), r.gauss(-1250, 330)
            a, q = r.uniform(-.5, .5) + (math.pi if r.random() < .5 else 0), r.uniform(120, 330)
            if 1300 < x < 7200 and -2150 < y < -450:
                L.append([(x, y), (x+math.cos(a)*q*.5, y+math.sin(a)*q*.5+r.uniform(-24, 24)), (x+math.cos(a)*q, y+math.sin(a)*q)])
        s.inks([[(u+7, v+9) for u, v in ln] for ln in L], 17, 'ink', (.1, .5), opacity=.45)
        s.inks(L, 14, col, (.1, .5))


# ---------- Spillaget ----------
def stool(s, cx, k, seed):
    """Berchuma: lav krakk skåret av ett trestykke, med buet sete."""
    f = lambda pts: [(cx + a*k, b*k, *q) for a, b, *q in pts]
    for a in (-120, 0, 118):
        p = f([(a*.7-24, -190, 1), (a*.7+24, -190, 1), (a+18, -90), (a*1.12+32, 0, 1), (a*1.12-32, 0, 1), (a-18, -90)])
        m = shape(s, p, 'wood_lo', 7, 1.1 if a == 0 else .95)
        s.inks([f([(a*1.0-18, -60-i*24), (a*1.0+18, -60-i*24)]) for i in range(3)], 4, 'gold', clip=True)
    seat = f([(-205, -262, 1), (-150, -238), (0, -226), (150, -238), (205, -262, 1), (196, -214), (120, -168), (0, -156), (-120, -168), (-196, -214)])
    m = shape(s, seat, 'wood', 8, var=.6)
    s.light(f([(-180, -250), (0, -224), (180, -250), (170, -232), (0, -206), (-170, -232)]), '#e0a566', .8, 6, m)
    s.inks([f([(-130+i*52, -204 + 14*(1-abs(i-2.5)/2.5)), (-104+i*52, -184 + 14*(1-abs(i-2.5)/2.5)), (-78+i*52, -204 + 14*(1-abs(i-2.5)/2.5))]) for i in range(5)], 5, 'gold')


@piece('stool_left', (12.5, -.2, 18.5, 4), 0, 1.4, 41, surfaces=[dict(x=13.6, w=3.9, y=2.4, what='krakk')])
def stool_left(s):
    stool(s, 1555, 1., 1)


@piece('stool_right', (66, -.2, 72, 4.5), 0, 1.4, 42, surfaces=[dict(x=66.9, w=4.3, y=2.65, what='krakk')])
def stool_right(s):
    stool(s, 6905, 1.1, 2)


@piece('coffee_table', (21, -.2, 36, 4.6), 0, 1.4, 43, surfaces=[dict(x=22, w=13, y=3.4, what='bord')], stand_for=[dict(what='jebena', x=33, y=3.4)])
def coffee_table(s):
    """Rekebot: det lave kaffebordet med åpne buer."""
    x0, x1 = 2200, 3500
    m = block(s, x0+40, -290, x1-40, 0, 'wood', 8, var=.6)
    holes = []
    n = 5
    w = (x1-x0-80)/n
    for i in range(n):
        a = x0+40+i*w
        holes.append(smooth([(a+34, 6, 1), (a+34, -130), (a+w/2, -206, 1), (a+w-34, -130), (a+w-34, 6, 1)], True))
    s.a *= 1 - s.mask(*holes)
    for i in range(n):
        a = x0+40+i*w
        arch = [(a+34, 0), (a+34, -130), (a+w/2, -206, 1), (a+w-34, -130), (a+w-34, 0)]
        s.ink(arch, 7, taper=(.03, .03))
        s.ink([(p[0] + (-9 if p[0] < a+w/2 else 9 if p[0] > a+w/2 else 0), p[1]-(12 if p[1] < -100 else 0), *p[2:]) for p in arch], 3.4, 'gold', (.03, .03), clip=True)
    s.tibeb([(x0+45, -254), (2850, -252), (x1-45, -254)], 56, 24)
    s.ink([(x0+40, -224), (2850, -222), (x1-40, -224)], 5)
    m = block(s, x0, -342, x1, -284, '#b8713f', 8, var=.6)
    s.light(rect2(x0, -340, x1, -322), '#eab473', .8, 5, m)
    s.inks([[(x0+80+i*250, -306), (x0+200+i*250, -310), (x0+290+i*250, -304)] for i in range(5)], 3, 'wood_lo', (.3, .5), dry=.6)
    s.glaze(rect2(x0, -286, x1, -262), 'wood_lo', .6, 6)


@piece('cups', (22, 3, 31, 5.6), .1, 1.8, 44, on='coffee_table', surfaces=[dict(x=23.05 + i*1.32, w=1.1, y=4.33, what='kopp') for i in range(5)])
def cups(s):
    for i in range(5):
        cup(s, 2360 + i*132, -341, 1.)


@piece('cup', (0, 0, 2, 1.4), .2, 2.4, 45, loose=True)
def one_cup(s):
    cup(s, 100, -8, 1.25)


@piece('roast_pan', (36.5, -.2, 43.5, 5), 0, 1.4, 46, surfaces=[dict(x=37.2, w=4.1, y=2.95, what='bønnepanne')], glow=dict(x=39.2, y=1.6, r=2.6, color='#ff7a2e', strength=.8))
def roast_pan(s):
    """Kullbrenner i leire med panna der bønnene skal brennes. Den er tom."""
    cx = 3920
    p = [(cx-150, -214, 1), (cx+150, -214, 1), (cx+128, -120), (cx+70, -70), (cx+110, 0, 1), (cx-110, 0, 1), (cx-70, -70), (cx-128, -120)]
    m = shape(s, p, '#b4613a', 8, var=.6)
    s.glaze([(cx-160, -220), (cx-70, -220), (cx-50, 0), (cx-120, 0)], '#6b2f22', .7, 14, within=m)
    hole = smooth([(cx-52, -70), (cx-48, -128), (cx, -150), (cx+48, -128), (cx+52, -70)], True)
    s.wash(hole, '#3a1512', 1.)
    r = s.rng
    s.wash(s.mask(*[oval(cx+r.uniform(-34, 34), -84+r.uniform(-12, 10), 15, 11) for _ in range(8)]), '#f0742c', .8)
    s.light(oval(cx, -90, 40, 24), '#ffd36b', .9, 7)
    s.ink([(cx-52, -70), (cx-48, -128), (cx, -150), (cx+48, -128), (cx+52, -70)], 6, closed=True)
    s.tibeb([(cx-142, -186), (cx, -178), (cx+142, -186)], 36, 11, simple=True)
    s.wash(s.mask(*[oval(cx-110+i*24, -222+r.uniform(-6, 4), 18, 13) for i in range(10)]), '#2b2024', 1.)
    s.light(rect2(cx-120, -232, cx+120, -214), '#ff8a3a', .7, 8)
    pan = [(cx-205, -296, 1), (cx+205, -296, 1), (cx+150, -246), (cx, -232), (cx-150, -246)]
    m = shape(s, pan, 'clay', 7)
    s.light(oval(cx+90, -270, 60, 12), 'clay_hi', .9, 7, m)
    s.ink([(cx+190, -288), (cx+330, -318), (cx+410, -340)], 22, taper=(0, .1))
    s.ink([(cx+290, -309), (cx+412, -340)], 13, 'wood', (.05, .1))


@piece('incense_burner', (43, -.2, 47, 4.2), .3, 2., 47, push=dict(from_x=45, to_x=56.2, only='big'), surfaces=[dict(x=44.1, w=1.8, y=2.5, what='røkelseskar')], glow=dict(x=45, y=2.6, r=1.8, color='#ff8a3a', strength=.8), smoke=dict(x=45, y=2.7))
def incense_burner(s):
    cx = 4500
    prof = [(-250, 98), (-190, 104), (-130, 62), (-100, 40), (-60, 62), (0, 96)]
    f = [(cx-h, y) for y, h in prof[::-1]] + [(cx+h, y) for y, h in prof]
    f = [(*p, 1) if p[1] in (0, -250) else p for p in f]
    m = shape(s, f, '#b4613a', 7, var=.6)
    s.glaze([(cx-110, -250), (cx-44, -250), (cx-20, -100), (cx-50, 0), (cx-110, 0)], '#6b2f22', .7, 10, within=m)
    s.light([(cx+30, -240), (cx+66, -240), (cx+50, -150), (cx+26, -140)], '#eaa06a', .7, 8, m)
    s.tibeb([(cx-102, -206), (cx, -196), (cx+102, -206)], 40, 9, simple=True)
    tr = [[(cx-72+i*24, -8), (cx-50+i*24, -8), (cx-61+i*24, -40)] for i in range(6)]
    s.wash(s.mask(*tr), 'gold', 1., clip=True)
    # Buede vinduer i foten
    s.wash(smooth([(cx-18, -52, 1), (cx-16, -78), (cx, -92), (cx+16, -78), (cx+18, -52, 1)], True), '#3a1512', 1.)
    r = s.rng
    coal = [oval(cx-70+i*20, -256+r.uniform(-8, 4), 17, 13) for i in range(8)]
    s.wash(s.mask(*coal), '#2b2024', 1.)
    s.wash(s.mask(*[oval(cx-50+i*32, -262, 9, 6) for i in range(4)]), '#f58a35', .8)
    s.dots([(cx-34, -274), (cx+6, -276), (cx+40, -272)], 8, '#f1dca0')
    s.ink(f, 7, closed=True, taper=(0, 0))


@piece('popcorn', (47.5, -.2, 53, 3.2), 0, 1.6, 48, surfaces=[dict(x=48.3, w=3.8, y=1.9, what='kurv med popkorn')])
def popcorn(s):
    cx, r = 5020, s.rng
    pts = sorted([(cx + r.gauss(0, 85), -140 - r.uniform(0, 1)*74) for _ in range(75)], key=lambda p: p[1])
    for x, y in pts:
        if abs(x-cx) > 165 or (y + 205) < (abs(x-cx)/165)**2*70:
            continue
        P = [(x + math.cos(a)*r.uniform(11, 21), y + math.sin(a)*r.uniform(10, 18)) for a in np.arange(0, math.tau, .9)]
        s.wash(smooth(P, True), r.choice(['#fbf1d6', '#f7e6b8', '#fff8e6']), .95, edge=.8)
        s.ink(P, 3.4, closed=True)
        s.wash(oval(x+2, y+3, 4.5, 4), 'ochre')
    prof = [(-136, 190), (-90, 178), (-40, 128), (-10, 96)]
    woven(s, cx, prof, 15, 8, lambda row, ph: np.where(row < 2, 1, np.where(tri(ph) < ((row-2) % 7)/7, 5, np.where((row-2) % 7 == 6, 4, 0))), sag=14)
    outline(s, cx, prof, 7, 14)


# Mesoben: fot, kurv og lokk. Hullet sitter til venstre, øverst i foten.
MX = 6050
HOLE = (5915, -452)
FOOT = [(-545, 215), (-500, 190), (-440, 192), (-330, 235), (-160, 318), (0, 385)]
BOWL = [(-760, 470), (-690, 462), (-620, 380), (-565, 262), (-535, 215)]
LID = [(-1330, 26), (-1290, 60), (-1230, 90), (-1140, 200), (-1010, 330), (-880, 430), (-770, 484)]


def mesob_foot(row, ph):
    a = (row % 13)/13
    d = tri(ph) + np.abs(a-.5)*2
    k = np.where(d < .42, 4, np.where(d < .95, 1, 0))
    k = np.where(d > 1.45, 2, k)
    return np.where(row % 13 == 0, 3, k)


def mesob_lid(row, ph):
    a = ((row-7) % 11)/11
    k = np.where(tri((ph) % 1) < a, 1, 0)
    k = np.where(tri(ph) < a - .42, 4, k)
    k = np.where(tri((ph+.5) % 1) < .45 - a, 2, k)
    k = np.where((row-7) % 11 == 10, 3, k)
    return np.where(row < 7, np.where(row % 2 == 0, 5, 4), k)


@piece('mesob', (55, -.3, 66, 14), 0, 1.4, 51, hole=dict(x=59.15, y=4.52, rx=.62, ry=.7), surfaces=[dict(x=56, w=9, y=10.2, what='lokk, skrått')])
def mesob(s):
    woven(s, MX, FOOT, 21, 7, mesob_foot, sag=26, stitch=13)
    outline(s, MX, FOOT, 9, 26, top=False)
    woven(s, MX, BOWL, 20, 11, lambda row, ph: np.where(row < 2, 3, np.where(tri(ph) + np.abs(((row-2) % 9)/4.5 - 1) < .95, 1, np.where((row-2) % 9 == 0, 4, 0))), sag=30, stitch=13)
    s.glaze([(MX+h*sg, y) for sg, pr in ((-1, BOWL), (1, BOWL[::-1])) for y, h in pr if y > -700], '#3a1c18', .45, 20)
    outline(s, MX, BOWL, 9, 30)
    s.glaze([(MX-230, -545), (MX+230, -545), (MX+260, -470), (MX-260, -470)], '#3a1c18', .6, 18)
    woven(s, MX, LID, 21, 9, mesob_lid, sag=34, stitch=13)
    outline(s, MX, LID, 10, 34)
    # Knott og skinnkant
    shape(s, oval(MX, -1345, 34, 30, n=14), 'red', 7)
    s.inks([[(MX+d, -1320), (MX+d*2.2, -1270), (MX+d*2.6, -1216)] for d in (-14, -7, 0, 7, 14)], 7, 'gold', (0, .4))
    # Hullet i flettingen, med løse strå
    hx, hy = HOLE
    r = s.rng
    s.wash(oval(hx, hy, 74, 80), STRAW_LO, 1., var=.6)
    s.wash(smooth([(hx + math.cos(a)*r.uniform(52, 68), hy + math.sin(a)*r.uniform(60, 74)) for a in np.arange(0, math.tau, .5)], True), '#1a0f10', 1.1)
    s.light(oval(hx+8, hy+34, 30, 20), '#8c5a26', .7, 12)
    L = []
    for a in np.arange(0, math.tau, .27):
        q = r.uniform(.55, .82)
        L.append([(hx + math.cos(a)*78, hy + math.sin(a)*84), (hx + math.cos(a)*62, hy + math.sin(a)*68), (hx + math.cos(a+.2)*68*q, hy + math.sin(a+.2)*74*q)])
    s.inks([[(x+3, y+4) for x, y in ln] for ln in L], 9, 'ink', (.1, .4))
    s.inks(L, 6, STRAW, (.1, .4))


@piece('mesob_inside', (55, -.3, 66, 14), .05, 1.4, 52, shows='når hun er inne i foten, i stedet for mesob',
       surfaces=[dict(x=58.8, w=1.4, y=3.7, what='flettet hylle'), dict(x=61.2, w=1.5, y=2.7, what='flettet hylle'), dict(x=57.9, w=1.7, y=1.6, what='flettet hylle')],
       beans=dict(x=61.2, y=.55))
def mesob_inside(s):
    """Samme mesob skåret opp, så foten blir et rom hun kan klatre ned i."""
    mesob(s)
    inner = [(y, h-40) for y, h in FOOT if y > -520]
    inner = [(-505, 158)] + inner[1:]
    inner[-1] = (-22, 345)
    cut = [(MX-h, y) for y, h in inner] + [(MX+h, y) for y, h in inner[::-1]]
    cut = smooth(cut, True)
    m = s.wash(cut, '#3b2019', 1.05, var=.6, edge=.7)
    s.light(oval(MX+60, -110, 230, 130), '#c98836', .55, 60, m)
    X, Y = grid(s)
    s.inks([[(MX-h, y), (MX, y+22), (MX+h, y)] for y, h in ((yy, np.interp(yy, [q[0] for q in inner], [q[1] for q in inner])) for yy in range(-490, -30, 23))], 5, '#8a5a30', (.02, .02), opacity=.55, dry=.5, clip=True)
    # Lys fra hullet
    s.light([(HOLE[0]-10, -500), (HOLE[0]+60, -500), (MX+220, -30), (MX-30, -30)], '#ffdc8c', .5, 16, m)
    s.ink(cut[::6], 8, closed=True, taper=(0, 0))
    for x0, x1, y in ((5878, 6020, -370), (6120, 6272, -270), (5786, 5960, -160)):
        s.wash(smooth([(x0, y), (x1, y), (x1-12, y+26), (x0+12, y+26)], True), STRAW, .95)
        s.inks([[(x, y+2), (x+7, y+25)] for x in range(x0+8, x1-6, 13)], 3, 'ink', (.1, .1), opacity=.7)
        s.ink([(x0, y, 1), (x1, y, 1), (x1-12, y+26), (x0+12, y+26)], 5.5, closed=True, taper=(0, 0))
        s.inks([[(x0+20+i*30, y+24), (x0+24+i*30, y+52+i % 2*18)] for i in range(5)], 4, STRAW_LO, (0, .5))


def bean(s, x, y, k, a, col='#6b3a22'):
    P = oval(x, y, 30*k, 21*k, a, 18)
    m = s.wash(P, col, .95, edge=.8)
    c, q = math.cos(a), math.sin(a)
    f = lambda u, v: (x + (u*c - v*q)*k, y + (u*q + v*c)*k)
    s.light(oval(*f(6, -11), 13*k, 4.5*k, a, 12), '#d79a62', .8, 2*k, m)
    s.ink([f(-27, 2), f(-10, 5), f(6, -4), f(27, -1)], 4.6*k, taper=(.15, .15))
    s.ink(P, 4.6*k, closed=True, taper=(0, 0))


@piece('beans', (59.6, -.1, 63, 2), .2, 2.4, 53, shows='sammen med mesob_inside', goal=True)
def beans(s):
    r = s.rng
    spots = [(row, i) for row, n in ((0, 6), (1, 5), (2, 3), (3, 1)) for i in range(n)]
    for row, i in sorted(spots, key=lambda q: q[0]):
        n = (6, 5, 3, 1)[row]
        bean(s, 6125 + (i-(n-1)/2)*47 + r.uniform(-6, 6), -24 - row*31, .95, r.uniform(-.6, .6), r.choice(['#6b3a22', '#7a4527', '#5a2f1e']))


@piece('loose_bean', (0, 0, 1, 1), .2, 3., 54, loose=True)
def loose_bean(s):
    bean(s, 50, -50, 1.35, -.5)


# ---------- Strå i flere dybder ----------
def tuft(s, cx, spread, n, h0, h1, cols, w=(7, 11)):
    r = s.rng
    items = sorted(((r.uniform(h0, h1), cx + r.gauss(0, spread)) for _ in range(n)), reverse=True)
    for h, x in items:
        lean = (x-cx)/spread*h*.17 + r.uniform(-.16, .16)*h
        grass(s, x, r.uniform(-4, 6), h, lean, r.uniform(*w), r.choice(cols))
    # Et strå som har knekt
    for _ in range(max(1, n//9)):
        x, h, sg = cx + r.gauss(0, spread*.7), r.uniform(h0, h1)*.7, r.choice((-1, 1))
        s.ink([(x, 0), (x+sg*14, -h*.7), (x+sg*22, -h, 1), (x+sg*h*.5, -h*.72)], 12, 'ink', (.05, .4))
        s.ink([(x, 0), (x+sg*14, -h*.7), (x+sg*22, -h, 1), (x+sg*h*.5, -h*.72)], 7, r.choice(cols), (.05, .4))


GREENS = ['#6f8a3c', '#87994a', '#4f7238', '#a5a24e', '#3f6a44']
for _i, (_sp, _n, _h) in enumerate(((95, 15, 330), (150, 22, 270), (70, 10, 390), (190, 26, 210))):
    @piece(f'grass_{_i+1}', (0, -.2, 11, 5.6), 'mange', 1.4, 60 + _i, repeat=True)
    def _tuft(s, sp=_sp, n=_n, h=_h):
        tuft(s, 550, sp, n, h*.5, h, GREENS)


# ---------- Forgrunnen ----------
@piece('front_left', (0, -1, 17, 11), 11, .8, 71, lift=-1.7, fades=True)
def front_left(s):
    r = s.rng
    for i in range(24):
        x = r.uniform(120, 1000)
        h = r.uniform(300, 900)*(1 - (x-120)/1500)
        grass(s, x, 60, h, r.uniform(-.1, .45)*h, r.uniform(18, 30), r.choice(['#26372a', '#1f2e27', '#33452c']), None)
    cup(s, 1180, 40, 3.1)
    s.glaze(rect2(0, -1100, 1700, 100), '#4a332c', .85, 0, 0)


@piece('front_right', (60, -1, 80, 11), 11, .8, 72, lift=-1.7, fades=True)
def front_right(s):
    r = s.rng
    for i in range(30):
        x = r.uniform(6750, 7900)
        h = r.uniform(300, 950)*(.35 + (x-6750)/1700)
        grass(s, x, 60, h, r.uniform(-.5, .1)*h, r.uniform(18, 30), r.choice(['#26372a', '#1f2e27', '#33452c']), None)
    for x, y, a in ((6420, -26, -.3), (6610, -20, .4)):
        bean(s, x, y, 2.8, a)
    s.glaze(rect2(6000, -1100, 8000, 100), '#5a4038', .62, 0, 0)


# ---------- Røyk ----------
@piece('smoke', (0, 0, 6, 12), 'røyk', 1., 81, loose=True)
def smoke(s):
    """Røkelsesrøyk i kinesiske skysnirkler. Lys og gjennomsiktig."""
    line = smooth([(300, 0), (330, -170), (250, -360), (340, -560), (240, -760), (330, -950), (290, -1190)], step=6)
    A = np.zeros_like(s.a)
    for off, w, o in ((0, 70, .42), (46, 20, .62), (-52, 16, .55), (84, 9, .55), (-20, 9, .7)):
        up, dn = [], []
        for t in np.linspace(0, 1, 90):
            p, n = along(line, t)
            q = off*math.sin(t*7 + off)*(.15 + 1.2*t)
            v = w*(.25 + t)*math.sin(math.pi*min(1, t*.96 + .04))**.6
            up.append(tuple(p + n*(q+v)))
            dn.append(tuple(p + n*(q-v)))
        A = np.maximum(A, gaussian_filter(s.mask(up + dn[::-1]), 14 if w > 40 else 3)*o)
    # Skysnirkler som vokser ut av strålen
    curls = Sheet(s.box, s.s, 82)
    L = []
    for t0, R, sg in ((.16, 44, 1), (.34, 58, -1), (.5, 66, 1), (.66, 74, -1), (.8, 70, 1)):
        p, _ = along(line, t0)
        c = p + np.array([sg*(R+16), -R*1.2])
        spiral = [(c[0] - sg*math.cos(a)*R*(1-a/8.6), c[1] - math.sin(a)*R*(1-a/8.6)) for a in np.linspace(0, 7, 30)]
        L.append([tuple(p + np.array([0, R*.9])), tuple(p + np.array([sg*4, 0]))] + spiral)
    curls.inks(L, 11, 'cloth', (.25, .35))
    A = np.maximum(A, gaussian_filter(curls.a, 1.2)*.8)
    A *= np.clip(.55 + s.low*.8, 0, 1)
    s._over(np.ones_like(s.rgb)*np.array([1, .96, .86], np.float32), A)


# ---------- Kjøring ----------
def render(name):
    p = PIECES[name]
    x0, y0, x1, y1 = p['box']
    k = p['scale']*(.5 if FAST else 1)
    s = Sheet((x0*100, -y1*100, x1*100, -y0*100), k, p['seed'])
    p['fn'](s)
    if p['fade']:
        # Luft mellom spillaget og det som står bak
        s.rgb += (rgb('#e6cd9c') - s.rgb)*p['fade']
    img = s.image()
    box = (0, 0, *img.size)
    if p['crop']:
        box = img.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
        img = img.crop(box)
    if img.getchannel('A').getextrema()[0] == 255:
        img = img.convert('RGB')
    img.save(OUT / f'livingroom_{name}.webp', quality=90, method=4)
    u = k*100
    meta = {'file': f'livingroom_{name}.webp', 'w': round(img.width/u, 2), 'h': round(img.height/u, 2), 'z': p['z']}
    if not p['info'].get('loose') and not p['info'].get('repeat'):
        meta['x'] = round(x0 + box[0]/u, 2)
        if p['z'] != 'flat':
            meta['y'] = round(y1 - box[3]/u + p['lift'], 2)
    return name, {**meta, **p['info']}


# Hvor stråtustene står: nummer, x, dybde. Foran, bak og mellom tingene.
random.seed(4)
GRASS = [(4 if z == 4.4 else random.randint(1, 4), round(x + random.uniform(-.8, .8), 1), z)
         for z, xs in ((-2.4, range(14, 72, 5)), (-.8, (20, 36.5, 47, 54, 66)), (4.4, (18, 27, 37, 47, 53, 65)), (7, (23, 42, 70))) for x in xs]


def layout(parts):
    """layers og glows har kjøkkenets format. level er det spillet trenger for å gjøre rommet til et nivå."""
    layers, glows, surfaces, level = [], [], [], {}
    for n, p in parts.items():
        name = f'livingroom_{n}'
        if p['z'] == 'flat':
            layers.append(dict(name=name, x=p['x'], y={'floor': 0, 'rug': .01}.get(n, .02), w=p['w'], h=round(p['z_front'] - p['z_back'], 2), z=p['z_back'], flat=True))
        elif 'x' in p:
            layer = {k: p[k] for k in ('x', 'y', 'w', 'h', 'z')}
            if p.get('fades'):
                layer['foreground'] = True
            layers.append(dict(name=name, **layer))
        if 'glow' in p:
            g = p['glow']
            glows.append(dict(x=g['x'], y=g['y'], d=g['r']*2, z=round(p['z'] + .05, 2), o=round(g['strength']*.6, 2), color=g['color'], follows=name))
        surfaces += [dict(s, layer=name) for s in p.get('surfaces', [])]
        for k in ('push', 'smoke', 'hole', 'beans', 'stand_for'):
            if k in p:
                level[k] = dict(p[k], layer=name) if isinstance(p[k], dict) else p[k]
    for i, x, z in GRASS:
        p = parts.get(f'grass_{i}')
        if p:
            layers.append(dict(name=f'livingroom_grass_{i}', x=round(x - p['w']/2, 2), y=-.05, w=p['w'], h=p['h'], z=z, sway=True))
    level.update(width=80, play_z=1.6, surfaces=surfaces, inside=dict(hide='livingroom_mesob', show=['livingroom_mesob_inside', 'livingroom_beans']))
    return {'layers': layers, 'glows': glows, 'level': level, 'parts': parts}


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    names = only or sorted(PIECES, key=lambda n: -(PIECES[n]['box'][2]-PIECES[n]['box'][0])*(PIECES[n]['box'][3]-PIECES[n]['box'][1])*PIECES[n]['scale']**2)
    path = OUT / 'layers.json'
    parts = json.loads(path.read_text(encoding='utf-8'))['parts'] if path.exists() else {}
    with ProcessPoolExecutor(4) as ex:
        for n, meta in ex.map(render, names):
            parts[n] = meta
            print(n, meta['w'], 'x', meta['h'], flush=True)
    parts = {n: parts[n] for n in PIECES if n in parts}
    path.write_text(json.dumps(layout(parts), indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
