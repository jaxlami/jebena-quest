// Skjæra, englene som følger med, fjærene med ordtak, sjalene og det som lagres mellom hver gang.
'use strict';

/* ---------- Det som huskes ---------- */
const SAVE = (() => {
  const KEY = 'jebena-quest', empty = { beans: {}, feathers: {}, done: {}, shawl: 'white' }; let data = { ...empty };
  try { data = { ...empty, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch (e) { /* uten lagring husker spillet bare til siden lukkes */ }
  const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(data)); } catch (e) { /* samme her */ } };
  return {
    bean(room, i) { const b = data.beans[room] = data.beans[room] || []; if (!b.includes(i)) { b.push(i); keep(); } },
    beans: room => (data.beans[room] || []).length, all: () => Object.values(data.beans).reduce((n, b) => n + b.length, 0),
    feather(room) { data.feathers[room] = true; keep(); }, has: room => !!data.feathers[room], feathers: () => Object.keys(data.feathers).length,
    done(room) { data.done[room] = true; keep(); }, isDone: room => !!data.done[room],
    get shawl() { return data.shawl; }, set shawl(v) { data.shawl = v; keep(); },
  };
})();

const PROVERBS = {
  kitchen: { am: 'ቀስ በቀስ እንቁላል በእግሩ ይሄዳል', no: 'Litt etter litt får egget bein å gå på.', what: 'Den som har tålmodighet, kommer fram.' },
  livingroom: { am: 'ቡና ዳቦ ነው', no: 'Kaffe er brødet vårt.', what: 'Uten kaffe, ingen gjester og ingen prat.' },
  hallway: { am: 'ሰው የዘራውን ያጭዳል', no: 'Man høster det man sår.', what: 'Vær snill mot en skjære, så får du en venn.' },
  veranda: { am: 'ድር ቢያብር አንበሳ ያስር', no: 'Når edderkoppnett går sammen, kan de binde en løve.', what: 'Sammen klarer vi det meste.' },
};

/* ---------- Sjalene ---------- */
const SHAWLS = [
  { id: 'white', name: 'Hvitt sjal', color: '#ffffff', open: () => true },
  { id: 'berbere', name: 'Berbererødt sjal', color: '#ee6a52', open: () => SAVE.has('kitchen') },
  { id: 'gold', name: 'Gyllent sjal', color: '#f7c14d', open: () => SAVE.has('livingroom') },
  { id: 'spruce', name: 'Grangrønt sjal', color: '#74bd94', open: () => SAVE.has('hallway') },
  { id: 'aurora', name: 'Nordlyssjal', color: null, open: () => SAVE.has('veranda') },
  { id: 'dust', name: 'Kaffegull, med gullstøv', color: '#f0a63a', dust: true, open: () => SAVE.all() >= 24 },
];
function makeShawl(THREE, group) {
  const cloth = []; group.traverse(o => { if (o.material && o.material.map && /netela|sail/.test(o.material.map.name)) cloth.push(o.material); });
  const sky = ['#6fe0ae', '#f5cf62', '#f07a68'].map(c => new THREE.Color(c)), tint = new THREE.Color();
  const now = () => SHAWLS.find(s => s.id === SAVE.shawl && s.open()) || SHAWLS[0];
  return {
    now, next() { const list = SHAWLS.filter(s => s.open()), i = list.indexOf(now()); SAVE.shawl = list[(i + 1) % list.length].id; return now(); },
    update(t) {
      const s = now(); if (s.color) tint.set(s.color); else { const k = (t * .35) % 3, i = Math.floor(k); tint.copy(sky[i]).lerp(sky[(i + 1) % 3], k - i); }
      cloth.forEach(m => m.color.copy(tint)); return s;
    },
  };
}

/* ---------- Skjæra ---------- */
// perches: [x, y, dybde]. Hun flyr til neste når jenta kommer for nær, og danser med hvis jenta danser eskista.
function makeBird(THREE, e, perches, size = .78) {
  const group = new THREE.Group(), inner = new THREE.Group(); group.add(inner); e.add(group);
  const part = (name, w, h, x, y, px, py, order) => {   // x, y: nederste venstre hjørne på fuglen. px, py: hengslet
    const g = new THREE.Group(), m = e.paper(e.texture(name), w, h); m.position.set(x + w / 2 - px, y + h / 2 - py, 0); g.position.set(px - 2.6, py, 0); g.add(m); inner.add(g); m.userData.order = order; return g;
  };
  const tail = part('bird_tail', 5.2, 2.2, -4.05, 1.1, .95, 2.3, 0), leg1 = part('bird_leg', 1.1, 1.6, 2.2, 0, 2.7, 1.5, .01), leg2 = part('bird_leg', 1.1, 1.6, 2.9, 0, 3.4, 1.5, .01);
  const jaw = part('bird_jaw', 1.7, .7, 5.35, 3.62, 5.4, 3.95, .02); part('bird', 6.2, 5.8, 0, 0, 0, 0, .03); part('bird_beak', 4, 2.6, 3.55, 2.66, 3.55, 2.66, .04);
  const wing = part('bird_wing', 4.1, 2.9, .2, 1.05, 3.9, 3, .06), sack = part('pouch', 2, 2.3, 6.9, 1.9, 7.9, 4, .05); sack.visible = false;
  const b = { x: perches[0][0], y: perches[0][1], z: perches[0][2], from: null, to: null, t: 0, air: 0, i: 0, face: -1, caw: 0, chat: 5, glad: 0, given: false, pose: '', poseT: 0, dance: 0, wild: true };
  const go = (x, y, z, quick) => { b.from = { x: b.x, y: b.y, z: b.z }; b.to = { x, y, z }; b.t = 0; b.length = Math.max(.7, Math.hypot(x - b.x, y - b.y) / (quick ? 34 : 24)); b.face = Math.sign(x - b.x) || b.face; };
  const caw = happy => { b.caw = happy ? .35 : .5; SOUND.caw(happy); };
  return Object.assign(b, {
    group, sack, go, cawing: caw, strike(pose) { b.pose = pose; b.poseT = .42; }, get flying() { return !!b.to; },
    update(dt, p, dancing) {
      const t = performance.now() / 1000, dx = p.x - b.x, near = Math.abs(dx);
      b.caw = Math.max(0, b.caw - dt); b.poseT = Math.max(0, b.poseT - dt); b.glad = Math.max(0, b.glad - dt);
      if (b.to) {
        b.t += dt / b.length; const k = Math.min(1, b.t), q = k * k * (3 - 2 * k);
        b.x = b.from.x + (b.to.x - b.from.x) * q; b.y = b.from.y + (b.to.y - b.from.y) * q + Math.sin(k * Math.PI) * 4; b.z = b.from.z + (b.to.z - b.from.z) * q;
        if (k >= 1) { b.to = null; }
      } else {
        if (near > 1) b.face = Math.sign(dx);
        if (b.wild && !dancing && !b.given && near < 4.6 * (p.small ? .8 : 1.3) && Math.abs(p.y - b.y) < 9 && Math.abs(p.vx) > .5) { b.i = (b.i + 1) % perches.length; go(...perches[b.i]); caw(false); }
        if (b.wild && (b.chat -= dt) < 0 && near < 22) { b.chat = 9 + Math.random() * 9; caw(b.given); }
      }
      b.dance = Math.max(0, Math.min(1, b.dance + (dancing && !b.to ? dt * 3 : -dt * 3)));
      const fly = b.to ? 1 : 0, beat = t * 2.15 * Math.PI * 2, d = b.dance, lean = b.poseT > 0 ? { left: 1, right: -1 }[b.pose] || 0 : 0, hop = b.poseT > 0 && b.pose === 'jump' ? Math.sin(b.poseT / .42 * Math.PI) * 2.6 : 0;
      group.position.set(b.x, b.y, b.z); group.scale.set(size * (b.face < 0 ? -1 : 1), size, 1);
      group.children[0].children.forEach(g => g.children[0].renderOrder = (b.z > p.z ? 3.6 : -.6) + g.children[0].userData.order);
      inner.rotation.z = (fly * .22) + d * .16 * Math.sin(beat / 2) + lean * .4 * b.face + (e.calm ? 0 : .02 * Math.sin(t * 2)); inner.position.y = hop + d * .5 * Math.abs(Math.sin(beat / 2));
      wing.rotation.z = fly ? 0 : (d || b.poseT > 0 ? -.35 - .35 * Math.sin(beat) : 0) + (b.caw ? -.12 : 0); wing.scale.y = fly ? Math.cos(t * 26) * 1.25 : 1;
      tail.rotation.z = fly * -.12 + .05 * Math.sin(t * 1.7) + (b.caw ? .16 * Math.sin(t * 40) : 0) + d * .25 * Math.sin(beat);
      jaw.rotation.z = b.caw ? -.35 * Math.abs(Math.sin(t * 24)) : 0; leg1.visible = leg2.visible = !fly;
    },
  });
}

/* ---------- Englene følger henne med øynene ---------- */
// eyes: [x, y, bredde] for hvert øye i maleriet
function makeEyes(THREE, e, eyes, z, order) {
  const dots = eyes.map(([x, y, w]) => {
    const white = e.paper(e.texture('eye_white'), w, w); white.position.set(x, y, z); white.renderOrder = order; e.add(white);
    const dot = new THREE.Mesh(new THREE.CircleGeometry(w * .17, 14), new THREE.MeshBasicMaterial({ color: '#1f1719', transparent: true, depthWrite: false })); dot.renderOrder = order + .001; e.add(dot);
    return { x, y, w, white, dot, dx: 0, dy: 0 };
  });
  let blink = 3;
  return (dt, p, glad) => {
    blink -= dt; const shut = glad ? .35 : blink < .13 ? .08 : 1; if (blink < 0) blink = 2.5 + Math.random() * 4;
    dots.forEach(q => {
      const a = p.x - q.x, b = p.y + (p.small ? 2 : 11) - q.y, d = Math.hypot(a, b) || 1;
      q.dx = e.ease(q.dx, a / d * q.w * .2, 5, dt); q.dy = e.ease(q.dy, b / d * q.w * .1, 5, dt); q.dot.position.set(q.x + q.dx, q.y + q.dy * shut, z + .01); q.white.scale.y = shut; q.dot.scale.y = shut;
    });
  };
}
