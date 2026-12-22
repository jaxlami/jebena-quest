"""Den magiske jebenaen, en egen ting hun kan plukke opp.

    python3 art/ink/jebena.py     # jebena, skinnet, brettet med kopper og kaffen i dem
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ink import Sheet, along, oval, rgb, smooth  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'renders/hero'
HANDLE = (92, 232)


def jebena():
    s = Sheet((0, 0, 460, 520), 2, 91)
    # Hank bak kroppen
    loop = [(196, 128), (128, 122), (84, 170), (86, 250), (120, 312), (164, 338)]
    s.ink(loop, 34, 'ink', (0, 0))
    s.ink(loop, 22, 'clay', (0, 0), clip=True)
    s.ink([(186, 124), (130, 119), (88, 166), (86, 236)], 5, 'clay_hi', (.2, .5), opacity=.9)
    # Tut
    spout = smooth([(296, 300, 1), (338, 230), (376, 158), (398, 132, 1), (430, 150, 1), (412, 210), (378, 300), (340, 366, 1)], True)
    m = s.wash(spout, 'clay', 1., edge=.3)
    s.light([(330, 300), (396, 150), (416, 156), (356, 320)], 'clay_hi', .7, 6, m)
    s.ink([(296, 300), (338, 230), (376, 158), (398, 132), (430, 150), (412, 210), (378, 300), (344, 360)], 8, taper=(.1, .1))
    s.wash(oval(414, 141, 17, 8, .51), 'ink')
    # Kropp og hals i ett
    form = smooth([(196, 62, 1), (202, 130), (194, 186), (134, 240), (92, 324), (108, 414), (168, 476, 1), (292, 476, 1), (352, 414),
                   (368, 324), (326, 240), (264, 186), (256, 130), (262, 62, 1)], True)
    m = s.wash(form, 'clay', 1., var=.5, edge=.3)
    s.light(oval(292, 330, 54, 84, .25), 'clay_hi', .75, 20, m)
    s.light(oval(247, 120, 6, 52), 'clay_hi', .8, 5, m)
    s.light([(120, 420), (170, 466), (290, 466), (340, 420), (290, 446), (170, 446)], 'ochre', .45, 9, m)
    s.glaze([(90, 250), (150, 240), (130, 340), (170, 470), (90, 450)], 'ink', .7, 14, within=m)
    # Risset mønster som gløder i gull
    ring = smooth([(110, 284), (170, 304), (230, 310), (290, 304), (350, 284)], step=3)
    low = smooth([(96, 340), (166, 364), (230, 370), (294, 364), (364, 340)], step=3)
    for ln in (ring, low):
        s.ink(ln, 4, 'gold', (.05, .05), raw=True, clip=True)
    zig = []
    for i in range(19):
        a, b = along(ring, .03 + i/19*.95)[0], along(low, .03 + i/19*.95)[0]
        q = a + (b - a)*(.2 if i % 2 else .8)
        zig.append((q[0], q[1], 1))
    s.ink(zig, 3.6, 'gold_hi', (.05, .05), clip=True)
    for y in (142, 158):
        s.ink([(197, y - 3), (229, y + 3), (261, y - 3)], 3.4, 'gold', (.05, .05), clip=True)
    # Mandelformet øye: blikket fra kirkekunsten
    s.ink([(188, 424, 1), (230, 402), (272, 424, 1), (230, 443)], 3.4, 'gold', closed=True, clip=True)
    s.wash(oval(230, 423, 7, 8), 'gold_hi', clip=True)
    # Munning og propp av flettet strå
    s.wash(smooth([(206, 56, 1), (212, 30), (230, 20), (248, 30), (254, 56, 1)], True), 'ochre', 1.)
    s.inks([[(208, 48), (252, 40)], [(210, 38), (250, 30)], [(214, 54), (252, 50)]], 2, 'red')
    s.ink([(206, 58), (212, 30), (230, 19), (248, 30), (254, 58)], 5)
    lip = oval(229, 62, 36, 11)
    s.wash(lip, 'clay_hi', 1.2)
    s.ink(lip, 6, closed=True)
    s.ink([(196, 66), (202, 130), (194, 186), (134, 240), (92, 324), (108, 414), (168, 476), (292, 476), (352, 414), (368, 324), (326, 240),
           (264, 186), (256, 130), (262, 66)], 9, taper=(.05, .05), dry=.3)
    s.ink([(318, 262), (346, 320), (340, 380)], 6, '#cdb9a4', (.3, .5), opacity=.65, dry=1, clip=True)
    return s


CUPS = [(118, 78), (260, 70), (402, 78)]


def tray():
    """Rekebot: lavt trebrett med tre små kopper uten hank (sini)."""
    s = Sheet((0, 0, 520, 230), 2, 92)
    for x, w in ((66, 26), (428, 26)):
        leg = [(x, 170, 1), (x + w, 170, 1), (x + w - 4, 222, 1), (x + 4, 222, 1)]
        s.wash(smooth(leg, True), 'wood_lo')
        s.ink(leg, 6, closed=True)
    top = smooth([(14, 142), (60, 122, 1), (460, 122, 1), (506, 142), (496, 184, 1), (24, 184, 1)], True)
    m = s.wash(top, 'wood', var=.5)
    s.light([(60, 126), (460, 126), (490, 142), (30, 142)], 'gold_hi', .45, 5, m)
    s.tibeb([(26, 166), (260, 168), (494, 166)], 27, 17, simple=True)
    s.ink([(14, 142), (60, 122), (460, 122), (506, 142), (496, 184), (24, 184)], 7, closed=True)
    s.ink([(20, 150), (260, 152), (500, 150)], 3.4, taper=(.05, .05))
    for x, y in CUPS:
        form = smooth([(x - 44, y, 1), (x - 38, y + 36), (x - 20, y + 66, 1), (x + 20, y + 66, 1), (x + 38, y + 36), (x + 44, y, 1)], True)
        m = s.wash(form, 'cloth', .9)
        s.glaze([(x - 44, y), (x - 16, y), (x - 12, y + 66), (x - 30, y + 66)], 'cloth_blue', .7, 5, within=m)
        s.ink([(x - 40, y + 25), (x, y + 32), (x + 40, y + 25)], 5, 'red', (0, 0), clip=True)
        s.ink([(x - 38, y + 34), (x, y + 41), (x + 38, y + 34)], 2.6, 'gold', (0, 0), clip=True)
        s.ink([(x - 44, y), (x - 38, y + 36), (x - 20, y + 66), (x + 20, y + 66), (x + 38, y + 36), (x + 44, y)], 5.6, taper=(.05, .05))
        rim = oval(x, y, 44, 12)
        r = s.wash(rim, '#d9ceb6')
        s.glaze(oval(x, y + 5, 36, 6), 'ink_soft', .5, 3, within=r)
        s.ink(rim, 4.6, closed=True)
    return s


def coffee():
    """Kaffen i én kopp. Legges midt i åpningen når koppen er skjenket."""
    s = Sheet((0, 0, 84, 28), 2, 93)
    o = oval(42, 14, 35, 8)
    m = s.wash(o, '#3a1d12', 1.)
    s.light(oval(52, 12, 12, 2.6), 'ochre', .8, 2, m)
    s.ink(o, 2, '#1f1719', closed=True)
    return s


def halve(s):
    # Forhåndsmultiplisert alfa, så kantene ikke får glorie.
    q = np.dstack([s.rgb*s.a[..., None], s.a])
    q = (q[0::2, 0::2] + q[1::2, 0::2] + q[0::2, 1::2] + q[1::2, 1::2])/4
    q[..., :3] /= np.maximum(q[..., 3:], 1e-4)
    return Image.fromarray((np.clip(q, 0, 1)*255 + .5).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    img = halve(jebena())
    x0, y0, x1, y1 = img.getchannel('A').point(lambda v: 255*(v > 8)).getbbox()
    img = img.crop((x0, y0, x1, y1))
    img.save(OUT / 'jebena.png')
    # Skinnet ligger som et eget bilde bak, 120 px større på hver side.
    pad = 120
    a = np.pad(np.asarray(img.getchannel('A')).astype(np.float32)/255, pad)
    g = np.clip(gaussian_filter(a, 34)*.75 + gaussian_filter(a, 12)*.3, 0, 1)
    fade = np.minimum(np.minimum.outer(np.minimum(np.arange(a.shape[0]), np.arange(a.shape[0])[::-1]), np.full(a.shape[1], 1e9)),
                      np.minimum(np.arange(a.shape[1]), np.arange(a.shape[1])[::-1])[None])
    g *= np.clip(fade/50, 0, 1)
    col = np.ones(a.shape + (3,), np.float32)*rgb('gold_hi')
    Image.fromarray((np.dstack([col, g*.8])*255).astype(np.uint8), 'RGBA').save(OUT / 'jebena_glow.png')
    (OUT / 'jebena.json').write_text(json.dumps({
        'size': img.size, 'handle': [HANDLE[0]-x0, HANDLE[1]-y0], 'spout': [414-x0, 141-y0], 'glow_padding': pad,
        'height_units': 3.2, 'note': 'height_units er et forslag, målt når hun er stor (13 enheter)',
    }, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    t = halve(tray())
    x0, y0, x1, y1 = t.getchannel('A').point(lambda v: 255*(v > 8)).getbbox()
    t.crop((x0, y0, x1, y1)).save(OUT / 'tray.png')
    halve(coffee()).save(OUT / 'coffee.png')
    k = 4.2/(x1 - x0)
    (OUT / 'tray.json').write_text(json.dumps({
        'size': [x1-x0, y1-y0], 'units': [4.2, round((y1-y0)*k, 3)], 'units_per_pixel': round(k, 6), 'cups': [[x-x0, y-y0] for x, y in CUPS], 'coffee_size': [84, 28],
        'note': 'cups er midten av åpningen i hver kopp, i piksler fra øverst til venstre. coffee.png legges med midten der.',
    }, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
