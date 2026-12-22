"""Pensler for rommene i Jebena Quest: tusjstrek og pigmentvask, laget med kode.

Alt tegnes i spillenheter (1 enhet = 10 cm) med y oppover, akkurat som i spillet.
Krever numpy og opencv-python-headless. Se README.md for farger og lagregler.
"""
import cv2
import numpy as np

# Samme farger som figurene (ordlisten C i art/ink/ink.py), pluss det rommene trenger.
INK = "#1f1719"
SOFT = "#4a3a36"      # tynnere tusj til det som ligger langt bak
PAPER = "#f6eedb"
CREAM = "#efdcb2"
OCHRE = "#e2b567"
GOLD = "#d99a2b"
GOLD_HI = "#f3cf74"
SIENNA = "#c98836"
WOOD = "#a5653a"
WOOD_LO = "#6b3b24"
RED = "#a32a22"
RED_LO = "#6d1a1c"
CLAY = "#2a2427"      # svart leire: jebena og mitad
CLAY_HI = "#6a5148"
GREEN = "#2f6a55"
GREEN_LO = "#1d4439"
SAGE = "#7d9a7c"
BLUE = "#2b4f78"
NIGHT = "#1c3150"
SHADE = "#93a3a6"     # blågrå skygge på hvitt
SNOW = "#dfe8ec"


def rgb(c):
    if isinstance(c, str):
        return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    return np.asarray(c, np.float32)


def mix(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


# ---------- Former: alle gir en liste med punkter ----------

def spline(points, closed=False, n=14):
    """Myk kurve gjennom punktene (Catmull-Rom)."""
    p = np.asarray(points, np.float32)
    q = np.vstack([p[-1:], p, p[:2]]) if closed else np.vstack([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    t = np.linspace(0, 1, n, endpoint=False, dtype=np.float32)[:, None]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + ([] if closed else [p[-1:]]))


def rect(x, y, w, h):
    return np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], np.float32)


def ellipse(cx, cy, rx, ry=None, a0=0, a1=360, n=72):
    a = np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))
    return np.stack([cx + rx * np.cos(a), cy + (ry or rx) * np.sin(a)], 1).astype(np.float32)


def close(p):
    p = np.asarray(p, np.float32)
    return np.vstack([p, p[:1]])


def lathe(cx, y0, profile, n=10):
    """Dreid form (krukke, kopp, jebena). profile = [(radius, høyde), ...] nedenfra."""
    side = spline(profile, n=n)
    r, y = side[:, 0], side[:, 1] + y0
    return np.vstack([np.stack([cx + r, y], 1), np.stack([cx - r, y], 1)[::-1]]).astype(np.float32)


class Canvas:
    """Et gjennomsiktig ark. x0, y0 er nederste venstre hjørne i enheter."""

    def __init__(self, w, h, ppu, x0=0, y0=0, seed=1, line=.09, size=None):
        self.W, self.H = size or (int(round(w * ppu)), int(round(h * ppu)))
        self.w, self.h, self.ppu, self.x0, self.y0, self.line = w, h, ppu, x0, y0, line
        self.sx, self.sy = self.W / w, self.H / h
        self.rgb = np.zeros((self.H, self.W, 3), np.float32)
        self.a = np.zeros((self.H, self.W), np.float32)
        self.rng = np.random.default_rng(seed)

    def px(self, pts):
        p = np.asarray(pts, np.float32)
        return np.stack([(p[:, 0] - self.x0) * self.sx, (self.y0 + self.h - p[:, 1]) * self.sy], 1)

    # ---------- Støy ----------
    def noise(self, h, w, cell, octaves=3):
        """Myk støy 0..1. cell er flekkstørrelsen i piksler."""
        out, amp, tot = np.zeros((h, w), np.float32), 1., 0.
        for _ in range(octaves):
            gh, gw = int(h / cell) + 4, int(w / cell) + 4
            g = self.rng.random((gh, gw), np.float32)
            fx, fy = self.rng.random(2)
            m = np.float32([[1 / cell, 0, 1 + fx], [0, 1 / cell, 1 + fy]])
            out += amp * cv2.warpAffine(g, m, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT)
            tot += amp; amp *= .5; cell = max(cell / 2.1, 1.5)
        return np.clip((out / tot - .5) * 1.5 + .5, 0, 1)

    def _box(self, p, pad):
        x0, y0 = np.floor(p.min(0) - pad).astype(int); x1, y1 = np.ceil(p.max(0) + pad).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.W), min(y1, self.H)
        return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None

    def _mask(self, polys, box, soft=0):
        x0, y0, x1, y1 = box
        m = np.zeros(((y1 - y0) * 2, (x1 - x0) * 2), np.uint8)
        cv2.fillPoly(m, [np.round((p - (x0, y0)) * 32).astype(np.int32) for p in polys], 255, shift=4)
        m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        return cv2.GaussianBlur(m, (0, 0), soft) if soft > .3 else m

    def wobble(self, p, amp, cell=40):
        """Gjør en kant ujevn, som om den var malt for hånd. p er i piksler."""
        q = close(p); d = np.hypot(*np.diff(q, axis=0).T); L = np.concatenate([[0], np.cumsum(d)])
        n = max(8, int(L[-1] / 5)); s = np.linspace(0, L[-1], n, endpoint=False)
        r = np.stack([np.interp(s, L, q[:, 0]), np.interp(s, L, q[:, 1])], 1)
        k = max(4, int(L[-1] / cell)); t = np.linspace(0, k, n, endpoint=False)
        for a in (0, 1):
            g = self.rng.normal(0, 1, k); g = np.append(g, g[0])
            r[:, a] += amp * np.interp(t, np.arange(k + 1), g)
        return r.astype(np.float32)

    def put(self, box, m, col):
        """Legg farge over det som er der fra før."""
        x0, y0, x1, y1 = box; s = np.s_[y0:y1, x0:x1]
        a0 = self.a[s]; a = m + a0 * (1 - m); k = m[..., None]
        self.rgb[s] = np.where(a[..., None] > 1e-4, (col * k + self.rgb[s] * (a0 * (1 - m))[..., None]) / np.maximum(a, 1e-4)[..., None], self.rgb[s])
        self.a[s] = a

    # ---------- Penslene ----------
    def wash(self, pts, color, to=None, dir=(0, -1), alpha=1., mottle=.45, edge=.35, soft=0, wob=.03, cell=2.2, glaze=False, tide=.18):
        """Pigmentvask. to = farge i enden av retningen dir. glaze = gjennomsiktig lag oppå det som er malt."""
        polys = pts if isinstance(pts, list) else [pts]
        ps = [self.wobble(self.px(p), wob * self.ppu) if wob else self.px(p) for p in polys]
        soft_px = soft * self.ppu
        box = self._box(np.vstack(ps), 3 + soft_px * 3)
        if not box: return
        x0, y0, x1, y1 = box; h, w = y1 - y0, x1 - x0
        m = self._mask(ps, box, soft_px)
        n = self.noise(h, w, max(cell * self.ppu, 6), 4)
        dens = 1 + mottle * (n - .5) * 2
        if tide:  # tynne tørkelinjer der vannet har stått
            dens += tide * np.exp(-np.abs(n - .57) / .012) + tide * .7 * np.exp(-np.abs(n - .4) / .01)
        if edge and not soft:
            d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 3)
            dens += edge * np.exp(-d / max(1.2, .09 * self.ppu))
        base = rgb(color)
        if to is not None:
            v = np.array([dir[0], -dir[1]], np.float32)
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            t = xx * v[0] + yy * v[1]; c = np.vstack(ps) @ v
            t = np.clip((t - c.min()) / max(c.max() - c.min(), 1) + (n - .5) * .22, 0, 1)[..., None]
            base = base * (1 - t) + rgb(to) * t
        col = np.power(np.clip(base, .012, .985), np.maximum(dens, .25)[..., None])
        if glaze:
            s = np.s_[y0:y1, x0:x1]; k = (m * alpha)[..., None]
            self.rgb[s] *= 1 - k + col * k
        else:
            self.put(box, m * alpha, col)

    def ink(self, pts, width=None, color=INK, taper=(.35, .2), dry=.25, wob=.5, alpha=.95, smooth=False):
        """Ett tusjstrøk. width i enheter, taper = hvor smal starten og slutten er, dry = tørre striper."""
        width = (self.line if width is None else width) * self.ppu
        p = self.px(spline(pts) if smooth else pts)
        d = np.hypot(*np.diff(p, axis=0).T); L = np.concatenate([[0], np.cumsum(d)])
        if L[-1] < 1: return
        n = max(4, int(L[-1] / max(2.5, width * .45))); s = np.linspace(0, L[-1], n)
        q = np.stack([np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1])], 1)
        k = max(3, int(L[-1] / (width * 7 + 12)) + 2); kt = np.linspace(0, k - 1, n)
        low = lambda: np.interp(kt, np.arange(k), self.rng.normal(0, 1, k))
        tan = np.gradient(q, axis=0); tan /= np.maximum(np.hypot(*tan.T), 1e-4)[:, None]
        nor = np.stack([-tan[:, 1], tan[:, 0]], 1)
        q = q + nor * (low() * width * .16 * wob)[:, None]
        t = np.linspace(0, 1, n); run = min(.3, width * 5 / L[-1])
        prof = np.clip(taper[0] + (1 - taper[0]) * t / run, 0, 1) * np.clip(taper[1] + (1 - taper[1]) * (1 - t) / run, 0, 1)
        half = np.maximum(width / 2 * prof * (1 + .22 * low()), .45)
        e = lambda: 1 + self.rng.normal(0, .07, n)
        l, r = q + nor * (half * e())[:, None], q - nor * (half * e())[:, None]
        box = self._box(q, width + 3)
        if not box: return
        x0, y0, x1, y1 = box
        m = np.zeros(((y1 - y0) * 2, (x1 - x0) * 2), np.uint8)
        fx = lambda a: np.round((a - (x0, y0)) * 32).astype(np.int32)
        quads = np.stack([fx(l[:-1]), fx(l[1:]), fx(r[1:]), fx(r[:-1])], 1)
        for a in quads: cv2.fillConvexPoly(m, a, 255, shift=4)
        for c, h in zip(fx(q), half): cv2.circle(m, tuple(int(v) for v in c), int(h * 30), 255, -1, shift=4)
        if dry and width > 3.5:  # hår i penselen som slipper
            for _ in range(int(3 + dry * 14)):
                i = int(self.rng.beta(2.2, 1.2) * (n - 3)); j = min(n, i + 3 + int(self.rng.random() * n * .22))
                off = self.rng.uniform(-.85, .85)
                g = fx(q[i:j] + nor[i:j] * (half[i:j] * off)[:, None])
                cv2.polylines(m, [g], False, int(255 * (1 - min(1, dry * 2.2))), max(1, int(width * .09)), shift=4)
        m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        self.put(box, m * alpha, rgb(color))

    def outline(self, pts, width=None, corners=False, **k):
        """Omriss. corners = ett strøk per side, slik at hjørnene får penselstart og -slutt."""
        p = close(pts)
        if corners:
            for a, b in zip(p[:-1], p[1:]): self.ink([a, b], width, **k)
        else:
            i = self.rng.integers(len(p) - 1); q = np.vstack([p[i:-1], p[:i + 1], p[i + 1:i + 2]])
            self.ink(q, width, **{"taper": (.6, .5), **k})

    def shape(self, pts, color, width=None, corners=False, ink=INK, **k):
        self.wash(pts, color, **k); self.outline(pts, width, corners, color=ink)

    def glow(self, cx, cy, r, color, alpha=.5, ry=None):
        """Mykt lys som blander seg inn i det som er malt."""
        c = self.px([(cx, cy)])[0]; R, Q = r * self.sx, (ry or r) * self.sy
        box = self._box(np.array([c - (R, Q), c + (R, Q)]), 0)
        if not box: return
        x0, y0, x1, y1 = box; yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        t = np.clip(1 - np.hypot((xx - c[0]) / R, (yy - c[1]) / Q), 0, 1); k = (t * t * (3 - 2 * t) * alpha)[..., None]
        s = np.s_[y0:y1, x0:x1]; self.rgb[s] = 1 - (1 - self.rgb[s]) * (1 - rgb(color) * k)

    def erase(self, pts, alpha=0., wob=.0):
        p = self.px(pts); p = self.wobble(p, wob * self.ppu) if wob else p
        box = self._box(p, 2)
        x0, y0, x1, y1 = box; m = self._mask([p], box); self.a[y0:y1, x0:x1] *= 1 - m * (1 - alpha)

    def haze(self, color, t):
        """Demp fargene mot en annen farge, for ting som står langt bak."""
        self.rgb += (rgb(color) - self.rgb) * t

    def clipped(self, draw):
        """Tegn uten å gå utenfor det som er malt fra før."""
        a = self.a.copy(); draw(); self.a = np.minimum(self.a, a)

    def image(self):
        """Ferdig bilde i BGRA, med fargen dratt litt ut under kanten så den ikke får lys rand."""
        solid = (self.a > .02).astype(np.uint8); c = self.rgb
        if solid.min() == 0:
            k = np.ones((5, 5), np.uint8); w = cv2.blur(solid.astype(np.float32), (7, 7)); b = cv2.blur(c * solid[..., None], (7, 7)) / np.maximum(w, 1e-3)[..., None]
            c = np.where(solid[..., None] > 0, c, b * cv2.dilate(solid, k)[..., None])
        out = np.dstack([c[..., ::-1], self.a])
        return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)

    def save(self, path):
        cv2.imwrite(str(path), self.image(), [cv2.IMWRITE_PNG_COMPRESSION, 7])
