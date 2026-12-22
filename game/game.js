// Jebena Quest: spillbar test av kjøkkenet. 1 enhet i spillet er 10 cm.
'use strict';
{
const $ = id => document.getElementById(id);
const READY = new Set(window.READY_ART || []);

/* ---------- Rommet ---------- */
const COUNTER = 9, ROOM = 80;
const BIG = { h: 13, half: 2.1, speed: 15, jump: 4.3, g: 62 };
const SMALL = { h: 2.4, half: .42, speed: 9.5, jump: 3.7, g: 42 };
const BOUNCE = 9.6;

const drawers = [{ x: 28, w: 5.4, top: 3 }, { x: 33.7, w: 5.4, top: 6 }].map(d => ({ ...d, out: 0, open: false }));
const lid = { x: 65.6, w: 5.8, h: 5, moved: 0, open: false };
const injera = { x: 66, w: 5, h: 1.6, squash: 0 };
const BEANS = { x: 44.6, y: 24 };
const looseAt = [[30.7, 5.2], [36.4, 8.2], [49.8, 11.8], [61, 11], [75, 19.6], [64, 22.6]];

// Ting på og over benken. De stopper henne bare når hun er oppe på benken.
const solids = () => [
  { x: 42, y: 14, w: 15, h: 10 }, { x: 46.4, y: 9, w: 1.7, h: 1.8 }, { x: 51.2, y: 9, w: 1.7, h: 1.3 },
  lid.open ? { x: injera.x, y: 9, w: injera.w, h: injera.h, bouncy: true } : { x: lid.x, y: 9, w: lid.w, h: lid.h },
];
// Flater hun kan hoppe opp gjennom. z er dybden hun står i.
const ledges = () => [
  { x: 0, w: ROOM, y: 0, z: 5.5 },
  ...drawers.filter(d => d.open).map(d => ({ x: d.x, w: d.w, y: d.top, z: 2.2 })),
  { x: 26, w: 52, y: COUNTER, z: -2 },
  { x: 72, w: 7, y: 18, z: -2 }, { x: 61, w: 8, y: 21, z: -2 },
];

/* ---------- Tilstand ---------- */
let p, time, found, won, playing = false, steam = [], camera, view = {};
function reset() {
  p = { x: 22, y: 0, vx: 0, vy: 0, face: 1, small: false, ground: true, coyote: 0, buffer: 0, z: 5.5, zTo: 5.5, scale: 1, walk: 0, land: 0, drop: 0, cut: false };
  time = 0; won = false; found = looseAt.map(() => false);
  drawers.forEach(d => { d.open = false; d.out = 0; });
  lid.open = false; lid.moved = 0; steam = [];
}
const body = () => p.small ? SMALL : BIG;
const hits = (x, y, b, s) => x + b.half > s.x && x - b.half < s.x + s.w && y + b.h > s.y && y < s.y + s.h;
const blocked = (x, y, b) => x - b.half < 0 || x + b.half > ROOM - 1 || (y >= COUNTER - .01 && solids().some(s => hits(x, y, b, s)));

/* ---------- Lyd: enkle, plukkede toner ---------- */
let audio, muted = false;
function pluck(notes, gap = .07, vol = .12) {
  if (muted || !audio) return;
  notes.forEach((f, i) => {
    const t = audio.currentTime + i * gap, o = audio.createOscillator(), g = audio.createGain();
    o.type = 'triangle'; o.frequency.value = f;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .008); g.gain.exponentialRampToValueAtTime(.0005, t + .4);
    o.connect(g).connect(audio.destination); o.start(t); o.stop(t + .42);
  });
}

/* ---------- Handlinger ---------- */
let sayTimer = 0, magic = 0;
function say(text, seconds = 2.6) { $('say').textContent = text; $('say').classList.add('on'); sayTimer = seconds; }

function puff() {
  magic = 1;
  for (let i = 0; i < 16; i++) steam.push({ x: p.x + (Math.random() - .5) * 3, y: p.y + Math.random() * body().h * .8, vx: (Math.random() - .5) * 6, vy: 2 + Math.random() * 5, life: 1, size: body().h * (.12 + Math.random() * .2) });
}
function changeSize() {
  if (!p.small) { p.small = true; puff(); pluck([523, 440, 349, 262]); return; }
  // Finn nærmeste sted der hun får plass, inntil tre enheter unna.
  for (let d = 0; d <= 3.01; d += .1) for (const s of [1, -1]) {
    if (!blocked(p.x + d * s, p.y, BIG)) {
      p.x += d * s; p.small = false; p.vy = Math.min(p.vy, 0); puff(); pluck([262, 349, 440, 523]); return;
    }
  }
  say('Her er det for trangt til å vokse.'); pluck([150, 140], .1);
}
function nearby() {
  if (p.y < 1 && p.ground) {
    const d = drawers.filter(d => !d.open).map(d => [Math.abs(p.x - d.x - d.w / 2), d]).sort((a, b) => a[0] - b[0])[0];
    if (d && d[0] < 4) return { kind: 'drawer', item: d[1], x: d[1].x + d[1].w / 2, y: d[1].top - 1, z: 1, text: 'Dra ut skuffen' };
  }
  if (!lid.open && Math.abs(p.y - COUNTER) < .1 && p.x > 57.5) return { kind: 'lid', x: lid.x + lid.w / 2, y: COUNTER + lid.h + .4, z: -2, text: 'Løft av lokket' };
  return null;
}
function use() {
  const n = nearby(); if (!n) return;
  if (p.small) { say('For tungt når du er liten. Voks først.'); pluck([150, 140], .1); return; }
  if (n.kind === 'drawer') { n.item.open = true; pluck([196, 220, 262]); } else { lid.open = true; pluck([262, 330, 392]); say('Injera! Myk som en trampoline når du er liten.', 4); }
}
function hint() {
  let t;
  if (p.y > 17) t = 'Hopp videre mot venstre. Posen ligger oppå det røde skapet.';
  else if (lid.open) t = 'Bli liten, og hopp opp på injeraen. Hold mot høyre i lufta og land på hylla.';
  else if (p.y >= COUNTER - .1 && p.x > 57) t = 'Her er det plass. Bli stor og løft av lokket ved siden av deg.';
  else if (p.y >= COUNTER - .1) t = 'Bli liten, og gå under det røde skapet.';
  else if (drawers.every(d => d.open)) t = 'Skuffene er en trapp. Hopp opp på benken.';
  else t = 'Som stor kan du dra ut de to treskuffene i benken.';
  say(t, 6);
}

/* ---------- Fysikk ---------- */
const keys = {};
function step(dt) {
  if (!playing || won) return;
  time += dt;
  const b = body(), dir = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
  const want = dir * b.speed, acc = (p.ground ? 9 : 5) * b.speed * dt;
  p.vx += Math.max(-acc, Math.min(acc, want - p.vx));
  if (dir) p.face = dir;
  p.coyote = p.ground ? .1 : p.coyote - dt; p.buffer -= dt; p.drop -= dt;
  if (p.buffer > 0 && p.coyote > 0) {
    p.vy = Math.sqrt(2 * b.g * b.jump); p.ground = false; p.coyote = 0; p.buffer = 0; p.cut = true;
    pluck(p.small ? [587] : [294]);
  }
  if (p.cut && !keys.jump && p.vy > 0) { p.vy *= .5; p.cut = false; }
  p.vy = Math.max(p.vy - b.g * dt, -45);

  // Sidelengs
  const nx = p.x + p.vx * dt;
  if (blocked(nx, p.y, b)) p.vx = 0; else p.x = nx;

  // Opp og ned
  const was = p.y, wasGround = p.ground; let ny = p.y + p.vy * dt; p.ground = false;
  if (p.vy <= 0) {
    let best = null;
    for (const l of ledges()) if (was >= l.y - .001 && ny <= l.y && p.x + b.half * .6 > l.x && p.x - b.half * .6 < l.x + l.w && !(p.drop > 0 && l.y > 0 && Math.abs(was - l.y) < .3) && (!best || l.y > best.y)) best = l;
    if (was >= COUNTER - .01) for (const s of solids()) {
      const top = s.y + s.h;
      if (was >= top - .001 && ny <= top && p.x + b.half > s.x && p.x - b.half < s.x + s.w && (!best || top > best.y)) best = { y: top, z: -2, bouncy: s.bouncy };
    }
    if (best) {
      ny = best.y; p.zTo = best.z;
      if (best.bouncy && p.small) { p.vy = Math.sqrt(2 * b.g * BOUNCE); p.cut = false; injera.squash = 1; pluck([392, 523, 659], .05); }
      else { if (!wasGround && p.vy < -8) p.land = 1; p.vy = 0; p.ground = true; }
    }
  } else if (was >= COUNTER - .01) {
    for (const s of solids()) if (hits(p.x, ny, b, s) && was + b.h <= s.y + .001) { ny = s.y - b.h; p.vy = 0; }
  }
  p.y = ny;

  // Kaffebønner
  looseAt.forEach(([x, y], i) => {
    if (!found[i] && Math.abs(p.x - x) < b.half + .8 && y > p.y - .8 && y < p.y + b.h + .8) { found[i] = true; pluck([784, 988], .06, .08); }
  });
  if (Math.abs(p.x - BEANS.x) < b.half + 1 && Math.abs(p.y - BEANS.y) < 1) win();
}
function win() {
  won = true; Object.keys(keys).forEach(k => keys[k] = false);
  pluck([262, 330, 392, 523, 659, 784], .12);
  const n = found.filter(Boolean).length, s = Math.round(time);
  $('score').textContent = `Du brukte ${s >= 60 ? Math.floor(s / 60) + ' min ' : ''}${s % 60} sek og fant ${n} av ${looseAt.length} løse bønner på veien.`;
  $('game').hidden = true; $('end').hidden = false; $('again').focus();
}

/* ---------- Scenen ---------- */
let renderer, scene, cam, hero, mesh = {}, heroMats = [], loose = [], puffs = [], shadow, fg = [];
const loader = new THREE.TextureLoader(), cache = {};
function texture(name, w, h, ppu) {
  if (cache[name]) return cache[name];
  let t;
  if (READY.has(name)) t = loader.load(`art/${name}.webp`);
  else {
    const cv = document.createElement('canvas'); cv.width = Math.round(w * ppu); cv.height = Math.round(h * ppu);
    const c = cv.getContext('2d'); c.scale(cv.width / w, cv.height / h); PAINT[name](c, w, h); t = new THREE.CanvasTexture(cv);
  }
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return cache[name] = t;
}
// x og y er nederste venstre hjørne. Bildet fyller hele flaten.
function sprite(name, x, y, w, h, z, ppu = 56) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: texture(name, w, h, ppu), transparent: true, alphaTest: .01, depthWrite: false }));
  m.position.set(x + w / 2, y + h / 2, z); scene.add(m); return m;
}
// Boksen bak et bilde, så ting har ekte dybde når kameraet flytter seg.
function box(x, y, w, h, zBack, zFront, topColor, sideColor) {
  const map = READY.has('kitchen_side') ? texture('kitchen_side') : null;
  const side = new THREE.MeshBasicMaterial({ color: sideColor, map }), lid = new THREE.MeshBasicMaterial({ color: topColor, map });
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, zFront - zBack), [side, side, lid, side, side, side]);
  m.position.set(x + w / 2, y + h / 2, (zBack + zFront) / 2); scene.add(m); return m;
}
function flat(name, x, y, w, zBack, zFront) {
  const d = zFront - zBack, m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: texture(name, w, d, 24) }));
  m.rotation.x = -Math.PI / 2; m.position.set(x + w / 2, y, (zBack + zFront) / 2); scene.add(m); return m;
}
// Helten er satt sammen av deler som henger i hverandre, se art/hero_rig.js.
const RIG = window.HERO_RIG, HERO_PX = BIG.h / 1395; // 1395 piksler fra hår til såler
const part = {}, pose = {};
function picture(file, w, h, order) {
  const t = loader.load(`art/${file}`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: .01, depthWrite: false }));
  m.renderOrder = order; return m;
}
function buildHero() {
  hero = new THREE.Group(); scene.add(hero);
  const pivots = { root: [RIG.center_x, RIG.ground_y] };
  RIG.parts.forEach(q => { pivots[q.name] = q.pivot; part[q.name] = new THREE.Group(); });
  RIG.parts.forEach((q, i) => {
    const g = part[q.name], from = pivots[q.parent], [x0, y0, x1, y1] = q.box;
    g.userData.home = [(q.pivot[0] - from[0]) * HERO_PX, (from[1] - q.pivot[1]) * HERO_PX];
    g.position.set(...g.userData.home, q.z - (q.parent === 'root' ? 0 : RIG.parts.find(o => o.name === q.parent).z));
    const m = picture(q.file, (x1 - x0) * HERO_PX, (y1 - y0) * HERO_PX, 1 + i * .01);
    m.position.set(((x0 + x1) / 2 - q.pivot[0]) * HERO_PX, (q.pivot[1] - (y0 + y1) / 2) * HERO_PX, 0); g.add(m);
    (q.parent === 'root' ? hero : part[q.parent]).add(g);
  });
}
// Vinkel i grader (med klokka) og løft i piksler for hver del.
function targetPose(moving) {
  const w = p.walk, s = Math.sin(w), c2 = Math.cos(2 * w);
  if (!p.ground) {
    const b = body(), v = Math.max(-1, Math.min(1, p.vy / Math.sqrt(2 * b.g * b.jump))), up = 1 - .45 * Math.abs(v);
    return { body: [3 * v], head: [-5 * v], arm_front: [-48 * up], arm_back: [-62 * up], leg_front: [22 * up], leg_back: [-24 * up], netela_tail: [16 * v + 6], braid: [14 * v], hair_puff: [6 * v], look: 4 };
  }
  if (moving) return {
    body: [3, 9 * Math.abs(s)], head: [-2 + 1.2 * c2], arm_front: [26 * s], arm_back: [-26 * s],
    leg_front: [-25 * s, 16 * Math.max(0, Math.cos(w))], leg_back: [25 * s, 16 * Math.max(0, -Math.cos(w))],
    netela_tail: [10 + 4 * c2], braid: [8 + 5 * c2], hair_puff: [3 * c2], look: 6,
  };
  const t = calm ? 0 : Math.sin(performance.now() / 500);
  return { body: [0, 1.5 + 1.5 * t], head: [1.2 * t], arm_front: [2 * t], arm_back: [-2 * t], leg_front: [0], leg_back: [0], netela_tail: [2 * t], braid: [-2 * t], hair_puff: [-t], look: 4 * t };
}
let blink = 2;
function animateHero(dt) {
  const moving = p.ground && Math.abs(p.vx) > .5;
  p.walk = moving ? p.walk + dt * (p.small ? 20 : 14) : 0;
  const target = targetPose(moving);
  for (const n in target) if (n !== 'look') {
    const now = pose[n] = pose[n] || [0, 0], g = part[n], [hx, hy] = g.userData.home;
    now[0] = ease(now[0], target[n][0], 28, dt); now[1] = ease(now[1], target[n][1] || 0, 28, dt);
    g.rotation.z = -now[0] * Math.PI / 180; g.position.set(hx, hy + now[1] * HERO_PX, g.position.z);
  }
  part.pupils.position.x = part.pupils.userData.home[0] + (target.look - 2) * HERO_PX;
  if ((blink -= dt) < 0) blink = 2 + Math.random() * 3;
  part.lids.visible = blink < .12;
}
function build() {
  renderer = new THREE.WebGLRenderer({ canvas: $('stage'), antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  scene = new THREE.Scene(); scene.background = new THREE.Color('#8d5330');
  cam = new THREE.PerspectiveCamera(30, 1, 1, 200);
  sprite('kitchen_background', -10, 0, 100, 46, -7, 30).renderOrder = -10;
  flat('kitchen_floor', -10, 0, 100, -7, 26);
  sprite('kitchen_mitad', 59, 9, 6.4, 6.4, -5.4).rotation.z = .1;
  box(26, 0, 52, 9, -6.9, -.02, '#f0ddb0', '#2c4f45'); flat('kitchen_counter_top', 26, COUNTER + .01, 52, -6.9, 0);
  sprite('kitchen_counter', 26, 0, 52, 9, 0, 48).renderOrder = -2;
  box(42, 14, 15, 10, -6.9, -.02, '#b0533f', '#5a211c'); sprite('kitchen_cupboard', 42, 14, 15, 10, 0);
  box(72, 17.2, 7, .8, -6.9, -.42, '#9a6440', '#4a2a19'); sprite('kitchen_shelf', 72, 17.2, 7, .8, -.4);
  box(61, 20.2, 8, .8, -4, -.42, '#c08a52', '#6d3f25'); sprite('kitchen_spice_rack', 61, 18.9, 8, 2.1, -.4);
  sprite('kitchen_berbere_jar', 46.4, 9, 1.7, 1.8, -2.4, 110);
  sprite('kitchen_cup', 51.2, 9, 1.7, 1.3, -2.4, 110);
  mesh.injera = sprite('kitchen_injera', injera.x, 9, injera.w, injera.h, -2.5, 90);
  mesh.lid = sprite('kitchen_mesob_lid', lid.x, 9, lid.w, lid.h, -2.4);
  mesh.beans = sprite('kitchen_beans', BEANS.x - 1.1, 24, 2.2, 2.3, -2.4, 110);
  drawers.forEach(d => {
    d.front = sprite('kitchen_drawer', d.x, d.top - 2.4, d.w, 2.4, .1); d.front.renderOrder = -1;
    d.box = box(d.x, d.top - 2.4, d.w, 2.4, 0, 1, '#c98e58', '#6d3f25');
  });
  decorate();
  loose = looseAt.map(([x, y]) => sprite('loose_bean', x - .7, y - .7, 1.4, 1.4, -1, 80));
  fg = [sprite('kitchen_foreground_left', 3, 0, 12, 4, 11, 40), sprite('kitchen_foreground_right', 66, 0, 7, 6.5, 11, 40)];
  fg.push(...decor.filter(d => d.foreground).map(d => d.mesh));
  fg.forEach(m => m.renderOrder = 5);
  shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texture('shadow', 4, 1, 40), transparent: true, depthWrite: false })); scene.add(shadow);
  buildHero();
  // Jebenaen står på benken og lyser opp når hun skifter størrelse
  const J = RIG.jebena, px = J.height_units / J.size[1], [jw, jh] = J.size.map(n => n * px), pad = J.glow_padding * 2 * px;
  mesh.jebena = picture('jebena.png', jw, jh, 0); mesh.glow = picture('jebena_glow.png', jw + pad, jh + pad, 0);
  mesh.jebena.position.set(31.5, COUNTER + jh / 2, -5); mesh.glow.position.set(31.5, COUNTER + jh / 2, -5.1);
  scene.add(mesh.jebena, mesh.glow);
  puffs = Array.from({ length: 48 }, () => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: texture('steam', 1, 1, 64), transparent: true, depthWrite: false })); m.renderOrder = 4; m.visible = false; scene.add(m); return m; });
  resize(); addEventListener('resize', resize);
}
// Pynt uten kollisjon, fra art/renders/kitchen/layers.json (se art/rooms/kitchen.py).
let decor = [], glows = [], snow;
function decorate() {
  const room = window.ROOM_ART; if (!room) return;
  decor = room.layers.filter(d => READY.has(d.name)).map(d => {
    let m;
    if (d.flat) { m = sprite(d.name, d.x, 0, d.w, d.h, 0); m.rotation.x = -Math.PI / 2; m.position.set(d.x + d.w / 2, d.y, d.z + d.h / 2); m.renderOrder = -8; }
    else m = sprite(d.name, d.x, d.y, d.w, d.h, d.z);
    // Utsikten males før veggen, som har et ekte hull der vinduet er.
    if (d.z < -7) m.renderOrder = -12; else if (!d.flat) m.renderOrder = -9 + (d.z + 7) / 10;
    if (d.swing) { m.geometry.translate(0, -d.h / 2, 0); m.position.y = d.y + d.h; }
    return { ...d, mesh: m };
  });
  if (READY.has('kitchen_glow')) glows = room.glows.map(g => {
    const m = sprite('kitchen_glow', g.x - g.d / 2, g.y - g.d / 2, g.d, g.d, g.z);
    m.material = m.material.clone(); m.material.blending = THREE.AdditiveBlending; m.material.opacity = g.o; m.renderOrder = -.5; return { ...g, mesh: m };
  });
  // Snøfall mellom utsikten og veggen
  const N = 220, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) pos.set([46 + Math.random() * 46, 8 + Math.random() * 36, -22 + Math.random() * 12], i * 3);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  snow = new THREE.Points(g, new THREE.PointsMaterial({ map: texture('steam', 1, 1, 64), color: '#f4f8fa', size: .55, transparent: true, depthWrite: false }));
  snow.renderOrder = -11; scene.add(snow);
}
let wisps = 0;
function liven(dt) {
  if (calm) return;
  const t = performance.now() / 1000;
  decor.forEach(d => {
    if (d.swing) d.mesh.rotation.z = Math.sin(t * .8 + d.x) * .018;
    if (d.steam && (wisps += dt) > .28) { wisps = 0; steam.push({ x: d.x + d.steam[0] + (Math.random() - .5) * 2, y: d.y + d.steam[1], z: d.z + .1, vx: (Math.random() - .5) * .8, vy: 2.2, life: 2.2, slow: .55, size: 1.1 + Math.random() * .8, fade: .28 }); }
  });
  glows.forEach((g, i) => { g.mesh.material.opacity = g.o * (1 + .06 * Math.sin(t * 5 + i * 2) + .04 * Math.sin(t * 11.3 + i)); });
  if (snow) { const a = snow.geometry.attributes.position; for (let i = 0; i < a.count; i++) { let y = a.getY(i) - dt * (1.6 + i % 7 * .22); if (y < 8) y += 36; a.setY(i, y); a.setX(i, a.getX(i) + Math.sin(t * .7 + i) * dt * .5); } a.needsUpdate = true; }
}
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); camera = null; }

const ease = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-rate * dt));
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
function draw(dt) {
  p.scale = ease(p.scale, p.small ? SMALL.h / BIG.h : 1, 12, dt); p.z = ease(p.z, p.zTo, 9, dt);
  p.land = Math.max(0, p.land - dt * 6); injera.squash = Math.max(0, injera.squash - dt * 4);
  animateHero(dt);
  hero.position.set(p.x, p.y, p.z);
  hero.scale.set(p.scale * p.face * (1 + p.land * .05), p.scale * (1 - p.land * .06), p.scale);
  magic = Math.max(0, magic - dt * .8);
  mesh.glow.material.opacity = Math.min(1, .3 + magic); mesh.glow.scale.setScalar(1 + magic * .35);
  // Skygge på nærmeste flate under henne
  const under = [...ledges(), ...(p.y >= COUNTER ? solids().map(o => ({ x: o.x, w: o.w, y: o.y + o.h })) : [])].filter(l => l.y <= p.y + .05 && p.x > l.x && p.x < l.x + l.w).reduce((a, l) => Math.max(a, l.y), 0);
  const fade = Math.max(.15, 1 - (p.y - under) / (body().h * 1.2));
  shadow.position.set(p.x, under + .03, p.z + .05); shadow.scale.set(6 * p.scale, 1.5 * p.scale, 1); shadow.material.opacity = fade; shadow.renderOrder = 0;

  drawers.forEach(d => { d.out = ease(d.out, d.open ? 1 : 0, 9, dt); const z = .1 + d.out * 4; d.front.position.z = z; d.box.scale.z = z - .02; d.box.position.z = z / 2 - .01; });
  lid.moved = ease(lid.moved, lid.open ? 1 : 0, 6, dt);
  mesh.lid.position.set(lid.x + lid.w / 2 + lid.moved * 6.6, 9 + lid.h / 2 + Math.sin(lid.moved * Math.PI) * 4, -2.4 - lid.moved * 2.8);
  mesh.injera.scale.set(1 + injera.squash * .08, 1 - injera.squash * .4, 1); mesh.injera.position.y = 9 + injera.h * (1 - injera.squash * .4) / 2;
  mesh.beans.visible = !won;
  const bob = calm ? 0 : Math.sin(performance.now() / 350);
  loose.forEach((m, i) => { m.visible = !found[i]; m.position.y = looseAt[i][1] + bob * .15; });
  fg.forEach(m => m.material.opacity = ease(m.material.opacity, p.small ? .12 : 1, 6, dt));
  liven(dt);
  steam = steam.filter(q => (q.life -= dt * (q.slow || 1.5)) > 0);
  puffs.forEach((m, i) => { const q = steam[i]; m.visible = !!q; if (q) { q.x += q.vx * dt; q.y += q.vy * dt; m.position.set(q.x, q.y, q.z ?? p.z + .5); m.scale.setScalar(q.slow ? q.size * (3 - q.life) : q.size * (1.6 - q.life * .6)); m.material.opacity = q.slow ? q.fade * Math.min(1, q.life, (2.2 - q.life) * 3) : q.life; } });

  // Kameraet går tett på når hun er liten
  const wide = cam.aspect < 1.3 ? Math.min(1.5, 1.3 / cam.aspect) : 1;
  const height = (p.small ? 14 : 30) * wide, half = height * cam.aspect / 2;
  const tx = half * 2 > ROOM ? ROOM / 2 : Math.max(half - 1, Math.min(ROOM + 1 - half, p.x + p.face * (p.small ? 1.6 : 3)));
  const ty = Math.min(29, Math.max(height * .5 - 3 * (p.small ? .4 : 1), p.y + (p.small ? 3 : 8)));
  // Stående mobil: løft scenen over knappene
  const raise = cam.aspect < 1 ? height * .13 : 0;
  if (!camera) camera = { x: tx, y: ty - raise, h: height };
  camera.x = ease(camera.x, tx, 4, dt); camera.y = ease(camera.y, ty - raise, 5, dt); camera.h = ease(camera.h, height, 4, dt);
  cam.position.set(camera.x, camera.y + camera.h * .05, camera.h / 2 / Math.tan(Math.PI / 12)); cam.lookAt(camera.x, camera.y, 0);
  cam.updateMatrixWorld();
  renderer.render(scene, cam); hud(dt);
}
const v3 = new THREE.Vector3();
let lastSize;
function hud(dt) {
  const n = playing && !won && nearby(), el = $('prompt'); el.hidden = !n;
  if (n) {
    v3.set(n.x, n.y, n.z).project(cam);
    el.style.left = Math.max(90, Math.min(innerWidth - 90, (v3.x + 1) / 2 * innerWidth)) + 'px';
    el.style.top = Math.max(110, (1 - v3.y) / 2 * innerHeight) + 'px';
    const txt = p.small ? 'For tungt som liten' : n.text; if ($('promptText').textContent !== txt) $('promptText').textContent = txt;
    el.classList.toggle('no', p.small);
  }
  const count = `${found.filter(Boolean).length} av ${looseAt.length}`; if ($('count').textContent !== count) $('count').textContent = count;
  if (lastSize !== p.small) { lastSize = p.small; $('size').textContent = p.small ? 'Bli stor' : 'Bli liten'; }
  if (sayTimer > 0 && (sayTimer -= dt) <= 0) $('say').classList.remove('on');
}

/* ---------- Styring ---------- */
const MAP = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'jump', KeyW: 'jump', Space: 'jump', ArrowDown: 'down', KeyS: 'down', KeyE: 'use', Enter: 'use', KeyQ: 'size', ShiftLeft: 'size', ShiftRight: 'size' };
function press(a) {
  if (!playing || won) return;
  if (a === 'jump') p.buffer = .12; else if (a === 'down') { if (p.ground && p.y > 0) p.drop = .2; } else if (a === 'size') changeSize(); else if (a === 'use') use();
  keys[a] = true;
}
function start() {
  if (playing) return;
  playing = true; $('start').hidden = true; $('game').hidden = false; $('stage').focus();
  try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch (e) { audio = null; }
}
function restart() { reset(); camera = null; $('end').hidden = true; $('game').hidden = false; $('say').classList.remove('on'); $('stage').focus(); }
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest && e.target.closest('button') && (e.code === 'Enter' || e.code === 'Space')) return;
  if (e.code === 'KeyR' && playing) return restart();
  if (e.code === 'KeyH' && playing) return hint();
  if (e.code === 'KeyM') return mute();
  const a = MAP[e.code]; if (!a) return;
  e.preventDefault(); if (e.repeat) return;
  if (!playing) return start();
  press(a);
});
addEventListener('keyup', e => { const a = MAP[e.code]; if (a) keys[a] = false; });
addEventListener('blur', () => Object.keys(keys).forEach(k => keys[k] = false));
document.querySelectorAll('[data-key]').forEach(b => {
  const a = b.dataset.key;
  b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch (_) {} press(a); });
  ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(t => b.addEventListener(t, () => keys[a] = false));
  b.addEventListener('contextmenu', e => e.preventDefault());
});
function mute() { muted = !muted; $('mute').textContent = muted ? 'Lyd på' : 'Lyd av'; }
$('go').addEventListener('click', start); $('again').addEventListener('click', restart);
$('restart').addEventListener('click', restart); $('mute').addEventListener('click', () => { mute(); $('stage').focus(); });
$('hint').addEventListener('click', () => { hint(); $('stage').focus(); });
if (matchMedia('(pointer: coarse)').matches) document.body.classList.add('touch');
addEventListener('touchstart', () => document.body.classList.add('touch'), { once: true, passive: true });

/* ---------- Løkke ---------- */
reset();
let ok = true;
try { build(); } catch (e) { ok = false; console.error(e); $('fail').hidden = false; $('go').hidden = true; }
let last = 0, rest = 0;
const STEP = 1 / 120;
function advance(dt) { rest += Math.min(dt, .1); while (rest >= STEP) { step(STEP); rest -= STEP; } }
function frame(t) {
  const dt = Math.min(.1, (t - last) / 1000 || 0); last = t;
  if (!window.jebena.paused) { advance(dt); draw(dt); }
  requestAnimationFrame(frame);
}
// Brukes av testen i game/test.
window.jebena = { paused: false, keys, press, step: () => step(STEP), draw, set: (x, y, small) => Object.assign(p, { x, y, small, vx: 0, vy: 0, ground: true, zTo: y ? -2 : 5.5 }), state: () => ({ ...p, won, time, found: [...found], lid: lid.open, drawers: drawers.map(d => d.open) }) };
if (ok) requestAnimationFrame(frame);
}
