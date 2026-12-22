"""Lager musikken og lydene (godot/sound) med ren matematikk: krar, kebero, klapp, vind og skjære.

    python3 godot/tools/build_sound.py      (krever numpy og ffmpeg)

Hver sang lages to ganger: en for når hun er stor og en lys og lett for når hun er liten.
Spillet spiller begge samtidig og toner mellom dem. Tonene er de samme som i game/music.js.
"""
import subprocess
import sys
import wave
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "sound"
RATE = 44100
EIGHTH = 1 / 2.15 / 2      # samme takt som dansen i hero.gd
rng = np.random.default_rng(7)

SCALES = {"tizita": [0, 2, 4, 7, 9], "bati": [0, 3, 5, 7, 10], "ambassel": [0, 1, 5, 7, 8], "anchihoye": [0, 1, 5, 6, 9]}
# Trinn i skalaen, seks åttendedeler i takten. Punktum er pause.
SONGS = {
    "kitchen": ("tizita", 50, .30, False, ["0.12.34.32..3.21.20.....", "5.43.45.65..4.32.12..1..", "0.12.34.56..5.43.24.....", "4.32.13.21..2.10.10....."]),
    "living_room": ("bati", 48, .29, True, ["4.34..5.43..3.23.42.....", "0.23.45.4...3.42.12..0..", "7.65.46.54..5.43.23.....", "4.32..3.21..2.10.10....."]),
    "hallway": ("ambassel", 47, .34, False, ["0..2..3.2...1..2..0.....", "3..4..5.4...3..2..3.....", "5..43.4..3..2.1.2.0.....", "0..1..2.....3.2.1.0....."]),
    "veranda": ("anchihoye", 48, .36, False, ["0.....2..3..4.....3.....", "5..4..3.....2..1..0.....", "3..4..5..7..6.....5.....", "4..3..2.....1.....0....."]),
}
PARTY = ("tizita", 50, ["5.55.65.43..3.33.43.21..", "0.12.34.54..5.65.45.....", "7.77.65.65..5.55.43.45..", "4.34.23.12..0.12.10....."])
DANCE = ["5.45.65.45.33.23.43.23.4", "7.67.56.54.55.43.24.32.0"]

secs = lambda s: int(s * RATE)
hz = lambda midi: 440 * 2 ** ((midi - 69) / 12)
strings = {}


def string(midi, length=1.6):
    """En streng som er knipset (Karplus-Strong)."""
    if midi not in strings:
        n, turns = max(2, round(RATE / hz(midi))), []
        ring, low = rng.uniform(-1, 1, n), 0.0
        for i in range(n):
            low = low * .45 + ring[i] * .55
            ring[i] = low
        ring -= ring.mean()
        for _ in range(secs(length) // n + 1):
            turns.append(ring)
            ring = (ring + np.roll(ring, -1)) * .4978
        d = np.concatenate(turns)[:secs(length)]
        d *= np.minimum(1, (len(d) - np.arange(len(d))) / 6000)
        # Skinnkassen på kraren gir en dump klang helt i starten
        t = np.arange(len(d)) / RATE
        strings[midi] = d / abs(d).max() + .16 * np.sin(2 * np.pi * 118 * t) * np.exp(-t * 26)
    return strings[midi]


def band(x, freq, q=1.2):
    """Båndpassfilter gjort i frekvensrommet."""
    f = np.fft.rfftfreq(len(x), 1 / RATE)
    r = np.maximum(f, 1) / freq
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (q * (r - 1 / r)) ** 2), len(x))


def hiss(freq, length, q=1.2):
    n = secs(length)
    return band(rng.uniform(-1, 1, n), freq, q) * np.exp(-np.arange(n) / n * 7) * 1.6


def drum(deep):
    n = secs(.35 if deep else .15)
    t = np.arange(n) / RATE
    a, b = (128, 56) if deep else (250, 165)
    d = np.sin(np.cumsum(2 * np.pi * a * (b / a) ** np.minimum(t / .11, 1)) / RATE) * np.exp(-t * (20 if deep else 48))
    if not deep:
        h = hiss(1900, .05)
        d[:len(h)] += h * .5
    return d


def clap():
    d = np.zeros(secs(.11))
    for s in (0, .011, .023):
        h = hiss(1350, .07)
        d[secs(s):secs(s) + len(h)] += h
    return d


def voice(midi, length):
    t = np.arange(secs(length)) / RATE
    d = sum(((t * hz(midi) * 2 ** (c / 1200)) % 1) * 2 - 1 for c in (-7, 5))
    return band(d, 760, 1.1) * np.minimum(1, t / .25) * (1 - t / length)


class Tape:
    def __init__(self, length):
        self.d = np.zeros((secs(length), 2))

    def add(self, at, sound, vol, pan=0.0):
        """Det som henger over slutten, legges i starten, så sangen går i ring uten skjøt."""
        i = (secs(at) + np.arange(len(sound))) % len(self.d)
        self.d[i, 0] += sound * vol * (1 - max(0, pan))
        self.d[i, 1] += sound * vol * (1 + min(0, pan))

    def room(self, wet=.24, back=.34, time=.31):
        dry, d = self.d.copy(), self.d
        for k in range(1, 5):
            d = d + np.roll(dry, secs(time) * k, axis=0)[:, ::(-1) ** k] * wet * back ** (k - 1)
        self.d = d
        return self


def song(scale, root, pace, beat, lines, small=False, full=False):
    steps = len(lines) * 24
    tape, S = Tape(steps * pace), SCALES[scale]
    note = lambda n: root + 12 + S[n % 5] + 12 * (n // 5) + (12 if small else 0)
    for i in range(steps):
        at, bar, c = i * pace, i % 6, lines[i // 24][i % 24]
        swing = at + (pace * .06 if bar % 3 == 1 else 0)
        if c != ".":
            vol = (.5 if bar == 0 else .38) * (.75 if small else 1) * rng.uniform(.88, 1.08)
            tape.add(swing, string(note(int(c))), vol, .18)
            if full and bar == 0:
                tape.add(swing + .02, string(note(int(c)) + 12), .16, -.3)
            if small and bar == 0:
                tape.add(swing + pace * .5, string(note(int(c)) + 12), .12, -.4)
        if bar == 0 and not small:
            tape.add(at, string(root + (7 if (i // 6) % 2 else 0)), .42, -.2)
        if full:
            if bar in (0, 3):
                tape.add(at, drum(True), .75)
                tape.add(at, clap(), .2, .3)
            if bar in (2, 4, 5):
                tape.add(at, drum(False), .16 if bar == 4 else .34, -.15)
            if i % 12 == 0:
                for n in (0, 2, 4):
                    tape.add(at, voice(root + 12 + S[n], pace * 11), .045, (n - 2) * .2)
        elif beat and not small:
            if bar == 0:
                tape.add(at, drum(True), .26)
            if bar == 5:
                tape.add(at, drum(False), .07)
    return tape.room().d


def save(name, d, vol=.8, loop=False):
    d = np.asarray(d)
    if d.ndim == 1:
        d = d[:, None]
    if not loop:
        fade = min(400, len(d))
        d = d.copy()
        d[-fade:] *= np.linspace(1, 0, fade)[:, None]
    d = np.tanh(d / np.percentile(abs(d), 99.9) * .9) * vol
    tmp = OUT / f"{name}.wav"
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(d.shape[1]); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes((np.clip(d, -1, 1) * 32767).astype("<i2").tobytes())
    if len(d) > RATE * 4:   # lange lyder pakkes, korte må starte med en gang
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "3", tmp.with_suffix(".ogg")], check=True)
        tmp.unlink()


OUT.mkdir(exist_ok=True)
for name, (scale, root, pace, beat, lines) in SONGS.items():
    save(f"song_{name}", song(scale, root, pace, beat, lines), .6, True)
    save(f"song_{name}_small", song(scale, root, pace, beat, lines, small=True), .45, True)
save("song_party", song(*PARTY[:2], EIGHTH, True, PARTY[2], full=True), .8, True)
save("dance", song("tizita", 50, EIGHTH, True, DANCE, full=True)[:secs(5.5)], .8)
for midi in (48, 60, 72, 84):
    save(f"string_{midi}", string(midi), .8)
save("foot_big", hiss(320, .07), .5)
save("foot_small", hiss(1500, .04), .25)
save("land", drum(True) * .8 + np.pad(hiss(260, .12), (0, secs(.35) - secs(.12))), .6)
save("whoosh", hiss(520, .8, .8), .7)
save("splash", np.concatenate([hiss(900, .1, .7), hiss(1800, .45, .6)]), .6)
save("crackle", hiss(2100, .04, 3), .5)
n = secs(6)
w = band(rng.uniform(-1, 1, n), 480, 1.6)
gust = 1 + .35 * np.sin(2 * np.pi * np.arange(n) / n * 3) + .2 * np.sin(2 * np.pi * np.arange(n) / n * 7)
save("wind", w * gust, .7, True)
for name, happy in (("caw_happy", True), ("caw", False)):
    d = np.zeros(secs(.6))
    for i in range(4 if happy else 6):
        s, m = secs(i * .075), secs(.06)
        t = np.arange(m) / RATE
        a, b = (900 + i * 90, 1100) if happy else (620, 480)
        saw = (np.cumsum(np.linspace(a, b, m)) / RATE % 1) * 2 - 1
        d[s:s + m] += (hiss(2500 + i * 180 if happy else 1750, .06, 4) + saw * .28) * np.exp(-t * 40)
    save(name, d, .55)
print(sum(f.stat().st_size for f in OUT.iterdir()) // 1024, "kB")
