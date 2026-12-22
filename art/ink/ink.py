"""Tusj og pigment med kode.

Et lite malerverktøy: former fylles med pigmentvask som samler seg i kantene,
og streker tegnes med trykk, avsmalning og tørr pensel. Ingen bildefiler og
ingen AI-bilder brukes. Krever numpy, scipy, Pillow og skia-python.
"""
import math
import random

import numpy as np
import skia
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

C = {
    'ink': '#1f1719', 'ink_soft': '#4a3a36', 'hair': '#2b2226', 'hair_hi': '#7a5f58',
    'skin': '#a9683f', 'skin_hi': '#d39a63', 'skin_lo': '#8a4a30', 'rose': '#b4452f', 'lip': '#8c3a30',
    'cloth': '#f6eedb', 'cloth_lo': '#b9b7a8', 'cloth_blue': '#93a3a6',
    'red': '#a32a22', 'red_lo': '#6d1a1c', 'gold': '#d99a2b', 'gold_hi': '#f3cf74', 'ochre': '#c98836',
    'green': '#2f6a55', 'green_lo': '#1d4439', 'blue': '#2b4f78', 'clay': '#2a2427', 'clay_hi': '#6a5148',
    'eye': '#fbf3df', 'wood': '#a5653a', 'wood_lo': '#6b3b24',
}


def rgb(c):
    c = C.get(c, c).lstrip('#')
    return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def smooth(points, closed=False, step=5):
    """Myk kurve gjennom punktene. Et punkt (x, y, 1) er et skarpt hjørne."""
    pts = [(p[0], p[1]) for p in points]
    corner = [len(p) > 2 and bool(p[2]) for p in points]
    n, out = len(pts), []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        a, b = np.array(pts[i], float), np.array(pts[j], float)
        prev = np.array(pts[i - 1], float) if (closed or i) else a
        nxt = np.array(pts[(j + 1) % n], float) if (closed or j + 1 < n) else b
        d = max(np.linalg.norm(b - a), 1e-6)

        def tangent(p, q, at):
            v = q - p
            length = np.linalg.norm(v)
            near = min(np.linalg.norm(at - p) or d, np.linalg.norm(q - at) or d, d)
            return v / length * (near * .5 + d * .5) if length > 1e-6 else (b - a)
        ta = (b - a) if corner[i] or (not closed and i == 0) else tangent(prev, b, a)
        tb = (b - a) if corner[j] or (not closed and j == n - 1) else tangent(a, nxt, b)
        m = max(2, int(d / step))
        for k in range(m):
            t = k / m
            h = (2*t**3 - 3*t*t + 1, t**3 - 2*t*t + t, -2*t**3 + 3*t*t, t**3 - t*t)
            out.append(tuple(h[0]*a + h[1]*ta + h[2]*b + h[3]*tb))
    if not closed:
        out.append(pts[-1])
    return out


def oval(cx, cy, rx, ry, rot=0, n=40):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx*math.cos(t)*c - ry*math.sin(t)*s, cy + rx*math.cos(t)*s + ry*math.sin(t)*c)
            for t in (i*math.tau/n for i in range(n))]


def along(line, t):
    """Punkt og normal ved andelen t av en ferdig kurve."""
    p = np.asarray(line, float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    d = t * seg[-1]
    i = int(np.clip(np.searchsorted(seg, d, 'right') - 1, 0, len(p) - 2))
    f = (d - seg[i]) / max(seg[i+1] - seg[i], 1e-6)
    v = p[i+1] - p[i]
    v = v / max(np.hypot(*v), 1e-6)
    return p[i] + (p[i+1] - p[i]) * f, np.array([-v[1], v[0]])


def field(shape, cell, seed, octaves=3):
    """Myk støy fra 0 til 1."""
    r = np.random.default_rng(seed)
    out, amp, total = np.zeros(shape, np.float32), 1., 0.
    for _ in range(octaves):
        gh, gw = max(2, int(shape[0]/cell) + 3), max(2, int(shape[1]/cell) + 3)
        g = Image.fromarray(r.random((gh, gw), np.float32))
        out += amp * np.asarray(g.resize((shape[1], shape[0]), Image.BICUBIC))
        total += amp
        amp *= .5
        cell = max(1.5, cell / 2.1)
    out /= total
    return np.clip((out - .5) * 1.7 + .5, 0, 1)


class Sheet:
    """Et gjennomsiktig ark. box er (x0, y0, x1, y1) i tegningens egne mål."""

    def __init__(self, box, scale=2, seed=1):
        self.box, self.s = box, scale
        self.w, self.h = round((box[2]-box[0])*scale), round((box[3]-box[1])*scale)
        self.rgb = np.zeros((self.h, self.w, 3), np.float32)
        self.a = np.zeros((self.h, self.w), np.float32)
        self.rng = random.Random(seed)
        shape = (self.h, self.w)
        self.low = field(shape, 90*scale, seed + 11)
        self.mid = field(shape, 16*scale, seed + 12)
        self.paper = field(shape, 2.2*scale, seed + 13, 2)

    # --- masker
    def _surface(self, draw):
        arr = np.zeros((self.h, self.w, 4), np.uint8)
        with skia.Surface(arr) as cv:
            cv.scale(self.s, self.s)
            cv.translate(-self.box[0], -self.box[1])
            draw(cv)
        return arr[..., 3].astype(np.float32) / 255

    @staticmethod
    def _path(pts):
        b = skia.PathBuilder() if hasattr(skia, 'PathBuilder') else skia.Path()
        b.addPolygon([skia.Point(float(x), float(y)) for x, y in pts], True)
        return b.detach() if hasattr(b, 'detach') else b

    def mask(self, *shapes):
        paint = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        return self._surface(lambda cv: [cv.drawPath(self._path(p), paint) for p in shapes])

    def _over(self, color, alpha):
        out = alpha + self.a * (1 - alpha)
        k = np.where(out > 1e-5, alpha / np.maximum(out, 1e-5), 0)[..., None]
        self.rgb += (color - self.rgb) * k
        self.a = out

    def _pigment(self, color, density):
        return np.clip(rgb(color), .02, .995) ** density[..., None]

    # --- maling
    def wash(self, pts, color, density=1., var=.35, edge=.5, grain=.18, opacity=1., clip=False):
        """Fyll en form med pigment som samler seg i kantene."""
        m = pts if isinstance(pts, np.ndarray) and pts.shape == self.a.shape else self.mask(pts)
        rim = np.clip((1 - gaussian_filter(m, 5*self.s)) * 1.8, 0, 1) * m
        d = density * (1 + var*(self.low - .5)*1.6 + var*.5*(self.mid - .5) + grain*(self.paper - .5) + edge*rim**2)
        a = m * opacity * (self.a if clip else 1)
        self._over(self._pigment(color, d), a)
        return m

    def glaze(self, pts, color, opacity=.5, soft=6, wobble=5, density=1., within=None):
        """Gjennomsiktig lag oppå det som alt er malt. Endrer ikke omrisset."""
        m = pts if isinstance(pts, np.ndarray) and pts.shape == self.a.shape else self.mask(pts)
        if wobble:
            y, x = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            k = wobble * self.s * 2
            m = map_coordinates(m, [y + (self.mid-.5)*k, x + (self.low-.5)*k], order=1, mode='nearest')
        if soft:
            m = gaussian_filter(m, soft*self.s)
        if within is not None:
            m = m * within
        d = density * (1 + .5*(self.mid - .5) + .3*(self.paper - .5))
        a = (m*opacity)[..., None]
        self.rgb *= 1 - a + a*self._pigment(color, d)

    def light(self, pts, color, opacity=.5, soft=6, within=None):
        m = self.mask(pts)
        if soft:
            m = gaussian_filter(m, soft*self.s)
        if within is not None:
            m = m * within
        a = (m*opacity*(.75 + .5*(self.mid-.5)))[..., None]
        self.rgb += (rgb(color) - self.rgb) * a

    def ink(self, pts, width=5, color='ink', taper=(.25, .25), dry=0., closed=False, opacity=1., raw=False,
            clip=False, rough=1.):
        """Penselstrek med trykk. taper er hvor stor del av hver ende som smalner av."""
        self.inks([pts], width, color, taper, dry, closed, opacity, raw, clip, rough)

    def inks(self, lines, width=5, color='ink', taper=(.25, .25), dry=0., closed=False, opacity=1., raw=False,
             clip=False, rough=1.):
        r = self.rng
        jobs = [(ln if raw else smooth(ln, closed, 3)) for ln in lines]

        def draw(cv):
            p = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE, Style=skia.Paint.kStroke_Style,
                           StrokeCap=skia.Paint.kRound_Cap)
            for line in jobs:
                q = np.asarray(line + line[:1] if closed else line, float)
                if len(q) < 2:
                    continue
                n = len(q) - 1
                f1, f2, f3 = (r.random()*9 for _ in range(3))
                length = float(np.hypot(*np.diff(q, axis=0).T).sum())
                for i in range(n):
                    t = (i + .5) / n
                    w = 1.
                    if not closed:
                        if taper[0]:
                            w *= min(1, .12 + .88*(t/taper[0])**.7) if t < taper[0] else 1
                        if taper[1]:
                            w *= min(1, .06 + .94*((1-t)/taper[1])**.8) if 1-t < taper[1] else 1
                    s = t*length
                    w *= 1 + .16*math.sin(s/41 + f1) + .09*math.sin(s/13 + f2) + .04*math.sin(s/4.3 + f3)
                    p.setStrokeWidth(max(.35, width*w))
                    cv.drawLine(*map(float, q[i]), *map(float, q[i+1]), p)
                if dry:
                    e = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, BlendMode=skia.BlendMode.kClear)
                    for _ in range(int(3 + dry*width*1.6)):
                        off = r.uniform(-.5, .5)*width
                        t0 = r.uniform(.35, .95) if r.random() < .7 else r.uniform(0, .3)
                        i0, i1 = int(t0*n), int(min(1, t0 + r.uniform(.08, .4)*dry)*n)
                        e.setStrokeWidth(r.uniform(.3, 1.1))
                        for i in range(i0, i1):
                            v = q[i+1] - q[i]
                            v = np.array([-v[1], v[0]]) / max(np.hypot(*v), 1e-6) * off
                            cv.drawLine(*map(float, q[i]+v), *map(float, q[i+1]+v), e)
        m = self._surface(draw)
        # Litt blekk trekker ut i papiret.
        soft = gaussian_filter(m, .35*self.s)
        m = np.clip((soft + (self.paper - .5)*.30*rough - .5)*3.2 + .5, 0, 1)
        d = 1 + .28*(self.low - .5) - .25*(self.mid - .5)
        self._over(self._pigment(color, d), m*opacity*(self.a if clip else 1))

    def dots(self, pts, r, color, opacity=1., clip=False):
        m = self.mask(*[oval(x, y, r*self.rng.uniform(.8, 1.2), r*self.rng.uniform(.8, 1.2), n=14) for x, y in pts])
        self._over(rgb(color)*np.ones_like(self.rgb), m*opacity*(self.a if clip else 1))

    def tibeb(self, line, width, repeat, clip=True, colors=('red', 'gold', 'green'), raw=False, simple=False):
        """Vevd bord langs en kurve: striper, ruter og trappetrinn."""
        ln = line if raw else smooth(line, step=4)
        red, gold, green = colors

        def strip(v0, v1, t0=0., t1=1.):
            n = max(3, int(50*(t1-t0)))
            up, dn = [], []
            for i in range(n+1):
                p, nn = along(ln, t0 + (t1-t0)*i/n)
                up.append(tuple(p + nn*v0*width))
                dn.append(tuple(p + nn*v1*width))
            return up + dn[::-1]

        def poly(t, shape):
            p, nn = along(ln, t)
            tt = np.array([nn[1], -nn[0]])
            return [tuple(p + tt*u*width + nn*v*width) for u, v in shape]

        def put(shapes, col, density=1., op=1.):
            m = self.mask(*shapes)
            m = np.clip(m*1.2 - (self.paper < .22)*.25, 0, 1)
            d = density*(1 + .5*(self.mid-.5) + .25*(self.paper-.5))
            self._over(self._pigment(col, d), m*op*(self.a if clip else 1))
        put([strip(-.5, .5)], red)
        ts = [(i+.5)/repeat for i in range(repeat)]
        dia = lambda r, k=1.: [(0, -r), (r*k, 0), (0, r), (-r*k, 0)]
        put([poly(t, dia(.31, .8)) for t in ts], gold)
        put([poly(t, dia(.21, .8)) for t in ts], green)
        put([poly(t, dia(.10, .8)) for t in ts], 'cloth')
        if not simple:
            mids = [i/repeat for i in range(1, repeat)]
            put([poly(t, [(-.035, -.2), (.035, -.2), (.035, .2), (-.035, .2)]) for t in mids]
                + [poly(t, [(-.11, -.035), (.11, -.035), (.11, .035), (-.11, .035)]) for t in mids], gold)
            put([poly(t, [(-.09, s*.34), (.09, s*.34), (0, s*.2)]) for t in mids for s in (-1, 1)], 'cloth', op=.85)
        for a, b, col in ((-.5, -.42, green), (-.42, -.36, gold), (.36, .42, gold), (.42, .5, green)):
            put([strip(a, b)], col)
        # Tynne vevtråder
        thread = [[tuple(along(ln, t)[0] + along(ln, t)[1]*s*width*.5) for s in (-1, 1)]
                  for t in np.linspace(0, 1, repeat*7)]
        self.inks(thread, .5, 'ink', (0, 0), opacity=.18, raw=True, clip=clip)

    def image(self):
        a = np.clip(self.a, 0, 1)
        out = np.dstack([np.clip(self.rgb, 0, 1), a])
        return Image.fromarray((out*255 + .5).astype(np.uint8), 'RGBA')
