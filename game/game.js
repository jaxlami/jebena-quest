// Jebena Quest: motoren. Rommene med gåtene ligger i rooms.js. 1 enhet i spillet er 10 cm.
'use strict';
{
const $ = id => document.getElementById(id);
const READY = new Set(window.READY_ART || []);
const WIDTH = 80, NAMES = { kitchen: 'kjøkkenet', livingroom: 'stua', hallway: 'gangen', veranda: 'verandaen' };
const BIG = { h: 13, half: 2.1, speed: 15, jump: 4.3, g: 62 };
const SMALL = { h: 2.4, half: .42, speed: 9.5, jump: 3.7, g: 42 };
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- Tilstand ---------- */
let room, p, time, found, won, playing = false, loading = false, steam = [], camera, safe, after, girl, pot, sway = 0, bird, feather = null, shawl, bits = [], stride = 0, card = 0;
function reset() {
  const { x, z } = room.start;
  const small = !!room.start.small;
  p = { x, y: 0, vx: 0, vy: 0, face: 1, small, ground: true, coyote: 0, buffer: 0, z, zTo: z, scale: small ? SMALL.h / BIG.h : 1, lean: 0, hop: 0, drop: 0, cut: false, climb: false, gliding: false, busy: 0, goal: null, carry: false };
  after = null; if (girl) girl.carry(false);
  safe = { x, y: 0, z }; time = 0; won = false; found = room.loose.map(() => false); steam = [];
  if (pot) Object.assign(pot, pot.home);
  room.reset();
  bits.forEach(b => stage.remove(b.mesh)); bits = []; if (feather) stage.remove(feather.mesh); feather = null; card = 0; $('feather').hidden = true;
  if (bird) { stage.remove(bird.group); bird = null; }
  if (room.perches) { bird = makeBird(THREE, engine, room.perches); bird.sack.visible = room.id === 'kitchen'; }
  SOUND.room(room.id); SOUND.size(small); SOUND.wind(0);
}
const body = () => p.small ? SMALL : BIG;
const hits = (x, y, b, s) => x + b.half > s.x && x - b.half < s.x + s.w && y + b.h > s.y && y < s.y + s.h;
// Ting på en benk stopper henne bare når hun er oppe på benken: from er høyden der de begynner å gjelde.
const solidsAt = y => room.solids().filter(s => y >= (s.from || 0) - .01);
const blocked = (x, y, b) => { const [lo, hi] = room.bounds(); return x - b.half < lo || x + b.half > hi || solidsAt(y).some(s => hits(x, y, b, s)); };
const ledges = () => room.ledges().filter(l => !l.small || p.small);

/* ---------- Lyd: se music.js ---------- */
let muted = false;
const pluck = (...a) => SOUND.pluck(...a);

/* ---------- Handlinger ---------- */
let sayTimer = 0, magic = 0;
function say(text, seconds = 2.6) { $('say').textContent = text; $('say').classList.add('on'); sayTimer = seconds; }
const no = text => { say(text); pluck([150, 140], .1); if (p.ground) girl.act('no'); };
// Hun står stille mens hun gjør noe. Selve handlingen skjer midt i bevegelsen.
function act(name, then, opts) { p.busy = girl.act(name, opts); p.vx = 0; after = then && { at: p.busy / 2, then }; }


function puff() {
  magic = 1;
  for (let i = 0; i < 16; i++) steam.push({ x: p.x + (Math.random() - .5) * 3, y: p.y + Math.random() * body().h * .8, vx: (Math.random() - .5) * 6, vy: 2 + Math.random() * 5, life: 1, size: body().h * (.12 + Math.random() * .2) });
}
function changeSize() {
  if (p.busy > 0) return;
  if (!p.small) { if (p.carry) putDown(); p.small = true; puff(); SOUND.size(true); pluck([523, 440, 349, 262]); return; }
  const why = room.noGrow(p); if (why) return no(why);
  // Finn nærmeste sted der hun får plass, inntil tre enheter unna.
  for (let d = 0; d <= 3.01; d += .1) for (const s of [1, -1]) {
    if (!blocked(p.x + d * s, p.y, BIG)) {
      p.x += d * s; p.small = false; p.climb = false; p.vy = Math.min(p.vy, 0); puff(); SOUND.size(false); pluck([262, 349, 440, 523]); return;
    }
  }
  no('Her er det for trangt til å vokse.');
}
// Jebenaen kan bæres rundt i alle rommene når hun er stor.
const HAND = 4.6;
const potNear = () => pot && !p.small && !p.carry && p.ground && Math.abs(p.x - pot.x) < 6 && Math.abs(p.y - pot.y) < 10;
function putDown() {
  const x = Math.max(2, Math.min(WIDTH - 3, p.x + p.face * HAND));
  p.carry = false; girl.carry(false); Object.assign(pot, { x, y: p.y, z: p.zTo - .3 }); pluck([262, 220]);
}
function choices() {
  if (p.busy > 0) return null;
  if (p.carry) return room.pour(p) || (p.ground && room.dry(p) ? { put: true, x: p.x + p.face * HAND, y: p.y + 6, z: p.z, at: [p.x + p.face * 10, 1.2], text: 'Sett fra deg jebenaen' } : null);
  return room.nearby(p) || (potNear() ? { take: true, x: pot.x, y: pot.y + 3.6, z: pot.z, text: 'Ta med jebenaen' } : null);
}
function use() {
  const n = choices(); if (!n) return;
  if (p.small && !n.light) return no('For tungt når du er liten. Voks først.');
  if (Math.abs(n.x - p.x) > .3) p.face = Math.sign(n.x - p.x);
  // Hun tar et lite steg så hånda treffer
  const line = d => { p.goal = Math.max(2, Math.min(WIDTH - 3, n.x - p.face * d)); };
  if (n.take) line(HAND);
  if (n.cup !== undefined) line(n.reach);
  if (n.take) act('pickup', () => { p.carry = true; girl.carry(true); pluck([330, 392]); });
  else if (n.put) act('putdown', putDown);
  else room.use(n);
}
// Eskista: skuldrene danser, og lamper, klær og strå svinger med.
function dance() {
  if (!p.ground || p.busy > 0 || girl.acting === 'dance' || (room.dance && room.dance(p))) return;
  if (p.carry) putDown();
  // Hun kan gå videre midt i dansen
  girl.act('dance'); SOUND.dance();
}
// Skjæra: danser jenta i nærheten, danser fuglen med og gir fra seg en fjær med et ordtak.
function company(dt) {
  if (!bird) return;
  const dancing = girl.acting === 'dance', together = dancing && Math.abs(bird.x - p.x) < (p.small ? 16 : 30);
  bird.update(dt, p, together || room.party);
  if (together && !bird.given && bird.wild && bird.dance >= 1) {
    bird.given = true; bird.cawing(true);
    if (!SAVE.has(room.id)) dropFeather(bird.x, bird.y + 3);
    else say('Skjæra danser med. Fjæra hennes har du allerede.', 3);
  }
  if (feather) {
    feather.t += dt; const m = feather.mesh.position, k = Math.min(1, dt * (.5 + feather.t * .8));
    m.x += (p.x - m.x) * k; m.y += (p.y + body().h * .6 - m.y) * k; m.z = p.z + .6; feather.mesh.rotation.z = Math.sin(feather.t * 4) * .5;
    if (feather.t > .8 && Math.hypot(m.x - p.x, m.y - p.y - body().h * .6) < 1.6) { stage.remove(feather.mesh); feather = null; SAVE.feather(room.id); showProverb(room.id); pluck([523, 659, 784, 1047], .09); }
  }
}
function dropFeather(x, y) { const mesh = paper(texture('feather'), 3.2, 1.6); mesh.position.set(x, y, p.z + .6); mesh.renderOrder = 4.6; stage.add(mesh); feather = { mesh, t: 0 }; }
const proverb = id => { const q = PROVERBS[id], d = document.createElement('div'); [['am', q.am], ['no', q.no], ['what', q.what]].forEach(([k, v]) => { const l = document.createElement('p'); l.className = k; if (k === 'am') l.lang = 'am'; l.textContent = v; d.append(l); }); return d; };
const REWARD = { kitchen: 'berbere', livingroom: 'gold', hallway: 'spruce', veranda: 'aurora' };
function showProverb(id) {
  const won = SHAWLS.find(q => q.id === REWARD[id]); $('featherText').replaceChildren(proverb(id)); $('featherGift').textContent = `Nytt sjal: ${won.name}.`;
  SAVE.shawl = won.id; $('feather').hidden = false; card = 9; menuState();
}
// Småting som kastes ut i lufta: popkorn, noter og gnister.
function toss(name, x, y, z, vx, vy, size, life, g = 20) {
  if (bits.length > 70) return;
  const mesh = paper(texture(name, 1, 1, 128), size, size); mesh.position.set(x, y, z); mesh.renderOrder = 4.5; stage.add(mesh); bits.push({ mesh, vx, vy, life, all: life, g, spin: (Math.random() - .5) * 6 });
}
function flutter(dt) {
  bits = bits.filter(b => {
    b.life -= dt; const m = b.mesh; b.vy -= b.g * dt; m.position.x += b.vx * dt; m.position.y += b.vy * dt; m.rotation.z += b.spin * dt; m.material.opacity = Math.min(1, b.life * 3);
    if (b.g > 15 && m.position.y < .3 && b.vy < 0) { m.position.y = .3; b.vy *= -.35; b.vx *= .6; b.spin *= .5; }
    if (b.life <= 0) { stage.remove(m); m.geometry.dispose(); m.material.dispose(); } return b.life > 0;
  });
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
  if (!loading) company(dt);
  if (!playing || won || loading) return;
  time += dt;
  if (p.busy > 0) { p.busy -= dt; p.buffer = 0; if (p.goal !== null) {
      const to = ease(p.x, p.goal, 9, dt); if (!blocked(to, p.y, body())) p.x = to;
    }
    if (after && p.busy <= after.at) { const { then } = after; after = null; then(); } }
  else p.goal = null;
  const b = body(), dir = p.busy > 0 ? 0 : (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
  const want = dir * b.speed, acc = (p.ground ? 9 : 5) * b.speed * dt;
  p.vx += Math.max(-acc, Math.min(acc, want - p.vx));
  if (dir) p.face = dir;
  if (p.ground && Math.abs(p.vx) > 1 && (stride += Math.abs(p.vx) * dt) > (p.small ? 1.5 : 4.6)) { stride = 0; SOUND.foot(p.small); }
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
  const was = p.y; let ny = p.y + p.vy * dt; p.ground = false;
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
      else { p.vy = 0; p.ground = true; if (room.dry(p)) safe = { x: p.x, y: ny, z: best.z }; }
    }
  } else for (const s of solidsAt(was)) if (hits(p.x, ny, b, s) && was + b.h <= s.y + .001) { ny = s.y - b.h; p.vy = 0; }
  p.y = ny;

  // Løse kaffebønner
  room.loose.forEach(([x, y], i) => {
    if (!found[i] && Math.abs(p.x - x) < b.half + .8 && y > p.y - .8 && y < p.y + b.h + .8) { found[i] = true; SAVE.bean(room.id, i); pluck([784, 988], .06, .08); }
  });
}
function win() {
  won = true; p.gliding = p.climb = false; Object.keys(keys).forEach(k => keys[k] = false); girl.act('cheer'); SAVE.done(room.id); SOUND.stop(); SOUND.wind(0);
  pluck([262, 330, 392, 523, 659, 784], .12);
  const n = found.filter(Boolean).length, s = Math.round(time);
  $('endTitle').textContent = room.won[0]; $('endText').textContent = typeof room.won[1] === 'function' ? room.won[1]() : room.won[1];
  $('score').textContent = `Du brukte ${s >= 60 ? Math.floor(s / 60) + ' min ' : ''}${s % 60} sek og fant ${n} av ${room.loose.length} løse bønner på veien.${SAVE.has(room.id) ? ' Skjæra ga deg en fjær.' : ' Skjæra har fortsatt en fjær å gi bort her. Hun er glad i dans.'}`;
  $('next').hidden = !room.next; if (room.next) $('next').textContent = `Gå til ${NAMES[room.next]}`;
  $('game').hidden = true; $('end').hidden = false; (room.next ? $('next') : $('again')).focus();
}

/* ---------- Scenen ---------- */
let renderer, scene, cam, hero, stage, loader, cache = {}, loose = [], puffs = [], shadow, decor = [], glows = [], snow, node = {}, wisps = 0;
const heroLoader = new THREE.TextureLoader(), fetchPicture = heroLoader.load.bind(heroLoader);
heroLoader.load = (url, ...a) => { const t = fetchPicture(url, ...a); t.name = url; return t; };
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
  node.jebena = picture('jebena.webp', w, h, 0); node.glow = picture('jebena_glow.webp', w + pad, h + pad, 0);
  pot = { x, y, z, h, home: { x, y, z } }; stage.add(node.jebena, node.glow);
}
const RIG = window.HERO_RIG;
function picture(file, w, h, order) {
  const t = heroLoader.load(`art/${file}`); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: .01, depthWrite: false }));
  m.renderOrder = order; return m;
}
// Det nærmeste hun kan være nysgjerrig på: noe hun kan bruke, eller en løs bønne.
function curious() {
  if (won || !playing) return null;
  const eye = p.y + body().h * .8, reach = p.small ? 7 : 13, spots = room.loose.filter((_, i) => !found[i]).map(([x, y]) => ({ x: x - p.x, y: y - eye }));
  const n = choices(); if (n && !n.put) return { x: n.x - p.x, y: n.y - 2 - eye };
  return spots.map(q => ({ ...q, d: Math.hypot(q.x, q.y) })).filter(q => q.d < reach && q.x * p.face > -1).sort((a, b) => a.d - b.d)[0] || null;
}
// Lagene fra layers.json. order avgjør hva som males først: utsikt, vegg, gulv, ting bak henne, ting foran henne.
function decorate(art) {
  decor = art.layers.filter(d => READY.has(d.name) && d.role !== 'løs').map(d => {
    const m = sprite(d.name, d.x, d.y, d.w, d.h, d.z);
    if (d.flat) { m.rotation.x = -Math.PI / 2; m.position.set(d.x + d.w / 2, d.y, d.z + d.h / 2); m.renderOrder = -9.9 + d.y; }
    else m.renderOrder = d.foreground ? 5 : d.z < -7 ? -12 + (d.z + 24) / 100 : d.z === -7 ? -10 : d.z > room.start.z ? 3 + d.z / 100 : -9 + (d.z + 7) / 10;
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
  for (let i = 0; i < N; i++) pos.set([x0 + Math.random() * (x1 - x0), y0 + Math.random() * (y1 - y0), -22 + Math.random() * (room.outdoors ? 30 : 12)], i * 3);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  snow = new THREE.Points(g, new THREE.PointsMaterial({ map: texture('steam', 1, 1, 64), color: '#f4f8fa', size: .55, transparent: true, depthWrite: false }));
  snow.renderOrder = room.outdoors ? 4.4 : -11; stage.add(snow);
}
// Små skyer som driver sakte: damp fra gryta, røyk og snø i trekken.
const wisp = (x, y, z, vx, vy, size, fade) => steam.push({ x, y, z, vx, vy, life: 2.2, slow: .55, size, fade });
function liven(dt) {
  if (calm) return;
  const t = performance.now() / 1000;
  decor.forEach((d, i) => {
    if (d.swing) d.mesh.rotation.z = Math.sin(t * .8 + d.x) * .012 + Math.sin(t * 13 + d.x) * .05 * Math.min(1, sway);
    if (d.sway) d.mesh.rotation.z = Math.sin(t * .9 + d.x) * .012 + Math.sin(t * 15 + d.x) * .07 * sway;
    if (d.steam && (wisps += dt) > .28) { wisps = 0; wisp(d.x + d.steam[0] + (Math.random() - .5) * 2, d.y + d.steam[1], d.z + .1, (Math.random() - .5) * .8, 2.2, 1.1 + Math.random() * .8, .28); }
  });
  glows.forEach((g, i) => { g.mesh.material.opacity = g.o * (1 + .06 * Math.sin(t * 5 + i * 2) + .04 * Math.sin(t * 11.3 + i)); });
  const a = snow.geometry.attributes.position, [, , y0, y1] = room.snow;
  for (let i = 0; i < a.count; i++) { let y = a.getY(i) - dt * (1.6 + i % 7 * .22); if (y < y0) y += y1 - y0; a.setY(i, y); let x = a.getX(i) + Math.sin(t * .7 + i) * dt * .5 - (room.gust || 0) * dt * 26; if (x < room.snow[0]) x += room.snow[1] - room.snow[0]; a.setX(i, x); }
  a.needsUpdate = true;
}
function build() {
  renderer = new THREE.WebGLRenderer({ canvas: $('stage'), antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  scene = new THREE.Scene(); scene.background = new THREE.Color('#8d5330');
  cam = new THREE.PerspectiveCamera(30, 1, 1, 200);
  // Hvordan hun ser ut og beveger seg, ligger i hero.js
  girl = makeHero(THREE, heroLoader, RIG, BIG.h); hero = girl.group; scene.add(hero); shawl = makeShawl(THREE, hero);
  addEventListener('resize', resize);
}
// Bygger et rom og rydder bort det forrige, så bare ett rom ligger i minnet.
function enter(id) {
  if (stage) {
    scene.remove(stage);
    stage.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) [].concat(o.material).forEach(m => { if (m.map) m.map.dispose(); m.dispose(); }); });
  }
  cache = {}; node = {}; pot = null; bird = null; feather = null; bits = []; decor = []; glows = []; stage = new THREE.Group(); scene.add(stage);
  const manager = new THREE.LoadingManager(); loader = new THREE.TextureLoader(manager); loading = true; document.body.classList.add('loading');
  manager.onProgress = (_, n, of) => { $('wait').textContent = `Henter rommet: ${n} av ${of} bilder`; };
  manager.onLoad = () => { loading = false; document.body.classList.remove('loading'); };
  const made = ROOMS[id](engine);
  room = Object.assign(made, { bounds: () => [0, WIDTH - 1], solids: () => [], climbs: () => [], noGrow: () => null, dry: () => true, bounced() {}, pour: () => null, step() {}, draw() {}, fade: .12, id, ...made });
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
  hero.position.set(p.x, p.y + p.hop, p.z); hero.rotation.z = p.lean; hero.scale.set(p.scale * p.face, p.scale, p.scale);
  if (girl.carrying !== p.carry && !girl.busy) girl.carry(p.carry);
  girl.update(dt, { vx: won ? 0 : p.vx, vy: won ? 0 : p.vy, ground: won || p.ground, small: p.small, gliding: p.gliding, climbing: p.climb, look: curious(), calm });
  const wearing = shawl.update(performance.now() / 1000); flutter(dt); if (card > 0 && (card -= dt) <= 0) $('feather').hidden = true;
  if (wearing.dust && !calm && (Math.abs(p.vx) > 2 || !p.ground) && Math.random() < dt * 22) toss('light', p.x, p.y + Math.random() * body().h * .7, p.z - .2, (Math.random() - .5) * 2, 1, body().h * .09, .7, 3);
  magic = Math.max(0, magic - dt * .8); sway = girl.acting === 'dance' ? 1 : Math.max(0, sway - dt);
  if (pot) {
    node.jebena.visible = node.glow.visible = !girl.carrying;
    node.jebena.position.set(pot.x, pot.y + pot.h / 2, pot.z); node.jebena.renderOrder = -.1;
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
  const view = room.view && room.view(p);
  const height = (view ? view.h : p.small ? 12.5 : 30) * wide, half = height * cam.aspect / 2;
  const tx = half * 2 > WIDTH ? WIDTH / 2 : Math.max(half - 1, Math.min(WIDTH + 1 - half, view ? view.x : p.x + p.face * (p.small ? 1.6 : 3)));
  const ty = Math.min(29, Math.max(height * .5 - 3 * (p.small ? .72 : 1), p.y + (p.small ? 2.6 : 8)));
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
  const n = playing && !won && girl.acting !== 'dance' && choices(), el = $('prompt'); el.hidden = !n;
  if (n) {
    v3.set(...(n.at || [n.x, n.y]), n.z).project(cam);
    el.style.left = Math.max(90, Math.min(innerWidth - 90, (v3.x + 1) / 2 * innerWidth)) + 'px';
    el.style.top = Math.max(110, (1 - v3.y) / 2 * innerHeight) + 'px';
    const heavy = p.small && !n.light, txt = heavy ? 'For tungt som liten' : n.text; if ($('promptText').textContent !== txt) $('promptText').textContent = txt;
    el.classList.toggle('no', heavy);
  }
  const count = `${found.filter(Boolean).length} av ${room.loose.length}`; if ($('count').textContent !== count) $('count').textContent = count;
  if (lastSize !== p.small) { lastSize = p.small; $('size').textContent = p.small ? 'Bli stor' : 'Bli liten'; }
  if (sayTimer > 0 && (sayTimer -= dt) <= 0) $('say').classList.remove('on');
}

/* ---------- Styring ---------- */
const MAP = { ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right', ArrowUp: 'jump', KeyW: 'jump', Space: 'jump', ArrowDown: 'down', KeyS: 'down', KeyE: 'use', Enter: 'use', KeyF: 'dance', KeyC: 'shawl', KeyQ: 'size', ShiftLeft: 'size', ShiftRight: 'size' };
function press(a) {
  if (!playing || won) return;
  if (room.input && room.input(a)) return;
  if (a === 'shawl') return changeShawl();
  if (a === 'jump') p.buffer = .12; else if (a === 'down') { if (p.ground && p.y > 0) p.drop = .2; } else if (a === 'size') changeSize(); else if (a === 'use') use(); else if (a === 'dance') dance();
  keys[a] = true;
}
function start(id) {
  if (playing || !ok) return;
  if (room.id !== id) enter(id);
  playing = true; $('start').hidden = true; $('game').hidden = false; $('stage').focus();
  SOUND.init(); SOUND.room(room.id); SOUND.size(p.small); greet();
}
const greet = () => { if (room.greeting) { say(room.greeting, 4.5); if (bird) bird.cawing(false); } };
function restart() { reset(); camera = null; $('end').hidden = true; $('game').hidden = false; $('say').classList.remove('on'); $('stage').focus(); }
function go(id) { enter(id); restart(); greet(); }
function changeShawl() {
  if (SHAWLS.filter(q => q.open()).length < 2) return say('Dans med skjæra, så får du kanskje en gave.');
  say(shawl.next().name); pluck([392, 494]); puff();
}
// Startsiden: hvor mye som er funnet i hvert rom, og fjærene
function menuState() {
  document.querySelectorAll('[data-found]').forEach(el => { const id = el.dataset.found; el.textContent = `${SAVE.beans(id)}/6${SAVE.has(id) ? ' og fjær' : ''}`; });
  const n = SAVE.feathers(); $('album').hidden = !n; $('album').textContent = `Skjæras ordtak (${n} av 4)`; $('shawl').hidden = SHAWLS.filter(q => q.open()).length < 2;
}
function openBook() { $('bookList').replaceChildren(...Object.keys(PROVERBS).filter(id => SAVE.has(id)).map(proverb)); $('book').hidden = false; $('bookClose').focus(); }
function menu() { playing = false; restart(); $('game').hidden = true; $('start').hidden = false; menuState(); SOUND.hush(false); $('go').focus(); }
const hint = () => say(room.hint(p), 6);
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.target.closest && e.target.closest('button') && (e.code === 'Enter' || e.code === 'Space')) return;
  if (e.code === 'KeyR' && playing) return restart();
  if (e.code === 'KeyH' && playing) return hint();
  if (e.code === 'KeyM') return mute();
  if (!$('book').hidden) { if (e.code === 'Escape') $('bookClose').click(); return; }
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
function mute() { muted = !muted; SOUND.mute(muted); $('mute').textContent = muted ? 'Lyd på' : 'Lyd av'; }
document.querySelectorAll('[data-room]').forEach(b => b.addEventListener('click', () => start(b.dataset.room)));
$('again').addEventListener('click', restart); $('next').addEventListener('click', () => go(room.next));
$('rooms').addEventListener('click', menu); $('endRooms').addEventListener('click', menu);
$('shawl').addEventListener('click', () => { if (!won) changeShawl(); $('stage').focus(); });
$('album').addEventListener('click', openBook); $('bookClose').addEventListener('click', () => { $('book').hidden = true; $('album').focus(); });
$('restart').addEventListener('click', restart); $('mute').addEventListener('click', () => { mute(); $('stage').focus(); });
$('hint').addEventListener('click', () => { hint(); $('stage').focus(); });
if (matchMedia('(pointer: coarse)').matches) document.body.classList.add('touch');
addEventListener('touchstart', () => document.body.classList.add('touch'), { once: true, passive: true });

/* ---------- Løkke ---------- */
const engine = { sprite, box, flat, jebena, say, no, act, pluck, win, wisp, ease, calm, node: name => node[name], glow: i => glows[i], hero: () => p, texture, paper, picture, add: m => stage.add(m), drop: m => stage.remove(m), THREE, girl: () => girl, bird: () => bird, toss, dropFeather, showProverb, puff, beats: $('beats') };
let ok = true;
try { build(); enter('kitchen'); menuState(); } catch (e) { ok = false; console.error(e); document.body.classList.remove('loading'); $('fail').hidden = false; $('pick').hidden = true; }
let last = 0, rest = 0;
const STEP = 1 / 120;
function advance(dt) { rest += Math.min(dt, .1); while (rest >= STEP) { step(STEP); rest -= STEP; } }
function frame(t) {
  const dt = Math.min(.1, (t - last) / 1000 || 0); last = t;
  if (!window.jebena.paused) { advance(dt); draw(dt); }
  requestAnimationFrame(frame);
}
// Brukes av testen i game/test.
window.jebena = { paused: false, keys, press, step: () => step(STEP), tick: dt => room.draw(dt), draw, set: (x, y, small) => Object.assign(p, { x, y, small, vx: 0, vy: 0, ground: true, zTo: y ? -2 : room.start.z }), state: () => ({ ...p, won, time, loading, room: room.id, found: [...found], bird: bird && { x: bird.x, y: bird.y, given: bird.given, flying: bird.flying }, feather: SAVE.has(room.id), ...room.state() }) };
if (ok) requestAnimationFrame(frame);
}
