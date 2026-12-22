// Jebena Quest: motoren. Rommene med gåtene ligger i rooms.js. 1 enhet i spillet er 10 cm.
'use strict';
{
const $ = id => document.getElementById(id);
const READY = new Set(window.READY_ART || []);
const WIDTH = 80, NAMES = { kitchen: 'kjøkkenet', livingroom: 'stua', hallway: 'gangen' };
const BIG = { h: 13, half: 2.1, speed: 15, jump: 4.3, g: 62 };
const SMALL = { h: 2.4, half: .42, speed: 9.5, jump: 3.7, g: 42 };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Tilstand ---------- */
let room, p, time, found, won, playing = false, loading = false, steam = [], camera, safe, after, girl, pot, sway = 0;
function reset() {
  const { x, z } = room.start;
  p = { x, y: 0, vx: 0, vy: 0, face: 1, small: false, ground: true, coyote: 0, buffer: 0, z, zTo: z, scale: 1, walk: 0, land: 0, drop: 0, cut: false, climb: false, gliding: false, busy: 0, carry: false };
  after = null; if (girl) girl.carry(false);
  safe = { x, y: 0, z }; time = 0; won = false; found = room.loose.map(() => false); steam = [];
  if (pot) Object.assign(pot, pot.home);
  room.reset();
}
const body = () => p.small ? SMALL : BIG;
const hits = (x, y, b, s) => x + b.half > s.x && x - b.half < s.x + s.w && y + b.h > s.y && y < s.y + s.h;
// Ting på en benk stopper henne bare når hun er oppe på benken: from er høyden der de begynner å gjelde.
const solidsAt = y => room.solids().filter(s => y >= (s.from || 0) - .01);
const blocked = (x, y, b) => { const [lo, hi] = room.bounds(); return x - b.half < lo || x + b.half > hi || solidsAt(y).some(s => hits(x, y, b, s)); };
const ledges = () => room.ledges().filter(l => !l.small || p.small);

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
const no = text => { say(text); pluck([150, 140], .1); if (p.ground) girl.act('no'); };
// Hun står stille mens hun gjør noe. Selve handlingen skjer midt i bevegelsen.
function act(name, then) { p.busy = girl.act(name); p.vx = 0; after = then && { at: p.busy / 2, then }; }


function puff() {
  magic = 1;
  for (let i = 0; i < 16; i++) steam.push({ x: p.x + (Math.random() - .5) * 3, y: p.y + Math.random() * body().h * .8, vx: (Math.random() - .5) * 6, vy: 2 + Math.random() * 5, life: 1, size: body().h * (.12 + Math.random() * .2) });
}
function changeSize() {
  if (p.busy > 0) return;
  if (!p.small) { if (p.carry) putDown(); p.small = true; puff(); pluck([523, 440, 349, 262]); return; }
  const why = room.noGrow(p); if (why) return no(why);
  // Finn nærmeste sted der hun får plass, inntil tre enheter unna.
  for (let d = 0; d <= 3.01; d += .1) for (const s of [1, -1]) {
    if (!blocked(p.x + d * s, p.y, BIG)) {
      p.x += d * s; p.small = false; p.climb = false; p.vy = Math.min(p.vy, 0); puff(); pluck([262, 349, 440, 523]); return;
    }
  }
  no('Her er det for trangt til å vokse.');
}
// Jebenaen kan bæres rundt i alle rommene når hun er stor.
const potNear = () => pot && !p.small && !p.carry && p.ground && Math.abs(p.x - pot.x) < 3 && Math.abs(p.y - pot.y) < 10;
function putDown() {
  const x = Math.max(2, Math.min(WIDTH - 3, p.x + p.face * 2.6));
  p.carry = false; girl.carry(false); Object.assign(pot, { x, y: p.y, z: p.zTo - .3 }); pluck([262, 220]);
}
function choices() {
  if (p.busy > 0) return null;
  if (p.carry) return room.pour(p) || (p.ground && room.dry(p) ? { put: true, x: p.x + p.face * 2.6, y: p.y + 4, z: p.z, text: 'Sett fra deg jebenaen' } : null);
  return room.nearby(p) || (potNear() ? { take: true, x: pot.x, y: pot.y + 3.6, z: pot.z, text: 'Ta med jebenaen' } : null);
}
function use() {
  const n = choices(); if (!n) return;
  if (p.small) return no('For tungt når du er liten. Voks først.');
  if (Math.abs(n.x - p.x) > .3) p.face = Math.sign(n.x - p.x);
  if (n.take) act('pickup', () => { p.carry = true; girl.carry(true); pluck([330, 392]); });
  else if (n.put) act('putdown', putDown);
  else room.use(n);
}
// Eskista: skuldrene danser, og lamper, klær og strå svinger med.
const TUNE = [262, 330, 349, 392, 494, 392, 349, 330];
function dance() {
  if (!p.ground || p.busy > 0) return;
  if (p.carry) putDown();
  act('dance'); sway = 1; pluck([...TUNE, ...TUNE].slice(0, Math.round(p.busy / .16)), .16, .1);
}

/* ---------- Fysikk ---------- */
const keys = {};
const leap = height => { p.vy = Math.sqrt(2 * body().g * height); p.ground = false; };
function splash() {
  for (let i = 0; i < 14; i++) steam.push({ x: p.x + (Math.random() - .5) * 2, y: .2, z: p.z + .3, vx: (Math.random() - .5) * 9, vy: 3 + Math.random() * 6, life: .8, size: body().h * .05 + Math.random() * .3 });
  Object.assign(p, { x: safe.x, y: safe.y, z: safe.z, zTo: safe.z, vx: 0, vy: 0, ground: true });
  say('Iskaldt vann! Ullsokkene må holde seg tørre.'); pluck([150, 140], .1); girl.act('surprise');
}
function step(dt) {
  if (!playing || won || loading) return;
  time += dt;
  if (p.busy > 0) { p.busy -= dt; p.buffer = 0; if (after && p.busy <= after.at) { const { then } = after; after = null; then(); } }
  const b = body(), dir = p.busy > 0 ? 0 : (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
  const want = dir * b.speed, acc = (p.ground ? 9 : 5) * b.speed * dt;
  p.vx += Math.max(-acc, Math.min(acc, want - p.vx));
  if (dir) p.face = dir;
  p.coyote = p.ground ? .1 : p.coyote - dt; p.buffer -= dt; p.drop -= dt;
  if (p.buffer > 0 && p.coyote > 0) {
    leap(b.jump); p.coyote = 0; p.buffer = 0; p.cut = true; pluck(p.small ? [587] : [294]);
  }
  if (p.cut && !keys.jump && p.vy > 0) { p.vy *= .5; p.cut = false; }

  // Klatring: hold hopp foran noe hun kan klatre i. Slipp for å henge, gå til siden for å slippe taket.
  const rope = p.small && room.climbs().find(c => Math.abs(p.x - c.x) < c.w / 2 && p.y > c.y - 1.5 && p.y < c.top + .3);
  if (rope && !p.climb && keys.jump && p.vy < 8 && !p.ground && p.y < rope.top - 1) { p.climb = true; p.zTo = rope.z; }
  if (p.climb && (!rope || dir || p.ground)) p.climb = false;
  if (p.climb) { p.vx = 0; p.cut = false; p.vy = keys.jump ? 7.5 : keys.down ? -7.5 : 0; }
  else p.vy = Math.max(p.vy - b.g * dt, -45);
  // Som liten bruker hun netelaen som seil: hold hopp mens hun faller.
  p.gliding = p.small && !p.ground && !p.climb && keys.jump && p.vy < 0;
  if (p.gliding) p.vy = Math.max(p.vy, -5);
  room.step(p, dt);
  if (won) return;

  // Sidelengs
  const nx = p.x + p.vx * dt;
  if (blocked(nx, p.y, b)) p.vx = 0; else p.x = nx;

  // Opp og ned
  const was = p.y, wasGround = p.ground; let ny = p.y + p.vy * dt; p.ground = false;
  if (p.vy <= 0) {
    let best = null;
    for (const l of ledges()) if (was >= l.y - .001 && ny <= l.y && p.x + b.half * .6 > l.x && p.x - b.half * .6 < l.x + l.w && !(p.drop > 0 && l.y > 0 && Math.abs(was - l.y) < .3) && (!best || l.y > best.y || (l.y === best.y && best.wet))) best = l;
    for (const s of solidsAt(was)) {
      const top = s.y + s.h;
      if (was >= top - .001 && ny <= top && p.x + b.half > s.x && p.x - b.half < s.x + s.w && (!best || top > best.y)) best = { y: top, z: s.z, bouncy: s.bouncy };
    }
    if (best && best.wet) return splash();
    if (best) {
      ny = best.y; p.zTo = best.z;
      if (best.bouncy && p.small) { leap(best.bouncy); p.cut = false; room.bounced(); pluck([392, 523, 659], .05); }
      else { if (!wasGround && p.vy < -8) p.land = 1; p.vy = 0; p.ground = true; if (room.dry(p)) safe = { x: p.x, y: ny, z: best.z }; }
    }
  } else for (const s of solidsAt(was)) if (hits(p.x, ny, b, s) && was + b.h <= s.y + .001) { ny = s.y - b.h; p.vy = 0; }
  p.y = ny;

  // Løse kaffebønner
  room.loose.forEach(([x, y], i) => {
    if (!found[i] && Math.abs(p.x - x) < b.half + .8 && y > p.y - .8 && y < p.y + b.h + .8) { found[i] = true; pluck([784, 988], .06, .08); }
  });
}
function win() {
  won = true; p.gliding = p.climb = false; Object.keys(keys).forEach(k => keys[k] = false); girl.act('cheer');
  pluck([262, 330, 392, 523, 659, 784], .12);
  const n = found.filter(Boolean).length, s = Math.round(time);
  $('endTitle').textContent = room.won[0]; $('endText').textContent = room.won[1];
  $('score').textContent = `Du brukte ${s >= 60 ? Math.floor(s / 60) + ' min ' : ''}${s % 60} sek og fant ${n} av ${room.loose.length} løse bønner på veien.`;
  $('next').hidden = !room.next; if (room.next) $('next').textContent = `Gå til ${NAMES[room.next]}`;
  $('game').hidden = true; $('end').hidden = false; (room.next ? $('next') : $('again')).focus();
}

/* ---------- Scenen ---------- */
let renderer, scene, cam, hero, stage, loader, cache = {}, loose = [], puffs = [], shadow, decor = [], glows = [], snow, node = {}, wisps = 0;
const heroLoader = new THREE.TextureLoader();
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
const paper = (map, w, h) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map, transparent: true, alphaTest: .01, depthWrite: false }));
// x og y er nederste venstre hjørne. Bildet fyller hele flaten.
function sprite(name, x, y, w, h, z, ppu = 56) {
  const m = paper(texture(name, w, h, ppu), w, h); m.position.set(x + w / 2, y + h / 2, z); stage.add(m); return m;
}
// Boksen bak et bilde, så ting har ekte dybde når kameraet flytter seg.
function box(x, y, w, h, zBack, zFront, topColor, sideColor) {
  const map = READY.has('kitchen_side') ? texture('kitchen_side') : null;
  const side = new THREE.MeshBasicMaterial({ color: sideColor, map }), lid = new THREE.MeshBasicMaterial({ color: topColor, map });
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, zFront - zBack), [side, side, lid, side, side, side]);
  m.position.set(x + w / 2, y + h / 2, (zBack + zFront) / 2); stage.add(m); return m;
}
function flat(name, x, y, w, zBack, zFront) {
  const d = zFront - zBack, m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ map: texture(name, w, d, 24) }));
  m.rotation.x = -Math.PI / 2; m.position.set(x + w / 2, y, (zBack + zFront) / 2); stage.add(m); return m;
}
// Jebenaen lyser opp når hun skifter størrelse. pot er stedet den står nå.
function jebena(x, y, z) {
  const J = RIG.jebena, px = J.height_units / J.size[1], [w, h] = J.size.map(n => n * px), pad = J.glow_padding * 2 * px;
  node.jebena = picture('jebena.png', w, h, 0); node.glow = picture('jebena_glow.png', w + pad, h + pad, 0);
  pot = { x, y, z, h, home: { x, y, z } }; stage.add(node.jebena, node.glow);
}
// Helten er satt sammen av deler som henger i hverandre, se art/hero_rig.js.
const RIG = window.HERO_RIG, HERO_PX = BIG.h / 1395; // 1395 piksler fra hår til såler
const part = {}, pose = {};
function picture(file, w, h, order) {
  const t = heroLoader.load(`art/${file}`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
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
  if (p.climb) { const c = Math.sin(p.y * 2.6); return { body: [0], head: [-8], arm_front: [-128 + 18 * c], arm_back: [-128 - 18 * c], leg_front: [14 * c], leg_back: [-14 * c], netela_tail: [4], braid: [-3], hair_puff: [0], look: 4 }; }
  if (p.gliding) { const f = calm ? 0 : Math.sin(performance.now() / 90); return { body: [5], head: [-6], arm_front: [72 + 5 * f], arm_back: [-96 - 5 * f], leg_front: [14 + 4 * f], leg_back: [22 - 4 * f], netela_tail: [62 + 9 * f], braid: [38 + 6 * f], hair_puff: [8], look: 6 }; }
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
let blink = 2, acting = null;
const LENGTH = { pull: .7, lift: .8, heavy: .8, pickup: .5, putdown: .5, pour: 1.6, dance: 2.6, cheer: 1.2, surprise: .6, no: .5 };
const stand = { holds: false, carry() {}, act(name) { acting = { name, t: 0, of: LENGTH[name] }; return LENGTH[name]; } };

// Enkle positurer for handlingene, til den nye figuren (hero.js) er klar
function actPose({ name, t, of }) {
  const k = Math.sin(Math.PI * Math.min(1, t / of)), b = Math.sin(t * 2 * Math.PI / .32), slow = Math.sin(t * Math.PI / .64);
  const still = { body: [0], head: [0], arm_front: [0], arm_back: [0], leg_front: [0], leg_back: [0], netela_tail: [6 * k], braid: [6 * k], hair_puff: [0], look: 6 };
  return Object.assign(still, {
    pull: { body: [-9 * k], head: [6 * k], arm_front: [-78 * k], arm_back: [-70 * k], leg_front: [-14 * k], leg_back: [8 * k] },
    lift: { body: [-4 * k], head: [-8 * k], arm_front: [-125 * k], arm_back: [-115 * k] },
    heavy: { body: [15 * k, -3 * k], head: [-4 * k], arm_front: [-80 * k], arm_back: [-74 * k], leg_front: [-20 * k], leg_back: [24 * k] },
    pickup: { body: [16 * k, -4 * k], head: [8 * k], arm_front: [-60 * k], arm_back: [-50 * k] },
    putdown: { body: [16 * k, -4 * k], head: [8 * k], arm_front: [-60 * k], arm_back: [-50 * k] },
    pour: { body: [7 * k], head: [10 * k], arm_front: [-85 * Math.min(1, k * 1.6)], arm_back: [10 * k] },
    dance: { body: [3 * slow, 4 * Math.abs(b)], head: [-7 * slow], arm_front: [-34 - 14 * b], arm_back: [34 - 14 * b], leg_front: [5 * slow], leg_back: [-5 * slow], netela_tail: [16 * b], braid: [14 * b], hair_puff: [5 * b] },
    cheer: { body: [0, 14 * Math.abs(b) * k], head: [-9 * k], arm_front: [-150 * k], arm_back: [-140 * k], leg_front: [-8 * k], leg_back: [8 * k] },
    surprise: { body: [-8 * k, 10 * k], head: [-6 * k], arm_front: [-70 * k], arm_back: [60 * k], hair_puff: [-10 * k], look: 0 },
    no: { head: [9 * Math.sin(t * 25) * k], arm_front: [-18 * k], arm_back: [18 * k] },
  }[name]);
}
function animateHero(dt) {
  if (acting && (acting.t += dt) > acting.of) acting = null;
  const moving = p.ground && Math.abs(p.vx) > .5;
  p.walk = moving ? p.walk + dt * (p.small ? 20 : 14) : 0;
  const target = acting && !moving && p.ground ? actPose(acting) : targetPose(moving);
  if (p.carry && !acting) target.arm_front = [-62 + (moving ? 3 * Math.sin(p.walk * 2) : 0)];
  for (const n in target) if (n !== 'look') {
    const now = pose[n] = pose[n] || [0, 0], g = part[n], [hx, hy] = g.userData.home;
    now[0] = ease(now[0], target[n][0], 28, dt); now[1] = ease(now[1], target[n][1] || 0, 28, dt);
    g.rotation.z = -now[0] * Math.PI / 180; g.position.set(hx, hy + now[1] * HERO_PX, g.position.z);
  }
  part.pupils.position.x = part.pupils.userData.home[0] + (target.look - 2) * HERO_PX;
  if ((blink -= dt) < 0) blink = 2 + Math.random() * 3;
  part.lids.visible = blink < .12;
}
// Lagene fra layers.json. order avgjør hva som males først: utsikt, vegg, gulv, ting bak henne, ting foran henne.
function decorate(art) {
  decor = art.layers.filter(d => READY.has(d.name) && d.role !== 'løs').map(d => {
    const m = sprite(d.name, d.x, d.y, d.w, d.h, d.z);
    if (d.flat) { m.rotation.x = -Math.PI / 2; m.position.set(d.x + d.w / 2, d.y, d.z + d.h / 2); m.renderOrder = -9.9 + d.y; }
    else m.renderOrder = d.foreground ? 5 : d.z < -7 ? -12 : d.z === -7 ? -10 : d.z > room.start.z ? 3 + d.z / 100 : -9 + (d.z + 7) / 10;
    if (d.swing) { m.geometry.translate(0, -d.h / 2, 0); m.position.y = d.y + d.h; }
    return node[d.name] = { ...d, mesh: m };
  });
  glows = art.glows.map(g => {
    const own = room.id + '_glow', m = paper(READY.has(own) ? texture(own) : texture('light', 1, 1, 128), g.d, g.d);
    m.position.set(g.x, g.y, g.z); if (g.color) m.material.color.set(g.color);
    m.material.blending = THREE.AdditiveBlending; m.material.opacity = g.o; m.renderOrder = -.5; stage.add(m); return { ...g, mesh: m };
  });
  // Snøfall mellom utsikten og veggen
  const [x0, x1, y0, y1] = room.snow, N = 220, pos = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) pos.set([x0 + Math.random() * (x1 - x0), y0 + Math.random() * (y1 - y0), -22 + Math.random() * 12], i * 3);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  snow = new THREE.Points(g, new THREE.PointsMaterial({ map: texture('steam', 1, 1, 64), color: '#f4f8fa', size: .55, transparent: true, depthWrite: false }));
  snow.renderOrder = -11; stage.add(snow);
}
// Små skyer som driver sakte: damp fra gryta, røyk og snø i trekken.
const wisp = (x, y, z, vx, vy, size, fade) => steam.push({ x, y, z, vx, vy, life: 2.2, slow: .55, size, fade });
function liven(dt) {
  if (calm) return;
  const t = performance.now() / 1000;
  decor.forEach((d, i) => {
    if (d.swing) d.mesh.rotation.z = Math.sin(t * .8 + d.x) * .012 + Math.sin(t * 13 + d.x) * .05 * sway;
    if (d.sway) d.mesh.rotation.z = Math.sin(t * .9 + d.x) * .012 + Math.sin(t * 15 + d.x) * .07 * sway;
    if (d.steam && (wisps += dt) > .28) { wisps = 0; wisp(d.x + d.steam[0] + (Math.random() - .5) * 2, d.y + d.steam[1], d.z + .1, (Math.random() - .5) * .8, 2.2, 1.1 + Math.random() * .8, .28); }
  });
  glows.forEach((g, i) => { g.mesh.material.opacity = g.o * (1 + .06 * Math.sin(t * 5 + i * 2) + .04 * Math.sin(t * 11.3 + i)); });
  const a = snow.geometry.attributes.position, [, , y0, y1] = room.snow;
  for (let i = 0; i < a.count; i++) { let y = a.getY(i) - dt * (1.6 + i % 7 * .22); if (y < y0) y += y1 - y0; a.setY(i, y); a.setX(i, a.getX(i) + Math.sin(t * .7 + i) * dt * .5); }
  a.needsUpdate = true;
}
function build() {
  renderer = new THREE.WebGLRenderer({ canvas: $('stage'), antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  scene = new THREE.Scene(); scene.background = new THREE.Color('#8d5330');
  cam = new THREE.PerspectiveCamera(30, 1, 1, 200);
  buildHero(); girl = stand; addEventListener('resize', resize);
}
// Bygger et rom og rydder bort det forrige, så bare ett rom ligger i minnet.
function enter(id) {
  if (stage) {
    scene.remove(stage);
    stage.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) [].concat(o.material).forEach(m => { if (m.map) m.map.dispose(); m.dispose(); }); });
  }
  cache = {}; node = {}; pot = null; decor = []; glows = []; stage = new THREE.Group(); scene.add(stage);
  const manager = new THREE.LoadingManager(); loader = new THREE.TextureLoader(manager); loading = true; document.body.classList.add('loading');
  manager.onProgress = (_, n, of) => { $('wait').textContent = `Henter rommet: ${n} av ${of} bilder`; };
  manager.onLoad = () => { loading = false; document.body.classList.remove('loading'); };
  room = { bounds: () => [0, WIDTH - 1], solids: () => [], climbs: () => [], noGrow: () => null, dry: () => true, bounced() {}, pour: () => null, step() {}, draw() {}, fade: .12, id, ...ROOMS[id](engine) };
  manager.itemStart('rom');
  decorate(window.ROOM_ART[id]); room.build();
  loose = room.loose.map(([x, y]) => sprite('loose_bean', x - .7, y - .7, 1.4, 1.4, room.looseZ, 80));
  shadow = paper(texture('shadow', 4, 1, 40), 1, 1); stage.add(shadow);
  puffs = Array.from({ length: 64 }, () => { const m = paper(texture('steam', 1, 1, 64), 1, 1); m.renderOrder = 4; m.visible = false; stage.add(m); return m; });
  reset(); resize(); $('goalText').textContent = room.goal;
  manager.itemEnd('rom');
}
function resize() { const w = innerWidth, h = innerHeight; renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); camera = null; }


const ease = (a, b, rate, dt) => a + (b - a) * (1 - Math.exp(-rate * dt));
function draw(dt) {
  p.scale = ease(p.scale, p.small ? SMALL.h / BIG.h : 1, 12, dt); p.z = ease(p.z, p.zTo, 9, dt);
  p.land = Math.max(0, p.land - dt * 6);
  animateHero(dt);
  hero.position.set(p.x, p.y, p.z);
  hero.scale.set(p.scale * p.face * (1 + p.land * .05), p.scale * (1 - p.land * .06), p.scale);
  magic = Math.max(0, magic - dt * .8); sway = Math.max(0, sway - dt * .3);
  if (pot) {
    const held = p.carry && !girl.holds; // til hun får en egen jebena i hånda
    node.jebena.visible = node.glow.visible = !p.carry || held;
    node.jebena.position.set(...(held ? [p.x + p.face * 2.5, p.y + 5.5, p.z + .1] : [pot.x, pot.y + pot.h / 2, pot.z]));
    node.jebena.rotation.z = held && acting && acting.name === 'pour' ? -p.face * .75 * Math.sin(Math.PI * Math.min(1, acting.t / acting.of)) : 0;
    node.jebena.scale.x = held ? p.face : 1; node.jebena.renderOrder = held ? 1.6 : -.1;
    node.glow.position.copy(node.jebena.position).setZ(node.jebena.position.z - .1); node.glow.renderOrder = node.jebena.renderOrder - .05;
  }
  if (node.glow) { node.glow.material.opacity = Math.min(1, .3 + magic); node.glow.scale.setScalar(1 + magic * .35); }
  // Skygge på nærmeste flate under henne
  const under = [...ledges(), ...solidsAt(p.y).map(o => ({ x: o.x, w: o.w, y: o.y + o.h }))].filter(l => l.y <= p.y + .05 && p.x > l.x && p.x < l.x + l.w).reduce((a, l) => Math.max(a, l.y), 0);
  shadow.position.set(p.x, under + .06, p.z + .05); shadow.scale.set(6 * p.scale, 1.5 * p.scale, 1); shadow.material.opacity = Math.max(.15, 1 - (p.y - under) / (body().h * 1.2));

  room.draw(dt);
  const bob = calm ? 0 : Math.sin(performance.now() / 350);
  loose.forEach((m, i) => { m.visible = !found[i]; m.position.y = room.loose[i][1] + bob * .15; });
  decor.forEach(d => { if (d.foreground) d.mesh.material.opacity = ease(d.mesh.material.opacity, p.small ? room.fade : 1, 6, dt); });
  liven(dt);
  steam = steam.filter(q => (q.life -= dt * (q.slow || 1.5)) > 0);
  puffs.forEach((m, i) => { const q = steam[i]; m.visible = !!q; if (q) { q.x += q.vx * dt; q.y += q.vy * dt; m.position.set(q.x, q.y, q.z ?? p.z + .5); m.scale.setScalar(q.slow ? q.size * (3 - q.life) : q.size * (1.6 - q.life * .6)); m.material.opacity = q.slow ? q.fade * Math.min(1, q.life, (2.2 - q.life) * 3) : q.life; } });

  // Kameraet går tett på når hun er liten
  const wide = cam.aspect < 1.3 ? Math.min(1.5, 1.3 / cam.aspect) : 1;
  const height = (p.small ? 14 : 30) * wide, half = height * cam.aspect / 2;
  const tx = half * 2 > WIDTH ? WIDTH / 2 : Math.max(half - 1, Math.min(WIDTH + 1 - half, p.x + p.face * (p.small ? 1.6 : 3)));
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
  const n = playing && !won && choices(), el = $('prompt'); el.hidden = !n;
  if (n) {
    v3.set(n.x, n.y, n.z).project(cam);
    el.style.left = Math.max(90, Math.min(innerWidth - 90, (v3.x + 1) / 2 * innerWidth)) + 'px';
    el.style.top = Math.max(110, (1 - v3.y) / 2 * innerHeight) + 'px';
    const txt = p.small ? 'For tungt som liten' : n.text; if ($('promptText').textContent !== txt) $('promptText').textContent = txt;
    el.classList.toggle('no', p.small);
  }
  const count = `${found.filter(Boolean).length} av ${room.loose.length}`; if ($('count').textContent !== count) $('count').textContent = count;
  if (lastSize !== p.small) { lastSize = p.small; $('size').textContent = p.small ? 'Bli stor' : 'Bli liten'; }
  if (sayTimer > 0 && (sayTimer -= dt) <= 0) $('say').classList.remove('on');
}

/* ---------- Styring ---------- */
const MAP = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'jump', KeyW: 'jump', Space: 'jump', ArrowDown: 'down', KeyS: 'down', KeyE: 'use', Enter: 'use', KeyF: 'dance', KeyQ: 'size', ShiftLeft: 'size', ShiftRight: 'size' };
function press(a) {
  if (!playing || won) return;
  if (a === 'jump') p.buffer = .12; else if (a === 'down') { if (p.ground && p.y > 0) p.drop = .2; } else if (a === 'size') changeSize(); else if (a === 'use') use(); else if (a === 'dance') dance();
  keys[a] = true;
}
function start(id) {
  if (playing || !ok) return;
  if (room.id !== id) enter(id);
  playing = true; $('start').hidden = true; $('game').hidden = false; $('stage').focus();
  try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch (e) { audio = null; }
}
function restart() { reset(); camera = null; $('end').hidden = true; $('game').hidden = false; $('say').classList.remove('on'); $('stage').focus(); }
function go(id) { enter(id); restart(); }
function menu() { playing = false; restart(); $('game').hidden = true; $('start').hidden = false; $('go').focus(); }
const hint = () => say(room.hint(p), 6);
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest && e.target.closest('button') && (e.code === 'Enter' || e.code === 'Space')) return;
  if (e.code === 'KeyR' && playing) return restart();
  if (e.code === 'KeyH' && playing) return hint();
  if (e.code === 'KeyM') return mute();
  const a = MAP[e.code]; if (!a) return;
  e.preventDefault(); if (e.repeat) return;
  if (won) return; if (!playing) return start('kitchen');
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
document.querySelectorAll('[data-room]').forEach(b => b.addEventListener('click', () => start(b.dataset.room)));
$('again').addEventListener('click', restart); $('next').addEventListener('click', () => go(room.next));
$('rooms').addEventListener('click', menu);
$('restart').addEventListener('click', restart); $('mute').addEventListener('click', () => { mute(); $('stage').focus(); });
$('hint').addEventListener('click', () => { hint(); $('stage').focus(); });
if (matchMedia('(pointer: coarse)').matches) document.body.classList.add('touch');
addEventListener('touchstart', () => document.body.classList.add('touch'), { once: true, passive: true });

/* ---------- Løkke ---------- */
const engine = { sprite, box, flat, jebena, say, no, act, pluck, win, wisp, ease, calm, node: name => node[name], glow: i => glows[i], hero: () => p, texture, paper, add: m => stage.add(m) };
let ok = true;
try { build(); enter('kitchen'); } catch (e) { ok = false; console.error(e); document.body.classList.remove('loading'); $('fail').hidden = false; $('pick').hidden = true; }
let last = 0, rest = 0;
const STEP = 1 / 120;
function advance(dt) { rest += Math.min(dt, .1); while (rest >= STEP) { step(STEP); rest -= STEP; } }
function frame(t) {
  const dt = Math.min(.1, (t - last) / 1000 || 0); last = t;
  if (!window.jebena.paused) { advance(dt); draw(dt); }
  requestAnimationFrame(frame);
}
// Brukes av testen i game/test.
window.jebena = { paused: false, keys, press, step: () => step(STEP), tick: dt => room.draw(dt), draw, set: (x, y, small) => Object.assign(p, { x, y, small, vx: 0, vy: 0, ground: true, zTo: y ? -2 : room.start.z }), state: () => ({ ...p, won, time, loading, room: room.id, found: [...found], ...room.state() }) };
if (ok) requestAnimationFrame(frame);
}
