"""Beveger helten med rig.json og lager en liten film, for å se at delene henger sammen.

    python3 art/ink/preview.py film.mp4
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERO = Path(__file__).resolve().parents[1] / 'renders/hero'
RIG = json.loads((HERO / 'rig.json').read_text(encoding='utf-8'))
K, SIZE, LIFT = .5, (560, 920), (30, 165)
W, H = RIG['canvas']
SPAN = 24
IMG = {p['name']: Image.open(HERO / p['file']).resize((int(W*K), int(H*K)), Image.LANCZOS) for p in RIG['parts']}


def turn(deg, pivot, dx=0, dy=0, sx=1, sy=1):
    """Med klokka er positivt. Alt i tegningens mål."""
    a, (x, y) = math.radians(deg), pivot
    c, s = math.cos(a), math.sin(a)
    return np.array([[c*sx, -s*sy, x + dx - c*sx*x + s*sy*y], [s*sx, c*sy, y + dy - s*sx*x - c*sy*y], [0, 0, 1]])


def pose(kind, t):
    """Vinkler i grader og flytting i piksler for hver del. t går fra 0 til 1 i en runde."""
    w = math.tau*t
    s, c = math.sin(w), math.cos(w)
    if kind == 'idle':
        blink = .42 < t < .50
        return {'body': (0, 0, -3*(1 - math.cos(w*2))/2), 'head': (1.2*s, 0, 0), 'arm_front': (2*s, 0, 0), 'arm_back': (-2*s, 0, 0),
                'netela_tail': (2*s, 0, 0), 'braid': (-2*s, 0, 0), 'hair_puff': (-1*s, 0, 0), 'look': 4*s, 'blink': blink}
    if kind == 'walk':
        return {'body': (2, 0, -9*abs(s)), 'head': (-1.5 + 1.2*math.cos(2*w), 0, 0), 'arm_front': (24*s, 0, 0), 'arm_back': (-24*s, 0, 0),
                'leg_front': (-20*s, 0, -16*max(0, c)), 'leg_back': (20*s, 0, -16*max(0, -c)),
                'netela_tail': (9 + 4*math.cos(2*w), 0, 0), 'braid': (7 + 5*math.cos(2*w), 0, 0), 'hair_puff': (3*math.cos(2*w), 0, 0), 'look': 6, 'blink': False}
    up = math.sin(math.pi*t)
    v = math.cos(math.pi*t)
    crouch = max(0, 1 - t/.12) + max(0, (t - .9)/.1)
    return {'body': (3*v, 0, 14*crouch), 'head': (-5*v, 0, 0), 'arm_front': (-48*up, 0, 0), 'arm_back': (-62*up, 0, 0), 'leg_front': (22*up, 0, 0),
            'leg_back': (-24*up, 0, 0), 'netela_tail': (16*v + 6, 0, 0), 'braid': (14*v, 0, 0), 'hair_puff': (6*v, 0, 0), 'look': 4, 'blink': False, 'y': -330*up}


def frame(kind, t, bg=(226, 189, 124)):
    ps = pose(kind, t)
    root = turn(0, (0, 0), 0, ps.get('y', 0))
    world = {'root': root}
    out = Image.new('RGBA', SIZE, bg + (255,))
    parts = {p['name']: p for p in RIG['parts']}

    def matrix(n):
        if n not in world:
            p = parts[n]
            world[n] = matrix(p['parent']) @ turn(*[ps.get(n, (0, 0, 0))[0], p['pivot'], *ps.get(n, (0, 0, 0))[1:]])
        return world[n]
    for p in RIG['parts']:
        n = p['name']
        if n == 'lids' and not ps['blink']:
            continue
        m = matrix(n)
        if n == 'pupils':
            m = m @ turn(0, (0, 0), ps['look'] - 2, 0)
        q = np.array([[K, 0, LIFT[0]], [0, K, LIFT[1]], [0, 0, 1]]) @ m @ np.diag([1/K, 1/K, 1])
        inv = np.linalg.inv(q)
        out.alpha_composite(IMG[n].transform(SIZE, Image.AFFINE, tuple(inv[:2].ravel()), Image.BICUBIC))
    return out.convert('RGB')


if __name__ == '__main__':
    fs = [frame('idle', i/48) for i in range(48)]
    fs += [frame('walk', (i % SPAN)/SPAN) for i in range(SPAN*3)]
    fs += [frame('jump', i/20) for i in range(21)] + [frame('idle', 0)]*8
    run = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % SIZE, '-r', '30',
                            '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart', sys.argv[1]], stdin=subprocess.PIPE)
    for f in fs:
        run.stdin.write(f.tobytes())
    run.stdin.close()
    sys.exit(run.wait())
