// Midlertidige former, tegnet med kode. Hver form byttes ut når det ligger et
// ferdig bilde med samme navn i game/art (se game/README.md).
// Alle tegnes i spillets enheter, med origo øverst til venstre.
'use strict';

const INK = '#241a18', RED = '#8e2a26', GOLD = '#d9a441', OCHRE = '#c98a3c',
  GREEN = '#2f5d50', CREAM = '#f3e6c8', WOOD = '#a5683a', DARKWOOD = '#6d3f25';

let seed = 7;
const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const wob = a => (rnd() - .5) * 2 * a;

// Penselstrøk med ujevnt trykk.
function ink(c, pts, width = .16, color = INK, closed = false) {
  const p = closed ? [...pts, pts[0]] : pts, dense = [];
  for (let i = 0; i < p.length - 1; i++) {
    const [ax, ay] = p[i], [bx, by] = p[i + 1];
    const n = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / .35));
    for (let k = 0; k < n; k++) {
      const t = k / n, j = width * .16;
      dense.push([ax + (bx - ax) * t + wob(j), ay + (by - ay) * t + wob(j)]);
    }
  }
  dense.push(p[p.length - 1]);
  c.strokeStyle = color; c.lineCap = 'round';
  let press = rnd() * 9;
  for (let i = 0; i < dense.length - 1; i++) {
    press += .13;
    c.lineWidth = width * (.78 + .3 * Math.sin(press) + wob(.08));
    c.beginPath(); c.moveTo(...dense[i]); c.lineTo(...dense[i + 1]); c.stroke();
  }
}

// Flate med pigmentlag og tusjomriss.
function shape(c, pts, fill, width = .16) {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
  c.save();
  c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.closePath();
  c.fillStyle = fill; c.fill(); c.clip();
  for (let i = 0; i < 7; i++) {
    c.fillStyle = i % 2 ? 'rgba(255,240,205,.07)' : 'rgba(50,20,10,.06)';
    c.beginPath();
    c.ellipse(x0 + rnd() * w, y0 + rnd() * h, w * (.15 + rnd() * .3), h * (.12 + rnd() * .3), wob(.4), 0, 7);
    c.fill();
  }
  c.fillStyle = 'rgba(40,15,10,.13)'; c.fillRect(x0, y0 + h * .86, w, h * .14);
  c.restore();
  if (width) ink(c, pts, width, INK, true);
}
const rect = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
const oval = (x, y, rx, ry, n = 28) =>
  Array.from({ length: n }, (_, i) => [x + Math.cos(i / n * 6.2832) * rx, y + Math.sin(i / n * 6.2832) * ry]);

// Vevd bord med ruter, som tibeb.
function tibeb(c, x, y, w, h) {
  c.fillStyle = RED; c.fillRect(x, y, w, h);
  c.fillStyle = GOLD; c.fillRect(x, y, w, h * .09); c.fillRect(x, y + h * .91, w, h * .09);
  const n = Math.max(1, Math.round(w / (h * .95))), s = w / n;
  for (let i = 0; i < n; i++) {
    const cx = x + s * (i + .5), cy = y + h / 2;
    [[.36, GOLD], [.27, CREAM], [.16, GREEN]].forEach(([r, col]) => {
      c.fillStyle = col; c.beginPath();
      c.moveTo(cx, cy - h * r); c.lineTo(cx + s * r, cy); c.lineTo(cx, cy + h * r); c.lineTo(cx - s * r, cy); c.fill();
    });
  }
}
function knob(c, x, y, r = .3) { shape(c, oval(x, y, r, r, 14), GOLD, .1); }

const PAINT = {
  // Vegg med vindu, dør, bilde og kjøleskap. 100 x 46.
  kitchen_background(c, w, h) {
    c.fillStyle = '#e2bd7c'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) {
      c.fillStyle = i % 2 ? 'rgba(255,238,196,.10)' : 'rgba(150,80,30,.05)';
      c.beginPath(); c.ellipse(rnd() * w, rnd() * h, 4 + rnd() * 9, 1 + rnd() * 3, wob(.3), 0, 7); c.fill();
    }
    tibeb(c, 0, 8.2, w, 1.5); ink(c, [[0, 8.1], [w, 8.1]]); ink(c, [[0, 9.8], [w, 9.8]]);
    c.fillStyle = '#b9793d'; c.fillRect(0, h - 5, w, 5); ink(c, [[0, h - 5], [w, h - 5]], .2);
    for (let x = 3; x < w; x += 6) ink(c, [[x, h - 5], [x, h]], .1);
    // Vindu mot blå vinterkveld
    const X = 69, Y = 13, W = 13.5, H = 17;
    shape(c, rect(X - 1, Y - 1, W + 2, H + 2), '#f4ead2', .24);
    const sky = c.createLinearGradient(0, Y, 0, Y + H);
    sky.addColorStop(0, '#16294d'); sky.addColorStop(1, '#5c86ad');
    c.save(); c.beginPath(); c.rect(X, Y, W, H); c.clip();
    c.fillStyle = sky; c.fillRect(X, Y, W, H);
    c.fillStyle = '#f7e7b5'; c.beginPath(); c.arc(X + 10, Y + 3.6, 1.3, 0, 7); c.fill();
    c.fillStyle = '#3d608a'; c.beginPath(); c.moveTo(X, Y + 11); c.lineTo(X + 4, Y + 7); c.lineTo(X + 7, Y + 10);
    c.lineTo(X + 11, Y + 6.5); c.lineTo(X + W, Y + 9); c.lineTo(X + W, Y + H); c.lineTo(X, Y + H); c.fill();
    shape(c, rect(X + 7.6, Y + 10.6, 3.6, 3), RED, .12);
    shape(c, [[X + 7, Y + 10.8], [X + 9.4, Y + 8.8], [X + 11.8, Y + 10.8]], '#eef4fa', .12);
    c.fillStyle = '#ffd36b'; c.fillRect(X + 8.9, Y + 11.5, 1, 1);
    [1.6, 3.7, 5.6].forEach((x, i) => shape(c, [[X + x - 1.2, Y + 13.6], [X + x, Y + 8.5 + i], [X + x + 1.2, Y + 13.6]], '#234a55', .1));
    c.fillStyle = '#e8f0f8'; c.beginPath(); c.ellipse(X + W / 2, Y + H + .6, W * .8, 4.2, 0, 0, 7); c.fill();
    c.fillStyle = '#fff'; for (let i = 0; i < 60; i++) { c.beginPath(); c.arc(X + rnd() * W, Y + rnd() * H, .06 + rnd() * .1, 0, 7); c.fill(); }
    c.restore();
    ink(c, rect(X, Y, W, H), .2, INK, true); ink(c, [[X + W / 2, Y], [X + W / 2, Y + H]], .34, '#f4ead2');
    ink(c, [[X, Y + H * .45], [X + W, Y + H * .45]], .34, '#f4ead2');
    // Dør
    shape(c, rect(12, 13, 13, 33), '#8f3a2c', .26); shape(c, rect(14, 16, 9, 10), '#a64a35', .16);
    shape(c, rect(14, 29, 9, 13), '#a64a35', .16); knob(c, 23.6, 29.5, .5);
    // Bilde i kirkekunststil: et ansikt med store øyne
    shape(c, rect(29.5, 15, 7.5, 9), GOLD, .22); shape(c, rect(30.5, 16, 5.5, 7), GREEN, .14);
    shape(c, oval(33.2, 19.6, 2.5, 2.7), GOLD, .1); shape(c, oval(33.2, 20, 1.6, 2.1), '#a4683c', .14);
    [32.5, 33.9].forEach(x => { shape(c, oval(x, 19.7, .52, .3, 14), CREAM, .08); c.fillStyle = INK; c.beginPath(); c.arc(x, 19.7, .2, 0, 7); c.fill(); });
    ink(c, [[33.2, 19.8], [33.1, 20.7], [33.4, 20.8]], .08); ink(c, [[32.8, 21.3], [33.7, 21.3]], .08);
  },
  kitchen_floor(c, w, h) {
    c.fillStyle = '#8d5330'; c.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 3) {
      ink(c, [[0, y], [w, y]], .12, 'rgba(36,26,24,.7)');
      for (let x = rnd() * 14; x < w; x += 10 + rnd() * 8) ink(c, [[x, y], [x, y + 3]], .1, 'rgba(36,26,24,.6)');
    }
  },
  kitchen_counter(c, w, h) {
    shape(c, rect(.1, 1, w - .2, h - 1.1), '#3f6f62', .24);
    const doors = 5, x0 = 14, s = (w - x0 - .8) / doors;
    // Hull der skuffene står, og faste skuffer rundt dem
    shape(c, rect(1.4, 1.7, 12, h - 3), '#345c51', .16);
    for (let i = 0; i < doors; i++) {
      shape(c, rect(x0 + .7 + i * s, 2, s - .7, h - 3.4), '#4b7f70', .18);
      ink(c, rect(x0 + 1.5 + i * s, 2.8, s - 2.3, h - 5), .1, 'rgba(36,26,24,.6)', true);
      knob(c, x0 + 1.2 + (i % 2 ? .4 : s - 1.6) + i * s, 4, .28);
    }
    c.fillStyle = INK; c.fillRect(.6, h - .9, w - 1.2, .8);
    shape(c, rect(0, 0, w, 1.1), '#e8d2a0', .2);
  },
  kitchen_counter_top(c, w, h) {
    c.fillStyle = '#f0ddb0'; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { const x = rnd() * w, y = rnd() * h; ink(c, [[x, y], [x + 2 + rnd() * 5, y + wob(.2)]], .05, 'rgba(120,70,30,.35)'); }
  },
  kitchen_cupboard(c, w, h) {
    shape(c, rect(.1, .1, w - .2, h - .2), '#7d2f27', .26);
    for (let i = 0; i < 2; i++) {
      const x = .7 + i * (w / 2 - .25);
      shape(c, rect(x, .9, w / 2 - 1.1, h - 2.7), '#9c4132', .18);
      ink(c, rect(x + .8, 1.7, w / 2 - 2.7, h - 4.3), .1, GOLD, true);
      const cx = x + (w / 2 - 1.1) / 2, cy = h / 2 - .4;
      [[1, GOLD], [.72, RED], [.45, GREEN], [.2, CREAM]].forEach(([r, col]) =>
        shape(c, [[cx, cy - 2.4 * r], [cx + 1.8 * r, cy], [cx, cy + 2.4 * r], [cx - 1.8 * r, cy]], col, .1));
    }
    knob(c, w / 2 - .8, h - 3); knob(c, w / 2 + .8, h - 3);
    tibeb(c, .3, h - 1.4, w - .6, 1);
  },
  kitchen_drawer(c, w, h) {
    shape(c, rect(.08, .08, w - .16, h - .16), WOOD, .2);
    ink(c, rect(.5, .45, w - 1, h - .9), .09, 'rgba(36,26,24,.6)', true);
    shape(c, oval(w / 2, h / 2 + .1, .85, .3), GOLD, .12);
  },
  kitchen_shelf(c, w, h) { shape(c, rect(.08, .08, w - .16, h - .16), DARKWOOD, .18); ink(c, [[.5, h * .55], [w - .5, h * .5]], .07, OCHRE); },
  kitchen_spice_rack(c, w, h) {
    shape(c, rect(.08, .08, w - .16, h * .4), WOOD, .18);
    for (let i = 0; i < 4; i++) {
      const x = 1.1 + i * (w - 2.2) / 3; ink(c, [[x, h * .4], [x, h * .55]], .08);
      shape(c, oval(x, h * .74, .34, .5, 14), i % 2 ? RED : '#c5502e', .09);
    }
  },
  kitchen_berbere_jar(c, w, h) {
    shape(c, rect(.1, .42, w - .2, h - .5), '#c23a22', .12);
    c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(.3, .6, .14, h - .95);
    shape(c, rect(.02, .04, w - .04, .4), GOLD, .1);
  },
  kitchen_cup(c, w, h) {
    shape(c, [[.05, .06], [w - .05, .06], [w * .78, h - .1], [w * .22, h - .1]], CREAM, .11);
    tibeb(c, .24, h * .3, w - .48, .3);
  },
  kitchen_mesob_lid(c, w, h) {
    shape(c, [[w * .5, .6], [w * .62, 1.1], [w * .82, h * .55], [w - .1, h - .1], [.1, h - .1], [w * .18, h * .55], [w * .38, 1.1]], OCHRE, .2);
    [[.42, .36, RED], [.6, .6, GREEN], [.8, .8, RED]].forEach(([y, wd, col]) => {
      c.fillStyle = col;
      for (let i = 0; i < 9; i++) { const x = w / 2 + (i / 8 - .5) * w * wd * .92, y0 = h * y;
        c.beginPath(); c.moveTo(x - .22, y0 + .3); c.lineTo(x, y0 - .22); c.lineTo(x + .22, y0 + .3); c.fill(); }
    });
    knob(c, w / 2, .5, .42);
  },
  kitchen_injera(c, w, h) {
    for (let i = 4; i >= 0; i--) {
      const y = .24 + i * (h - .5) / 4;
      shape(c, oval(w / 2 + wob(.06), y + .05, w / 2 - .1, .3, 34), i % 2 ? '#c99b66' : '#dcb27c', .1);
    }
    c.fillStyle = 'rgba(100,55,25,.5)';
    for (let i = 0; i < 26; i++) { c.beginPath(); c.arc(w / 2 + wob(w * .36), .26 + wob(.12), .05, 0, 7); c.fill(); }
  },
  kitchen_mitad(c, w, h) {
    shape(c, oval(w / 2, h / 2, w / 2 - .15, h / 2 - .15, 40), '#3a302d', .24);
    ink(c, oval(w / 2, h / 2, w * .37, h * .37, 40), .1, '#7a675c', true);
  },
  kitchen_beans(c, w, h) {
    shape(c, [[w * .3, .5], [w * .7, .5], [w * .66, .95], [w - .1, h * .72], [w * .84, h - .08], [w * .16, h - .08], [.1, h * .72], [w * .34, .95]], '#c9a468', .14);
    ink(c, [[w * .32, .95], [w * .68, .95]], .16, RED);
    [[.38, .6], [.62, .58], [.5, .76]].forEach(([x, y]) => {
      shape(c, oval(w * x, h * y, .27, .2, 14), '#5b3019', .07); ink(c, [[w * x - .15, h * y], [w * x + .15, h * y]], .05);
    });
  },
  kitchen_foreground_left(c, w, h) {
    shape(c, [[0, 1.2], [w * .8, .9], [w - .1, 1.6], [w * .8, h * .5], [w * .56, h], [0, h]], '#2d1a17', .2);
    for (let i = 0; i < 9; i++) { const x = .8 + i * 1.15; ink(c, [[x, 2.6], [x + .5, 1.9], [x + 1, 2.6]], .14, '#7a3a26'); }
  },
  kitchen_foreground_right(c, w, h) {
    shape(c, [[.1, h], [w * .1, h * .52], [w * .34, h * .36], [w * .4, .3], [w * .6, .2], [w * .62, h * .36], [w * .9, h * .5], [w, h * .7], [w, h]], '#2b1c1a', .2);
    ink(c, [[w * .22, h * .56], [w * .18, h * .8]], .18, '#6e4430');
  },
  loose_bean(c, w, h) {
    c.fillStyle = 'rgba(255,214,110,.35)'; c.beginPath(); c.arc(w / 2, h / 2, w / 2, 0, 7); c.fill();
    shape(c, oval(w / 2, h / 2, w * .3, h * .22, 18), '#5b3019', .05);
    ink(c, [[w * .28, h * .52], [w * .5, h * .47], [w * .72, h * .5]], .05, GOLD);
  },
  light(c, w, h) {
    const g = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.35, 'rgba(255,255,255,.44)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, w, h);
  },
  steam(c, w, h) {
    const g = c.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    g.addColorStop(0, 'rgba(255,236,190,.85)'); g.addColorStop(1, 'rgba(255,226,160,0)');
    c.fillStyle = g; c.fillRect(0, 0, w, h);
  },
  shadow(c, w, h) {
    c.scale(1, h / w); const g = c.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    g.addColorStop(0, 'rgba(30,12,8,.5)'); g.addColorStop(1, 'rgba(30,12,8,0)');
    c.fillStyle = g; c.fillRect(0, 0, w, w);
  },
};
