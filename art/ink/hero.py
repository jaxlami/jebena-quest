"""Helten i Jebena Quest, tegnet med tusj og pigment i egne deler.

    python3 art/ink/hero.py            # ferdige bilder i art/renders/hero/
    python3 art/ink/hero.py --rask     # lav oppløsning

Alle delene har samme lerret, så de passer oppå hverandre uten måling.
rig.json forteller rekkefølge, leddpunkter og hvor sålene treffer gulvet.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ink import Sheet, along, oval, smooth  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'renders/hero'
W, H, GROUND = 1000, 1500, 1450
FAST = '--rask' in sys.argv
S = 1 if FAST else 2
SAVE = 1 if FAST else 1.0   # lagres i 1000 x 1500


def sheet(seed):
    return Sheet((0, 0, W, H), S, seed)


# ---------- Hodet ----------
HAIR = [(676, 262), (694, 190), (650, 104), (556, 62), (446, 70), (360, 128), (326, 224), (338, 318), (372, 372), (420, 372)]
FACE = [(412, 236), (408, 300), (420, 366), (462, 424), (534, 456), (604, 440), (652, 396), (676, 344),
        (672, 306), (683, 262), (672, 196), (620, 146), (540, 134), (462, 160)]


def puff():
    """Løst, krøllete hår i nakken."""
    s = sheet(21)
    r = s.rng
    pts = [(338, 236), (270, 262), (216, 322), (206, 394), (240, 456), (306, 482), (380, 470), (436, 420), (430, 320)]
    base = smooth(pts, True)
    s.wash(base, 'hair', var=.5)
    curls = []
    for i in range(190):
        k = r.random()**.45
        a = r.uniform(0, math.tau)
        x, y = 322 + math.cos(a)*112*k, 366 + math.sin(a)*112*k
        q, a0, turn = r.uniform(6, 13), r.uniform(0, 6), r.choice((-1, 1))
        curls.append([(x + math.cos(a0 + turn*t)*q*(1-t*.12), y + math.sin(a0 + turn*t)*q*(1-t*.12)) for t in np.linspace(0, 4.6, 14)])
    s.inks(curls[:120], 4.6, 'ink', (.1, .4), raw=True)
    s.inks(curls[120:], 2.1, 'hair_hi', (.3, .5), opacity=.6, raw=True, clip=True)
    edge = []
    for i in range(62):
        p, n = along(base + base[:1], i/62)
        q, a0 = r.uniform(7, 13), r.uniform(0, 6)
        edge.append([(p[0] + math.cos(a0+t)*q, p[1] + math.sin(a0+t)*q) for t in np.linspace(0, 4.4, 13)])
    s.inks(edge, 5, 'ink', (.1, .5), raw=True)
    return s


def head():
    s = sheet(31)
    # Hals
    neck = smooth([(484, 400, 1), (482, 470), (470, 520, 1), (606, 520, 1), (594, 468), (592, 410, 1)], True)
    s.wash(neck, 'skin', 1.1)
    s.glaze([(470, 396), (600, 420), (600, 470), (540, 482), (476, 462)], 'skin_lo', .75, 5)
    s.ink([(484, 420), (482, 470), (472, 516)], 6, taper=(.2, .2))
    s.ink([(592, 424), (595, 470), (604, 514)], 6, taper=(.2, .2))
    # Hår bak
    hair = smooth(HAIR, True)
    s.wash(hair, 'hair', var=.4)
    # Øre
    ear = smooth(oval(400, 318, 25, 38, -.12, 14), True)
    # Ansikt
    face = smooth(FACE, True)
    fm = s.wash(face, 'skin', .92, var=.3, edge=.35)
    s.light(oval(560, 220, 90, 42), 'skin_hi', .55, 22, fm)
    s.light(oval(520, 372, 66, 40), 'skin_hi', .35, 18, fm)
    s.glaze([(404, 230), (440, 226), (446, 330), (490, 410), (560, 446), (610, 440), (540, 470), (440, 430), (400, 330)], 'skin_lo', .6, 9, within=fm)
    s.glaze(oval(478, 372, 42, 27), 'rose', .42, 11, within=fm)
    s.glaze(oval(652, 364, 20, 25), 'rose', .42, 9, within=fm)
    s.ink([(416, 350), (440, 402), (486, 442), (540, 457), (600, 442), (650, 398), (676, 346), (672, 306), (683, 264), (678, 222)], 7.5, taper=(.12, .15))
    # Fletter tett inntil hodet: mørke bånd med hodebunn mellom
    cap = smooth([(686, 246), (694, 186), (650, 104), (556, 62), (446, 70), (360, 128), (326, 224), (338, 318), (372, 366),
                  (398, 350), (408, 290), (420, 236), (462, 178), (540, 150), (618, 160), (668, 204)], True)
    cm = s.wash(cap, 'hair', 1.0, var=.35)
    starts = [(676, 214), (636, 168), (576, 152), (516, 156), (464, 180), (428, 222), (410, 278)]
    mids = [(604, 88), (556, 84), (500, 86), (446, 100), (408, 138), (384, 194), (372, 262)]
    ends = [(400, 92), (376, 128), (356, 166), (344, 206), (336, 244), (336, 284), (346, 322)]
    rows = [smooth(p, step=3) for p in zip(starts, mids, ends)]
    for i in range(6):
        gap = [tuple((np.array(a[i]) + a[i+1])/2) for a in (starts, mids, ends)]
        s.ink(gap, 3, 'skin_lo', (.25, .35), opacity=.95, clip=True)
    for row in rows:
        n = 17
        plait, shine = [], []
        for k in range(1, n):
            t = k/n
            p, nn = along(row, t)
            tt = np.array([nn[1], -nn[0]])
            w = 15*(1 - .45*t)
            for sgn in (-1, 1):
                plait.append([tuple(p + nn*sgn*w), tuple(p + nn*sgn*w*.55 + tt*6), tuple(p + tt*9)])
            shine.append([tuple(p + nn*w*.6 - tt*1), tuple(p + nn*w*.2 + tt*5)])
        s.inks(plait, 2.6, 'ink', (.2, .3), clip=True)
        s.inks(shine, 2.6, 'hair_hi', (.3, .4), opacity=.55, clip=True)
    s.ink([(682, 256), (694, 188), (650, 103), (556, 61), (446, 69), (360, 127), (325, 224), (337, 318), (370, 368)], 9, taper=(.1, .2), dry=.6)
    s.ink([(684, 240), (668, 203), (618, 159), (540, 149), (462, 177), (421, 234), (408, 290)], 5, taper=(.2, .3))
    # Små hår ved panna
    s.inks([[(x, y), (x+dx, y+13), (x+dx*2.2, y+17)] for x, y, dx in ((640, 170, 4), (604, 156, 3), (560, 150, -3), (505, 156, -4), (452, 186, -3), (430, 220, 3))], 2, 'ink', (.1, .7))
    s.wash(ear, 'skin', .95)
    s.glaze(oval(405, 320, 12, 22), 'skin_lo', .7, 3)
    s.ink([(412, 284), (392, 280), (375, 306), (381, 340), (402, 356), (415, 346)], 6, taper=(.2, .25))
    s.ink([(408, 302), (394, 300), (392, 322), (402, 334)], 3, 'ink_soft')
    s.ink(oval(399, 371, 11, 14, 0, 14), 4.4, 'gold', closed=True)
    s.ink([(389, 366), (391, 380), (400, 385)], 1.6, 'gold_hi')
    # Gullkjede over panna
    chain = smooth([(424, 226), (470, 196), (545, 178), (620, 186), (672, 216)], step=3)
    s.ink(chain, 2.4, 'gold', (0, 0), raw=True)
    s.dots([tuple(along(chain, t)[0]) for t in np.linspace(.04, .96, 17)], 3.8, 'gold')
    drop = [(598, 184, 1), (608, 200), (598, 212, 1), (588, 200)]
    s.wash(smooth(drop, True), 'gold', 1.0)
    s.ink(drop, 2.2, 'ink_soft', closed=True)
    return s


NEAR = [(428, 310), (456, 280), (504, 268), (548, 284), (572, 312), (538, 332), (490, 338), (452, 328)]
FAR = [(612, 310), (632, 280), (656, 276), (674, 298), (671, 318), (650, 332), (628, 328)]


def eyes():
    s = sheet(41)
    for e in (NEAR, FAR):
        m = s.wash(smooth(e, True), 'eye', .9, var=.1, edge=.6)
        s.glaze([(420, 262), (690, 262), (690, 288), (420, 292)], 'cloth_blue', .55, 5, within=m)
    return s


def pupils():
    s = sheet(42)
    for cx, cy, rx, ry in ((516, 301, 25, 32), (650, 303, 17, 28)):
        m = s.wash(oval(cx, cy, rx, ry), '#4a2417', 1.1, edge=.9)
        s.light(oval(cx, cy + ry*.55, rx*.6, ry*.35), 'ochre', .8, 4, m)
        s.wash(oval(cx+1, cy-2, rx*.62, ry*.68), 'ink', clip=True)
        s.wash(oval(cx + rx*.32, cy - ry*.38, rx*.24, ry*.2), '#fffaf0', 1, 0, 0, 0)
        s.wash(oval(cx - rx*.35, cy + ry*.35, rx*.11, ry*.1), '#fffaf0', 1, 0, 0, 0, .8)
    return s


def features():
    """Øyelokk, bryn, nese og munn."""
    s = sheet(43)
    s.ink([(418, 318), (440, 294), (468, 275), (506, 266), (550, 281), (577, 314)], 10.5, taper=(.28, .22))
    s.ink([(418, 318), (404, 314)], 5, taper=(.1, .8))
    s.ink([(446, 327), (490, 339), (538, 333), (570, 315)], 3.4, 'ink', (.3, .3))
    s.ink([(442, 272), (474, 254), (510, 248), (548, 259)], 2.8, 'ink_soft', (.3, .4))
    s.ink([(608, 314), (630, 281), (656, 273), (676, 296), (681, 312)], 9, taper=(.25, .25))
    s.ink([(624, 328), (650, 333), (671, 319)], 3, 'ink', (.3, .3))
    s.ink([(630, 262), (652, 256), (670, 268)], 2.4, 'ink_soft', (.3, .4))
    s.ink([(430, 250), (464, 224), (512, 216), (562, 232)], 8.5, taper=(.55, .25), dry=.5)
    s.ink([(622, 232), (646, 224), (676, 242)], 7.5, taper=(.3, .5), dry=.4)
    # Brynet går over i nesa, som i kirkekunsten
    s.ink([(618, 234), (603, 258), (600, 296), (608, 336), (621, 356), (615, 370), (598, 372)], 4.6, 'ink', (.35, .25))
    s.ink([(574, 362), (569, 370), (576, 376)], 3, 'ink_soft', (.3, .4))
    lips = smooth([(562, 405), (580, 400), (594, 403), (606, 400), (622, 402), (608, 415), (592, 419), (574, 415)], True)
    s.wash(lips, '#a4513c', .85, edge=.25)
    s.light(oval(592, 412, 12, 3), 'skin_hi', .5, 2)
    s.ink([(544, 392), (556, 403), (578, 408), (594, 409), (610, 407), (627, 401), (637, 389)], 3.8, 'ink', (.2, .25))
    s.ink([(538, 388), (545, 391), (549, 398)], 2.4, 'ink_soft', (.3, .4))
    s.ink([(580, 429), (592, 432), (604, 429)], 2.2, 'skin_lo', (.4, .4))
    return s


def lids():
    """Lukkede øyne, vises når hun blunker."""
    s = sheet(44)
    for e in (NEAR, FAR):
        c = np.mean(e, 0)
        big = [tuple(c + (np.array(p) - c)*1.09) for p in e]
        s.wash(smooth(big, True), 'skin', .95, edge=.1)
    s.ink([(418, 312), (456, 330), (500, 337), (544, 330), (577, 312)], 9, taper=(.3, .3))
    s.ink([(608, 314), (634, 330), (658, 328), (680, 312)], 8, taper=(.3, .3))
    s.inks([[(440, 325), (432, 336)], [(464, 334), (459, 346)], [(490, 338), (488, 350)]], 3.4, taper=(.1, .6))
    s.ink([(444, 292), (480, 282), (530, 286)], 2.6, 'ink_soft', (.3, .4))
    return s


def braid_near():
    s = sheet(51)
    line = smooth([(388, 366), (374, 430), (386, 510), (402, 588)], step=3)
    n = 13
    for k in range(n):
        for sgn in (-1, 1):
            t = (k + .25 + .25*sgn)/n
            p, nn = along(line, t)
            tt = np.array([nn[1], -nn[0]])
            w = 21 - 7*t
            a = math.atan2(tt[1], tt[0]) - sgn*.62
            lobe = oval(*(p + nn*sgn*w*.42), 17 - 3*t, w*.56, a, 18)
            s.wash(lobe, 'hair', 1.0, edge=.4)
            s.ink(lobe, 3.4, closed=True)
            q = p + nn*sgn*w*.45
            s.ink([tuple(q - tt*8), tuple(q + tt*1 + nn*sgn*2), tuple(q + tt*8)], 2.2, 'hair_hi', opacity=.7)
    for t, col in ((.62, 'gold'), (.97, 'red'), (1., 'gold')):
        p, nn = along(line, t)
        tt = np.array([nn[1], -nn[0]])
        ring = [tuple(p + nn*17 - tt*6), tuple(p + nn*17 + tt*6), tuple(p - nn*17 + tt*6), tuple(p - nn*17 - tt*6)]
        s.wash(ring, col, 1.05)
        s.ink([(*q, 1) for q in ring], 3, closed=True)
    s.inks([[(402 + d, 594), (403 + d*1.5, 616), (400 + d*1.3, 640 - abs(d))] for d in (-9, -4, 1, 6, 10)], 6, 'ink', (0, .6))
    return s


# ---------- Klærne ----------
def torso():
    s = sheet(61)
    body = smooth([(470, 484), (424, 502), (402, 548), (412, 640), (418, 742, 1), (624, 742, 1), (632, 640), (648, 548),
                   (636, 506), (602, 484, 1), (572, 508), (530, 508), (492, 488, 1)], True)
    m = s.wash(body, 'cloth', .95, var=.25)
    s.glaze([(398, 500), (440, 520), (446, 640), (470, 750), (400, 750)], 'cloth_blue', .7, 9, within=m)
    s.glaze([(640, 520), (622, 560), (610, 660), (606, 750), (640, 750), (660, 560)], 'cloth_lo', .6, 8, within=m)
    s.tibeb([(556, 512), (566, 620), (570, 742)], 46, 7)
    s.ink([(532, 512), (542, 620), (546, 742)], 2.6, taper=(.1, .1))
    s.ink([(580, 512), (590, 620), (594, 742)], 2.6, taper=(.1, .1))
    s.tibeb([(488, 490), (528, 512), (576, 512), (606, 486)], 22, 9, simple=True, clip=False)
    s.ink([(482, 498), (524, 524), (580, 524), (612, 494)], 3, taper=(.1, .1))
    s.ink([(470, 484), (424, 502), (402, 548), (412, 640), (418, 742)], 7, taper=(.1, .1))
    s.ink([(604, 484), (638, 506), (649, 548), (633, 640), (624, 742)], 6, taper=(.1, .1))
    s.inks([[(440, 640), (470, 676), (516, 700)], [(436, 690), (470, 714), (506, 722)]], 3, 'ink_soft', (.3, .6), opacity=.7)
    return s


HEM = [(302, 1196), (362, 1222), (430, 1212), (500, 1232), (574, 1218), (640, 1228), (708, 1206), (742, 1186)]


def skirt():
    s = sheet(62)
    left = [(417, 722), (404, 800), (366, 960), (322, 1100), (302, 1196, 1)]
    right = [(742, 1186, 1), (714, 1080), (668, 930), (634, 800), (626, 722, 1)]
    form = smooth([(417, 722, 1)] + left[1:] + HEM[1:-1] + right, True)
    m = s.wash(form, 'cloth', .95, var=.3)
    # Folder: brede, våte skygger og noen få tusjstrek
    s.glaze([(414, 730), (440, 730), (424, 900), (384, 1080), (352, 1230), (290, 1210), (330, 1060), (380, 900)], 'cloth_blue', .8, 9, 8, within=m)
    s.glaze([(486, 760), (500, 900), (478, 1080), (462, 1230), (420, 1230), (446, 1080), (474, 900)], 'cloth_lo', .75, 8, 8, within=m)
    s.glaze([(628, 760), (642, 860), (700, 1060), (750, 1190), (700, 1220), (668, 1060), (630, 900)], 'cloth_blue', .7, 8, 8, within=m)
    s.glaze([(420, 706), (624, 706), (630, 748), (416, 748)], 'cloth_lo', .75, 7, within=m)
    # Midtbord ned til falden, typisk for en habesha kemis
    s.tibeb([(571, 722), (582, 840), (602, 1010), (620, 1168)], 58, 13)
    s.ink([(541, 722), (552, 842), (572, 1012), (590, 1160)], 3, taper=(.05, .05))
    s.ink([(600, 722), (612, 838), (632, 1008), (650, 1160)], 3, taper=(.05, .05))
    band = [(x, y - 42) for x, y in HEM]
    band[0], band[-1] = (308, 1158), (730, 1148)
    s.tibeb(band, 62, 15)
    line = smooth(band, step=4)
    s.ink([tuple(along(line, t)[0] + along(line, t)[1]*-32) for t in np.linspace(0, 1, 12)], 3.4, taper=(.05, .05))
    s.ink([tuple(along(line, t)[0] + along(line, t)[1]*32) for t in np.linspace(0, 1, 12)], 3, taper=(.05, .05))
    s.glaze([(414, 1000), (384, 1080), (352, 1240), (290, 1220), (330, 1060)], 'cloth_blue', .5, 8, within=m)
    s.glaze([(470, 1100), (478, 1240), (420, 1240), (440, 1100)], 'cloth_lo', .5, 7, within=m)
    s.ink(left, 8, taper=(.1, .08), dry=.4)
    s.ink(right, 7.5, taper=(.08, .1))
    s.ink(HEM, 6.5, taper=(.05, .05))
    s.ink([(452, 736), (450, 860), (418, 1000), (394, 1108)], 4.6, 'ink', (.25, .6), dry=.8)
    s.ink([(496, 730), (508, 880), (494, 1020), (484, 1114)], 3.8, 'ink_soft', (.3, .6), dry=.8)
    s.ink([(610, 740), (640, 860), (676, 1000), (700, 1110)], 4.2, 'ink', (.3, .6), dry=.8)
    s.ink([(432, 744), (424, 820), (404, 900)], 3, 'ink_soft', (.3, .6))
    # Rødt belte
    belt = smooth([(414, 716), (470, 730), (560, 732), (628, 714)], step=4)
    s.wash([tuple(along(belt, t)[0] + along(belt, t)[1]*v) for v, ts in ((-13, np.linspace(0, 1, 20)), (13, np.linspace(1, 0, 20))) for t in ts], 'red', 1.05)
    s.ink([(414, 703), (470, 717), (560, 719), (628, 701)], 4, taper=(.05, .05))
    s.ink([(414, 729), (470, 743), (560, 745), (628, 727)], 4, taper=(.05, .05))
    s.ink([(416, 716), (470, 730), (560, 732), (626, 714)], 2.2, 'gold', (0, 0))
    return s


def netela():
    """Det tynne sjalet over skuldrene."""
    s = sheet(63)
    form = smooth([(468, 470), (420, 488), (380, 530), (372, 590), (410, 624), (480, 632), (560, 606), (626, 566), (664, 528),
                   (650, 496), (606, 474, 1), (580, 512), (536, 524), (492, 502)], True)
    m = s.wash(form, 'cloth', .75, var=.2, edge=.7)
    s.glaze([(380, 560), (440, 590), (520, 584), (620, 540), (660, 520), (640, 580), (540, 630), (430, 640), (370, 610)], 'cloth_blue', .55, 8, within=m)
    s.glaze([(470, 480), (500, 524), (560, 540), (600, 516), (580, 512), (536, 524), (492, 502)], 'cloth_lo', .8, 4, within=m)
    edge = [(376, 584), (412, 614), (480, 620), (558, 594), (622, 555), (658, 522)]
    s.ink(edge, 6, 'red', (.03, .03), clip=True)
    s.ink([(x, y-9) for x, y in edge], 3, 'gold', (.03, .03), clip=True)
    s.ink([(x, y-15) for x, y in edge], 1.6, 'green', (.03, .03), clip=True)
    s.ink([(468, 470), (420, 488), (380, 530), (372, 590), (410, 624), (480, 632), (560, 606), (626, 566), (664, 528), (650, 496), (606, 474)], 6.5, taper=(.12, .12))
    s.ink([(468, 470), (492, 502), (536, 524), (580, 512), (606, 474)], 5, taper=(.12, .12))
    s.inks([[(436, 500), (430, 540), (450, 580)], [(462, 494), (474, 536), (520, 566)], [(500, 520), (536, 552), (590, 548)], [(616, 494), (612, 520), (584, 544)]], 3.2, 'ink_soft', (.2, .6), dry=.6, clip=True)
    # Kjede med ravperler
    neck = smooth([(486, 474), (508, 506), (548, 520), (584, 506), (600, 474)], step=2)
    beads = [tuple(along(neck, t)[0]) for t in np.linspace(.05, .95, 12)]
    for i, b in enumerate(beads):
        o = oval(*b, 6.6, 6.2, 0, 14)
        s.wash(o, 'red' if i % 3 == 1 else 'gold', 1.05, edge=.8)
        s.ink(o, 2, closed=True)
    s.dots([(x-1.8, y-2) for x, y in beads], 1.3, '#fff3cf')
    return s


def netela_tail():
    s = sheet(64)
    left = [(418, 516), (366, 580), (330, 690), (300, 820), (262, 936, 1)]
    right = [(346, 962, 1), (386, 840), (412, 700), (446, 580, 1)]
    m = s.wash(smooth([(440, 510, 1)] + left + right, True), 'cloth', .85, var=.25, edge=.6)
    s.glaze([(400, 560), (420, 640), (380, 820), (346, 962), (312, 952), (350, 800), (376, 660)], 'cloth_blue', .75, 7, within=m)
    s.tibeb([(276, 892), (320, 906), (368, 908)], 40, 5)
    s.ink([(284, 872), (326, 885), (374, 888)], 2.8)
    s.ink([(270, 912), (314, 927), (360, 929)], 2.8)
    s.ink(left, 6.5, taper=(.1, .08), dry=.4)
    s.ink(right, 6, taper=(.08, .1))
    s.ink([(262, 936), (300, 950), (346, 962)], 4.6)
    s.ink([(404, 600), (380, 700), (346, 850)], 3.4, 'ink_soft', (.3, .6), dry=.8)
    s.inks([[(268 + i*8.4, 942 + i*2.6), (262 + i*8.6, 956 + i*2.6), (262 + i*8.4, 972 + i*2.6)] for i in range(10)], 2.6, 'ink_soft', (0, .5))
    return s


# ---------- Armer og bein ----------
def arm(seed, dx, dy, far):
    """Avslappet arm med vid erme, tibeb-mansjett og tom hånd."""
    s = sheet(seed)
    sh = lambda pts: [(p[0]+dx, p[1]+dy, *p[2:]) for p in pts]
    hand = sh([(388, 804), (384, 836), (376, 862), (378, 892), (388, 916), (402, 926), (414, 918), (424, 892), (428, 860), (426, 804)])
    m = s.wash(smooth(hand, True), 'skin', 1.12 if far else .95, edge=.4)
    s.glaze(sh([(380, 800), (430, 800), (430, 836), (380, 836)]), 'skin_lo', .8, 5, within=m)
    s.ink(sh([(388, 820), (384, 838), (376, 862), (378, 892), (388, 916), (402, 926), (414, 918), (424, 892), (429, 858), (427, 820)]), 5.4, taper=(.1, .1))
    s.inks([sh([(392, 884), (394, 904), (399, 918)]), sh([(405, 886), (407, 904), (408, 918)])], 2.8, 'ink', (.4, .2))
    s.ink(sh([(423, 850), (436, 868), (436, 892), (426, 900), (420, 886)]), 4.4, taper=(.15, .3))
    s.wash(smooth(sh([(424, 852), (434, 868), (434, 890), (427, 897), (420, 884), (418, 860)]), True), 'skin', 1.0, edge=.1)
    left = sh([(436, 506), (396, 524), (374, 590), (366, 690), (362, 760), (354, 826, 1)])
    right = sh([(450, 832, 1), (452, 760), (462, 670), (474, 580), (468, 520)])
    form = smooth(sh([(452, 500)]) + left + right, True)
    m = s.wash(form, 'cloth', 1.05 if far else .92, var=.25)
    s.glaze(sh([(440, 540), (452, 640), (440, 740), (436, 840), (470, 840), (480, 560)]), 'cloth_blue', .75, 8, within=m)
    s.glaze(sh([(376, 640), (404, 668), (440, 676), (404, 690), (368, 680)]), 'cloth_lo', .8, 4, within=m)
    if far:
        s.glaze(sh([(350, 490), (490, 490), (490, 850), (340, 850)]), 'cloth_lo', .5, 4, within=m)
    s.tibeb(sh([(358, 796), (404, 806), (450, 802)]), 42, 6)
    s.ink(sh([(361, 774), (406, 784), (452, 780)]), 2.8)
    s.ink(sh([(354, 820), (402, 831), (450, 826)]), 5, taper=(.05, .05))
    s.ink(left, 6.8, taper=(.18, .06), dry=.3)
    s.ink(right, 6, taper=(.06, .25))
    s.inks([sh([(374, 652), (398, 672), (430, 676)]), sh([(456, 640), (438, 664), (416, 668)]), sh([(372, 700), (390, 708), (410, 706)])], 3.6, 'ink_soft', (.15, .6))
    s.ink(sh([(410, 560), (398, 620)]), 3, 'ink_soft', (.3, .6), dry=.6)
    return s


def leg(seed, dx, far):
    """Bein med rød, strikket ullsokk. Fortsetter opp under skjørtet."""
    s = sheet(seed)
    sh = lambda pts: [(p[0]+dx, p[1], *p[2:]) for p in pts]
    skin = smooth(sh([(408, 1080, 1), (412, 1200), (420, 1300, 1), (478, 1300, 1), (490, 1200), (490, 1080, 1)]), True)
    m = s.wash(skin, 'skin', 1.1 if far else .95)
    s.glaze(sh([(400, 1080), (500, 1080), (500, 1236), (400, 1246)]), 'skin_lo', .8, 8, within=m)
    s.ink(sh([(408, 1080), (412, 1200), (420, 1300)]), 6, taper=(0, .1))
    s.ink(sh([(490, 1080), (490, 1200), (478, 1300)]), 6, taper=(0, .1))
    sock = sh([(414, 1286), (416, 1340), (410, 1396), (404, 1430), (424, 1449, 1), (500, 1449), (556, 1447), (570, 1424), (548, 1398),
               (506, 1376), (486, 1340), (486, 1286, 1), (450, 1294)])
    form = smooth(sock, True)
    m = s.wash(form, 'red', 1.15 if far else .95, var=.4, edge=.4)
    # Norsk strikkemønster i lyst garn
    for y, amp in ((1322, 8), (1344, 8)):
        pts = [(414 + dx + i*6.2, y + (amp if i % 2 else 0) + 2) for i in range(13)]
        s.ink([(*p, 1) for p in pts], 3.4, 'cloth', (0, 0), clip=True, rough=2)
    s.dots(sh([(420 + i*11, 1366) for i in range(8)]), 2.6, 'cloth', clip=True)
    s.dots(sh([(438 + i*13, 1408 + (i % 2)*8) for i in range(9)]), 2.4, 'cloth', clip=True)
    s.wash(smooth(sh([(546, 1396), (574, 1400), (580, 1450), (532, 1452), (534, 1424)]), True), 'cloth', 1.0, clip=True)
    s.glaze(sh([(400, 1424), (480, 1436), (580, 1432), (580, 1455), (400, 1455)]), 'red_lo', .7, 4, within=m)
    cuff = smooth(sh([(406, 1280), (450, 1290), (494, 1280), (494, 1306), (450, 1316), (408, 1306)]), True)
    s.wash(cuff, 'cloth', 1.0)
    s.inks([sh([(x, 1287), (x, 1309)]) for x in range(414, 494, 8)], 1.8, 'ink_soft', (.1, .1), opacity=.7)
    s.ink(sh([(406, 1280), (450, 1290), (494, 1280), (494, 1306), (450, 1316), (408, 1306)]), 4.6, closed=True)
    s.ink(sh([(415, 1314), (416, 1346), (410, 1396), (404, 1430), (424, 1449), (500, 1449), (556, 1447), (570, 1424), (548, 1398), (506, 1376), (487, 1344), (486, 1314)]), 6.6, taper=(.06, .06))
    s.ink(sh([(424, 1398), (440, 1412), (438, 1432)]), 3, 'red_lo', (.3, .5))
    if far:
        s.glaze(sh([(390, 1270), (590, 1270), (590, 1460), (390, 1460)]), 'cloth_lo', .45, 2, within=np.ones_like(m))
    return s


# Rekkefølge bakerst til forrest: navn, tegner, forelder, ledd, dybde i spillenheter
PARTS = [
    ('netela_tail', netela_tail, 'body', (430, 530), -.30),
    ('arm_back', lambda: arm(72, 190, 4, True), 'body', (622, 540), -.24),
    ('leg_back', lambda: leg(82, 116, True), 'root', (566, 1080), -.12),
    ('leg_front', lambda: leg(81, -22, False), 'root', (428, 1080), -.06),
    ('body', None, 'root', (520, 1080), 0),
    ('arm_front', lambda: arm(71, 0, 22, False), 'body', (430, 568), .12),
    ('hair_puff', puff, 'head', (380, 350), .02),
    ('head', head, 'body', (536, 480), .06),
    ('eyes', eyes, 'head', (560, 305), .07),
    ('pupils', pupils, 'head', (560, 305), .075),
    ('features', features, 'head', (560, 305), .08),
    ('lids', lids, 'head', (560, 305), .085),
    ('netela', netela, 'body', (520, 520), .14),
    ('braid', braid_near, 'head', (388, 372), .20),
]


def body():
    a, b = skirt(), torso()
    img = b.image()
    img.alpha_composite(a.image())
    return img


def render(name):
    draw = body if name == 'body' else dict((p[0], p[1]) for p in PARTS)[name]
    img = draw()
    img = img if isinstance(img, Image.Image) else img.image()
    if img.size != (W, H):
        pre = np.asarray(img).astype(np.float32)
        a = pre[..., 3:]/255
        img = Image.fromarray(np.dstack([pre[..., :3]*a, pre[..., 3]]).astype(np.uint8), 'RGBA').resize((W, H), Image.LANCZOS)
        q = np.asarray(img).astype(np.float32)
        img = Image.fromarray(np.dstack([np.clip(q[..., :3]*255/np.maximum(q[..., 3:], 1), 0, 255), q[..., 3]]).astype(np.uint8), 'RGBA')
    img.save(OUT / f'hero_{name}.png')
    return name


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    with ProcessPoolExecutor(4) as ex:
        for n in ex.map(render, only or [p[0] for p in PARTS]):
            print('ferdig:', n)
    still = Image.new('RGBA', (W, H))
    for p in PARTS:
        if p[0] != 'lids':
            still.alpha_composite(Image.open(OUT / f'hero_{p[0]}.png'))
    still.save(OUT / 'hero_still.png')
    (OUT / 'rig.json').write_text(json.dumps({
        'canvas': [W, H], 'ground_y': GROUND, 'center_x': 520, 'faces': 'right',
        'parts': [{'name': n, 'file': f'hero_{n}.png', 'parent': par, 'pivot': piv, 'z': z} for n, _, par, piv, z in PARTS],
    }, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
