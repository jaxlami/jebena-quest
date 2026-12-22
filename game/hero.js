// Helten: alt hun er og gjør med kroppen. Spillet bestemmer hvor hun er, denne filen hvordan hun ser ut der.
//
//   const girl = makeHero(THREE, loader, HERO_RIG, 13); scene.add(girl.group);
//   girl.update(dt, { vx, vy, ground, small, gliding, climbing, look: {x, y} eller null, calm });
//   girl.act('pour')      spiller en handling og gir lengden i sekunder
//   girl.busy             sant mens hun bør stå i ro
//   girl.carry(true)      jebenaen i hånda
//
// Vinkler er i grader, og positivt er med klokka når hun ser mot høyre. Flytting er i piksler på tegningen.
'use strict';
function makeHero(THREE, loader, RIG, height, path = 'art/') {
  const PX = height / 1395, rad = Math.PI / 180, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t, soft = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const hump = (t, a, b, c, d) => soft((t - a) / (b - a)) * (1 - soft((t - c) / (d - c)));   // opp fra a til b, ned fra c til d
  const group = new THREE.Group(), root = new THREE.Group(); group.add(root);

  /* ---------- Deler ---------- */
  const bone = {}, mesh = {}, info = { root: { pivot: [RIG.center_x, RIG.ground_y], z: 0 } };
  bone.root = root;
  [...RIG.nodes, ...RIG.parts].forEach(q => { info[q.name] = q; bone[q.name] = new THREE.Group(); });
  const zOf = n => { let q = info[n]; while (q && q.z === undefined) q = info[q.parent]; return q ? q.z : 0; };
  const material = file => { const t = loader.load(path + file); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: .01, depthWrite: false, side: THREE.DoubleSide }); };
  const CLOTH = { skirt: 10, netela_tail: 10, braid: 8, sail: 10 };
  const place = q => {
    const g = bone[q.name], from = info[q.parent].pivot;
    g.userData.home = [(q.pivot[0] - from[0]) * PX, (from[1] - q.pivot[1]) * PX];
    g.position.set(...g.userData.home, zOf(q.name) - zOf(q.parent)); bone[q.parent].add(g);
  };
  RIG.nodes.forEach(place); RIG.parts.forEach(place);
  RIG.parts.forEach((q, i) => {
    const [x0, y0, x1, y1] = q.box, n = CLOTH[q.name] || 1;
    const geo = new THREE.PlaneGeometry((x1 - x0) * PX, (y1 - y0) * PX, n, n);
    geo.translate(((x0 + x1) / 2 - q.pivot[0]) * PX, (q.pivot[1] - (y0 + y1) / 2) * PX, 0);
    const m = mesh[q.name] = new THREE.Mesh(geo, material(q.file));
    if (n > 1) { m.userData.rest = geo.attributes.position.array.slice(); m.frustumCulled = false; }
    m.renderOrder = 1 + i * .01; m.visible = !q.hidden; bone[q.name].add(m);
  });
  const order = n => mesh[n].renderOrder;

  const FRONT_ARM = ['arm_front', 'hand_front_relax', 'hand_front_fist', 'hand_front_open', 'fore_front'], base = {}, top = order('braid');
  FRONT_ARM.forEach(q => base[q] = order(q));

  // Jebenaen henger i hanken, bak fingrene og foran ermet
  const J = RIG.jebena, jk = 343 / J.size[1], pot = new THREE.Group(), wrist = info.hand_front_relax.pivot;
  {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(J.size[0] * jk * PX, 343 * PX), material('jebena.webp'));
    m.position.set((J.size[0] / 2 - J.handle[0]) * jk * PX, (J.handle[1] - J.size[1] / 2) * jk * PX, 0);
    m.renderOrder = order('hand_front_relax') - .005; pot.add(m); pot.visible = false;
    pot.position.set(0, -64 * PX, .001); bone.hand_front_fist.add(pot);
  }
  const spout = new THREE.Object3D(); spout.position.set((J.spout[0] - J.handle[0]) * jk * PX, (J.handle[1] - J.spout[1]) * jk * PX, 0); pot.add(spout);
  // Kaffestrålen
  const stream = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 1, 8), new THREE.MeshBasicMaterial({ color: '#4a2413', transparent: true, depthWrite: false, side: THREE.DoubleSide }));
  stream.geometry.translate(0, -.5, 0); stream.renderOrder = order('braid') + .08; stream.visible = false; stream.frustumCulled = false; group.add(stream);
  // Små tegn over hodet
  const marks = RIG.marks.flatMap(q => [0, 1, 2].map(i => {
    const [x0, y0, x1, y1] = q.box, m = new THREE.Mesh(new THREE.PlaneGeometry((x1 - x0) * PX, (y1 - y0) * PX), material(q.file));
    m.renderOrder = 2.5; m.visible = false; group.add(m); return { kind: q.name.slice(5), mesh: m, life: 0 };
  }));
  function mark(kind, x = 150, y = 1330, vx = 0, vy = 90, life = 1.1, size = 1) {
    const m = marks.find(m => m.kind === kind && m.life <= 0); if (m) Object.assign(m, { life, all: life, x, y, vx, vy, size });
  }

  /* ---------- Tilstand ---------- */
  const now = {}, S = { t: 0, phase: 0, idle: 0, habit: null, next: 3.5, wasSmall: false, wasGround: true, air: 0, fall: 0, land: 0, skid: 0, run: 0, sail: 0, blink: 2, act: null, last: '', carry: false, climb: 0, lookX: 0, lookY: 0, vx: 0, beat: -1 };
  const LENGTH = { pull: .75, lift: .85, heavy: 1.1, pickup: .8, putdown: .7, pour: 2.6, dance: 5.6, cheer: 1.9, surprise: .9, no: .9 };
  const LOCK = { pull: 1, lift: 1, heavy: 1, pickup: 1, putdown: 1, pour: 1 };
  // Fjærer for det som henger løst
  const swing = { netela_tail: { k: 70, c: 6 }, braid: { k: 110, c: 7 }, hair_puff: { k: 240, c: 13 }, skirt: { k: 120, c: 9 }, pot: { k: 90, c: 7 } };
  for (const n in swing) Object.assign(swing[n], { a: 0, v: 0 });

  function act(name, opts = {}) {
    if (!LENGTH[name]) return 0;
    S.act = { name, t: 0, ...opts }; S.idle = 0; S.habit = null; S.beat = -1;
    if (name === 'surprise') mark('bang', 170, 1340, 0, 60, .8, 1.15);
    if (name === 'heavy') mark('sweat', 190, 1300, 30, 70, 1);
    return LENGTH[name];
  }

  /* ---------- Positurer ---------- */
  // En positur er { del: [vinkel, x, y] } og ansiktet i face. y er oppover.
  const crouch = (c, P) => { for (const s of ['front', 'back']) { P[`hip_${s}`] = [-40 * c]; P[`leg_${s}`] = [80 * c]; P[`foot_${s}`] = [-40 * c]; } };
  const stand = P => { for (const s of ['front', 'back']) { P[`hip_${s}`] = [0]; P[`leg_${s}`] = [0]; P[`foot_${s}`] = [0]; } };

  function idlePose(P, F, small) {
    const t = S.t, b = Math.sin(t * 2.1);
    stand(P);
    Object.assign(P, { torso: [0, 0, 2 + 2 * b], head: [.8 * Math.sin(t * .9)], arm_front: [3 + 1.5 * b], arm_back: [-4 - 1.5 * b], fore_front: [-9 - 2 * b], fore_back: [-9 - 2 * b] });
    if (small) { P.arm_front[0] += 5; P.arm_back[0] -= 6; }
    const h = S.habit; if (!h) return;
    const q = h.t / h.length, on = hump(q, 0, .16, .82, 1);
    if (h.name === 'look') { const d = Math.sin(q * Math.PI * 2); F.look = [-15 * d * on, 2]; P.head = [-3 * d * on]; F.turn = -10 * d * on; F.brow = [2, 7 * on]; }
    if (h.name === 'tap') { const k = Math.max(0, Math.sin(h.t * 9)) * on; P.foot_front = [-20 * k]; P.arm_front = [mix(3, 34, on)]; P.fore_front = [mix(-9, -84, on)]; P.torso = [-2 * on]; F.look = [6, 6 * on]; F.mouth = 'worry'; F.brow = [-3 * on, 2]; }
    if (h.name === 'hum') { const w = Math.sin(h.t * 3.6); P.torso = [3 * w * on, 7 * w * on]; P.head = [6 * w * on]; F.eyes = on > .5 ? 'happy' : 'open'; P.arm_front = [9 * w * on]; P.arm_back = [9 * w * on]; if (Math.floor(h.t * 1.8) !== h.n) { h.n = Math.floor(h.t * 1.8); if (on > .6) mark('note', 200 + 40 * w, 1290, 34, 110, 1.4, .75); } }
    if (h.name === 'netela') { P.arm_front = [mix(3, -34, on)]; P.fore_front = [mix(-9, -128, on) + 7 * Math.sin(h.t * 11) * on]; P.head = [7 * on]; F.look = [-5 * on, -9 * on]; P.netela = [2.5 * Math.sin(h.t * 11) * on, 0, 5 * on]; }
    if (h.name === 'twirl') { const w = Math.sin(h.t * 4.4); P.torso = [2 * w * on, 10 * w * on]; P.skirt = [5 * w * on, 10 * w * on]; swing.skirt.v += w * 9 * on; P.head = [4 * on]; F.look = [0, -8 * on]; F.mouth = on > .4 ? 'grin' : 'smile'; P.arm_front = [26 * on + 5 * w]; P.arm_back = [-24 * on + 5 * w]; }
    if (h.name === 'wonder') { P.head = [-13 * on]; P.torso = [-4 * on]; F.look = [5 * on, 11 * on]; F.eyes = 'wide'; F.mouth = on > .3 ? 'oh' : 'smile'; F.brow = [9 * on, 11 * on]; P.arm_front = [-10 * on]; P.fore_front = [-24 * on]; P.arm_back = [-18 * on]; P.fore_back = [-34 * on]; F.hands = on > .4 ? 'open' : 'relax'; }
    if (h.name === 'wave') { P.arm_back = [mix(-4, -118, on)]; P.fore_back = [mix(-9, -46, on) + 20 * Math.sin(h.t * 12) * on]; F.handBack = on > .3 ? 'open' : 'relax'; F.mouth = on > .3 ? 'grin' : 'smile'; F.brow = [5 * on, 7 * on]; P.head = [4 * on]; }
    if (h.name === 'tiptoe') { P.foot_front = [30 * on]; P.foot_back = [30 * on]; P.leg_front = [-3 * on]; P.head = [-8 * on]; F.look = [8, 9 * on]; P.arm_front = [14 * on]; P.arm_back = [-16 * on]; F.brow = [6 * on, 8 * on]; }
  }
  function gait(P, F, small, speed) {
    // Stor går rolig med lange, myke steg. Liten piler av gårde med korte, raske.
    const w = S.phase, A = small ? 40 : 27, lift = small ? 74 : 46;
    [['front', w], ['back', w + Math.PI]].forEach(([n, a]) => {
      const s = Math.sin(a), up = Math.max(0, Math.cos(a)), hip = -A * s - (small ? 10 * up : 6 * up), knee = (small ? 10 : 5) + lift * Math.pow(up, 1.3);
      P[`hip_${n}`] = [hip]; P[`leg_${n}`] = [knee];
      P[`foot_${n}`] = [up > .05 ? -(hip + knee) * (1 - up * .75) + 10 * up - 14 * Math.max(0, s) * (1 - up) : -(hip + knee) + (s < -.5 ? (-s - .5) * 38 : 0)];
    });
    const s = Math.sin(w), c2 = Math.cos(2 * w);
    if (small) Object.assign(P, { torso: [9, 2 * s, 0], head: [-7 + 2 * c2], arm_front: [44 * s + 4], arm_back: [-44 * s + 4], fore_front: [-74 - 14 * s], fore_back: [-74 + 14 * s], skirt: [4 * s] });
    else Object.assign(P, { torso: [2.5 + 1.2 * c2, 0, 0], head: [-1.5 + 1.4 * c2, 0, 0], arm_front: [25 * s], arm_back: [-25 * s], fore_front: [-14 + 12 * Math.min(0, s)], fore_back: [-14 - 12 * Math.max(0, s)], skirt: [2 * s] });
    S.hop = small ? 16 * Math.abs(Math.cos(w)) : 5 * Math.abs(Math.cos(w));
    F.look = [6, 0]; if (small) F.brow = [3, 4];
  }
  function airPose(P, F, s) {
    const v = clamp(s.vy / 20, -1, 1), rise = Math.max(0, v), drop = Math.max(0, -v);
    Object.assign(P, {
      torso: [6 * rise - 3 * drop], head: [-9 * rise + 7 * drop],
      arm_front: [mix(-46, -112 * rise + 74 * drop, .7)], fore_front: [-22 - 14 * drop], arm_back: [mix(-60, -140 * rise - 86 * drop, .7)], fore_back: [-16 - 14 * drop],
      hip_front: [-52 + 34 * drop], leg_front: [74 - 40 * drop], foot_front: [14], hip_back: [16 - 26 * drop], leg_back: [34 - 8 * drop], foot_back: [28 - 20 * drop], skirt: [2 * v],
    });
    F.look = [5, 9 * v]; F.brow = [5, 6]; F.hands = 'open'; F.mouth = drop > .75 && S.fall > .45 ? 'oh' : rise > .2 ? 'grin' : 'smile'; if (drop > .75 && S.fall > .45) F.eyes = 'wide';
  }
  function glidePose(P, F) {
    const w = Math.sin(S.t * 2.3), w2 = Math.sin(S.t * 3.1 + 1);
    Object.assign(P, {
      torso: [5 * w], head: [-5 - 4 * w], arm_front: [150 - 5 * w], fore_front: [6], arm_back: [-150 - 5 * w], fore_back: [-6],
      hip_front: [-20 + 11 * w2], leg_front: [32 - 9 * w], foot_front: [22], hip_back: [6 + 11 * w], leg_back: [30 + 9 * w2], foot_back: [24], skirt: [-3 * w],
    });
    F.hands = 'fist'; F.mouth = 'grin'; F.brow = [6, 7]; F.look = [6, -5];
  }
  function climbPose(P, F, s) {
    const w = S.climb, a = Math.sin(w), hang = Math.abs(s.vy) < .3 ? 1 : 0;
    Object.assign(P, {
      torso: [3 * a - 2, 0, 0], head: [-9 + 2 * a], arm_front: [158 + 15 * a], fore_front: [14 + 26 * Math.max(0, -a)], arm_back: [-156 + 15 * a], fore_back: [-14 - 26 * Math.max(0, a)],
      hip_front: [-16 + 20 * a], leg_front: [48 - 24 * a], foot_front: [6], hip_back: [-16 - 20 * a], leg_back: [48 + 24 * a], foot_back: [6], skirt: [2 * a],
    });
    F.hands = 'fist'; F.look = [5, hang ? -3 : 10]; F.mouth = hang ? 'smile' : 'worry'; F.brow = [2, 3];
  }

  const ACTS = {
    pull(P, F, t) {   // tar tak, lener seg bakover og drar
      const g = hump(t, 0, .22, .82, 1), d = hump(t, .22, .55, .75, 1);
      crouch(.42 * g, P); P.hip_back = [-40 * .42 * g + 24 * d]; P.foot_back = [P.foot_back[0] - 24 * d];
      Object.assign(P, { torso: [mix(20, -17, d) * g, -26 * d], head: [-8 * g + 14 * d], arm_front: [mix(-78, -58, d) * g], fore_front: [mix(-6, -34, d) * g], arm_back: [mix(-84, -62, d) * g], fore_back: [mix(-6, -34, d) * g] });
      F.hands = g > .3 ? 'fist' : 'relax'; F.mouth = d > .2 ? 'strain' : 'smile'; F.brow = [-7 * d, -5 * d]; F.look = [9, -5];
    },
    lift(P, F, t) {
      const g = hump(t, 0, .25, .85, 1), u = soft((t - .25) / .4);
      crouch(.5 * g * (1 - u), P);
      Object.assign(P, { torso: [mix(22, -7, u) * g], head: [mix(6, -9, u) * g], arm_front: [mix(-52, -128, u) * g], fore_front: [-20 * g], arm_back: [mix(-58, -134, u) * g], fore_back: [-20 * g] });
      F.hands = g > .3 ? 'fist' : 'relax'; F.mouth = u < .75 && g > .3 ? 'strain' : 'grin'; F.brow = [mix(-6, 6, u), mix(-4, 8, u)]; F.look = [8, mix(-8, 9, u)];
    },
    heavy(P, F, t) {   // tar i alt hun kan, uten at det rikker seg
      const g = hump(t, 0, .18, .8, 1), sh = Math.sin(S.t * 48) * 2.2 * g;
      crouch(.55 * g, P);
      Object.assign(P, { torso: [-15 * g + sh * .4, sh], head: [9 * g + sh], arm_front: [-70 * g + sh], fore_front: [-12 * g], arm_back: [-76 * g + sh], fore_back: [-12 * g] });
      F.hands = g > .3 ? 'fist' : 'relax'; F.mouth = t < .8 ? 'strain' : 'worry'; F.eyes = t > .25 && t < .8 ? 'closed' : 'open'; F.brow = [-9 * g, -7 * g]; F.look = [8, -7];
    },
    pickup(P, F, t, a) { reach(P, F, hump(t, 0, .42, .55, 1)); if (t > .48 && !a.done) { a.done = 1; S.carry = true; } if (t > .6) { F.mouth = 'grin'; F.eyes = 'happy'; } },
    putdown(P, F, t, a) { reach(P, F, hump(t, 0, .45, .55, 1)); if (t > .5 && !a.done) { a.done = 1; S.carry = false; } },
    pour(P, F, t, a) {   // løfter kanna høyt, slik det skal gjøres
      const u = hump(t, 0, .2, .84, 1), tip = hump(t, .2, .34, .76, .88), high = hump(t, .34, .6, .66, .8);
      Object.assign(P, { torso: [mix(4, -4, high) * u], head: [9 * u], arm_front: [mix(-24, mix(-66, -92, high), u)], fore_front: [mix(-58, -36, u)], arm_back: [mix(-4, 28, u)], fore_back: [mix(-9, 62, u)] });
      a.tip = 58 * tip; a.pour = t > .3 && t < .8 ? 1 : 0;
      F.look = [9, -11 * u]; F.brow = [3 * u, 4 * u]; F.mouth = t > .84 ? 'grin' : 'smile'; F.eyes = t > .86 ? 'happy' : 'open';
      if (t > .86 && !a.love) { a.love = 1; mark('heart', 190, 1290, 20, 110, 1.4, .85); }
    },
    dance(P, F, t, a) {   // eskista: skuldrene leder, resten følger etter
      const T = a.t, on = hump(t, 0, .06, .93, 1), beat = T * 2.15, w = beat * Math.PI * 2, sn = v => Math.sign(Math.sin(v)) * Math.pow(Math.abs(Math.sin(v)), .55);
      const half = Math.floor(beat / 4) % 2, pop = sn(w), fast = half ? sn(w * 2) : pop, sway = Math.sin(w / 2);
      crouch((.16 + .1 * Math.abs(Math.sin(w / 2))) * on, P); P.hip_front[0] -= 5 * sway * on; P.hip_back[0] -= 5 * sway * on;
      Object.assign(P, {
        torso: [(3 * fast + 3 * sway) * on, (9 * fast) * on, 0], netela: [3 * fast * on, 5 * fast * on, 6 * Math.abs(fast) * on], skirt: [4 * sway * on, 8 * sway * on],
        head: [(-4 * fast - 5 * sway) * on, -9 * fast * on, 0],
        arm_front: [mix(3, 40, on) + 9 * fast * on, -9 * fast * on, 17 * fast * on], fore_front: [mix(-9, -96, on)],
        arm_back: [mix(-4, -42, on) + 9 * fast * on, -9 * fast * on, -17 * fast * on], fore_back: [mix(-9, 98, on)],
      });
      if (half) { P.arm_front = [mix(3, -58, on) + 10 * fast, -9 * fast * on, 17 * fast * on]; P.fore_front = [-62 * on]; P.arm_back = [mix(-4, -66, on) + 10 * fast, 0, -17 * fast * on]; P.fore_back = [-58 * on]; F.hands = 'open'; }
      F.mouth = 'grin'; F.eyes = Math.floor(beat / 2) % 3 === 2 ? 'happy' : 'open'; F.brow = [4 + 3 * fast, 5 - 3 * fast]; F.look = [8 * sway, 0]; F.turn = 6 * sway;
      if (Math.floor(beat) !== S.beat) { S.beat = Math.floor(beat); if (S.beat % 2 === 0 && on > .5) mark('note', S.beat % 4 ? 210 : -250, 1230, S.beat % 4 ? 45 : -45, 130, 1.3, .85); }
    },
    cheer(P, F, t, a) {
      const j = Math.abs(Math.sin(t * Math.PI * 3)), on = hump(t, 0, .1, .9, 1); S.hop = 62 * j * on; crouch(.3 * (1 - j) * on, P);
      Object.assign(P, { torso: [-3 * on], head: [-6 * on], arm_front: [(146 - 16 * j) * on], fore_front: [(14 + 24 * (1 - j)) * on], arm_back: [(-158 + 16 * j) * on], fore_back: [(-14 - 24 * (1 - j)) * on] });
      if (S.carry) P.arm_front = [-30];
      F.mouth = 'grin'; F.eyes = t > .15 && t < .8 ? 'happy' : 'open'; F.brow = [8, 9]; F.hands = 'open';
      if (!a.h && t > .2) { a.h = 1; mark('heart', 190, 1330, 30, 130, 1.4); mark('heart', -230, 1240, -30, 110, 1.2, .7); }
    },
    surprise(P, F, t) {
      const on = hump(t, 0, .1, .55, 1); S.hop = 70 * hump(t, 0, .14, .16, .36);
      crouch(.25 * hump(t, .3, .42, .5, .9), P);
      Object.assign(P, { torso: [-9 * on], head: [-4 * on], arm_front: [44 * on], fore_front: [-62 * on], arm_back: [-72 * on], fore_back: [-46 * on] });
      F.eyes = 'wide'; F.mouth = 'oh'; F.brow = [14 * on, 14 * on]; F.hands = 'open'; F.look = [4, 0]; F.tiny = 1;
    },
    no(P, F, t) {
      const on = hump(t, 0, .15, .8, 1), w = Math.sin(t * Math.PI * 6);
      Object.assign(P, { head: [3 * w * on], torso: [0], arm_front: [18 * on], fore_front: [-52 * on], arm_back: [-22 * on], fore_back: [-50 * on] });
      F.turn = 13 * w * on; F.look = [9 * w * on, -2]; F.mouth = 'worry'; F.brow = [-4 * on, 6 * on]; F.hands = on > .4 ? 'open' : 'relax';
    },
  };
  function reach(P, F, g) {
    crouch(.5 * g, P);
    Object.assign(P, { torso: [24 * g], head: [2 * g], arm_front: [mix(-24, -50, g)], fore_front: [mix(-50, -8, g)], arm_back: [mix(-4, -34, g)], fore_back: [-20 * g] });
    F.look = [9, -10 * g]; F.mouth = 'smile'; F.brow = [3 * g, 4 * g]; F.hands = g > .5 ? 'fist' : 'relax';
  }

  const HABITS = { big: ['look', 'twirl', 'hum', 'netela', 'tap', 'wave'], small: ['wonder', 'look', 'tiptoe', 'hum', 'wave', 'wonder', 'tap'] };
  function habits(dt, small) {
    S.idle += dt;
    if (S.habit) { if ((S.habit.t += dt) > S.habit.length) { S.habit = null; S.next = S.idle + 1.8 + Math.random() * 2.6; } return; }
    if (S.idle < S.next) return;
    let list = HABITS[small ? 'small' : 'big'].filter(n => n !== S.last); if (S.carry) list = list.filter(n => ['look', 'hum', 'wonder', 'tiptoe', 'wave'].includes(n));
    const name = S.last = list[Math.floor(Math.random() * list.length)];
    S.habit = { name, t: 0, length: { look: 2.6, twirl: 2.9, hum: 3.6, netela: 1.9, tap: 2.4, wonder: 2.8, wave: 1.9, tiptoe: 1.9 }[name] };
  }

  /* ---------- Tegn ett bilde ---------- */
  const v = new THREE.Vector3(), inv = new THREE.Matrix4();
  function update(dt, s) {
    dt = Math.min(dt, .1); S.t += dt;
    const face = group.scale.x < 0 ? -1 : 1, fwd = s.vx * face, small = !!s.small, moving = s.ground && Math.abs(s.vx) > .5, P = {}, F = { eyes: 'open', mouth: 'smile', brow: [0, 0], look: [3, 0], turn: 0, hands: 'relax' };
    S.hop = 0;
    if (small !== S.wasSmall) { S.wasSmall = small; S.flash = .75; S.habit = null; S.idle = 0; S.next = 3; }
    if (s.ground && !S.wasGround) { S.land = clamp(S.fall * 1.7, .25, 1); }
    S.fall = !s.ground && s.vy < 0 && !s.gliding && !s.climbing ? S.fall + dt : s.ground ? 0 : S.fall * .9; S.wasGround = s.ground;
    S.land = Math.max(0, S.land - dt * 4.2); S.skid = clamp(S.skid + (moving && fwd < -1 ? 9 : -6) * dt, 0, 1);
    S.run = clamp(S.run + (moving ? 9 : -9) * dt, 0, 1);
    if (moving && fwd > 0) S.phase += dt * clamp(Math.abs(s.vx) / (small ? 1.5 : 6.7), small ? .6 : .35, small ? 3.7 : 2.4) * Math.PI * 2;
    if (!moving && S.run < .05) S.phase = 0;
    if (s.climbing) S.climb += s.vy * dt * (small ? 4.6 : 1.1);
    if (S.act) {
      S.act.t += dt; const a = S.act;
      if (a.t >= LENGTH[a.name] || (!LOCK[a.name] && a.name !== 'surprise' && (moving || !s.ground) && a.t > .15)) { S.act = null; S.idle = 0; S.next = 3; }
    }
    if (moving || !s.ground || s.climbing || S.act) { S.idle = 0; S.habit = null; S.next = 3 + Math.random() * 1.5; } else if (!s.calm) habits(dt, small);

    if (s.climbing) climbPose(P, F, s); else if (s.gliding) glidePose(P, F); else if (!s.ground) airPose(P, F, s); else if (moving) gait(P, F, small, Math.abs(s.vx)); else idlePose(P, F, small);
    if (S.skid > .05 && s.ground) {   // bremser når hun snur
      const k = soft(S.skid); crouch(.35 * k, P); P.hip_front = [-46 * k]; P.leg_front = [22 * k]; P.foot_front = [6 * k];
      P.torso = [-15 * k]; P.head = [9 * k]; P.arm_front = [40 * k]; P.arm_back = [-64 * k]; F.mouth = 'oh'; F.brow = [7, 8]; F.hands = 'open';
    }
    if (S.land > 0 && s.ground && !S.act) { const k = Math.sin(S.land * Math.PI / 2) * (moving ? .35 : 1); if (!moving) crouch(.62 * k, P); P.torso = [(P.torso ? P.torso[0] : 0) + 12 * k]; P.arm_front = [mix(P.arm_front[0], 42, k)]; P.arm_back = [mix(P.arm_back[0], -46, k)]; if (k > .75 && S.land > .6) F.eyes = 'closed'; }
    if (S.carry && !(S.act && ['pickup', 'putdown', 'pour', 'cheer'].includes(S.act.name))) {   // bærer kanna foran seg
      const sway = moving ? 3 * Math.sin(S.phase * 2) : 0, up = s.climbing || s.gliding;
      if (!up) { P.arm_front = [-24 + sway]; P.fore_front = [-52 - sway]; } if (!moving && s.ground && !S.habit) { P.arm_back = [-30]; P.fore_back = [-50]; }
    }
    if (S.act) { const a = S.act; ACTS[a.name](P, F, a.t / LENGTH[a.name], a); }
    if (S.flash > 0) { S.flash -= dt; if (!S.act) { const k = hump(1 - S.flash / .75, 0, .12, .6, 1); F.eyes = small ? 'wide' : 'open'; F.mouth = small ? 'oh' : 'grin'; F.brow = [10 * k, 11 * k]; F.hands = 'open'; if (s.ground && !moving) { P.arm_front = [mix(3, small ? 66 : 30, k)]; P.arm_back = [mix(-4, small ? -82 : -36, k)]; P.head = [(small ? 6 : -8) * k]; } } }
    if (s.look && !S.act && !S.habit) { const d = Math.hypot(s.look.x, s.look.y) || 1; F.look = [clamp(s.look.x * face / d * 13, -13, 13), clamp(s.look.y / d * 11, -11, 11)]; P.head = [(P.head ? P.head[0] : 0) - clamp(s.look.y / d * 8, -8, 8)]; F.brow = [F.brow[0] + 3, F.brow[1] + 4]; }

    // Mykt mot målet. Løping følger tettere enn hvile.
    const rate = S.act && S.act.name === 'dance' ? 34 : small && moving ? 40 : 22, k = 1 - Math.exp(-rate * dt);
    for (const n in bone) {
      if (n === 'root' || swing[n] && n !== 'skirt') continue;
      const T = P[n] || [0, 0, 0], a = now[n] = now[n] || [0, 0, 0]; for (let i = 0; i < 3; i++) a[i] += ((T[i] || 0) - a[i]) * k;
    }
    const L = now.look = now.look || [3, 0, 0, 0, 0], kk = 1 - Math.exp(-14 * dt);
    [F.look[0], F.look[1], F.turn, F.brow[0], F.brow[1]].forEach((x, i) => L[i] += (x - L[i]) * kk);

    // Ting som henger, svinger etter
    const ax = clamp((fwd - S.vx) / Math.max(dt, .004), -160, 160) / (small ? 9.5 : 15); S.vx = fwd;
    const lag = clamp(fwd / (small ? 9.5 : 15), -1, 1), vy = clamp(s.vy / 20, -1, 1), lean = now.torso[0] + (now.body ? now.body[0] : 0);
    const rest = { netela_tail: lag * 17 + vy * 14 - lean * .7 - (s.gliding ? 14 : 0), braid: lag * 13 + vy * 12 - lean * .8 - now.head[0] * .8, hair_puff: lag * 2 - now.head[0] * .3, skirt: lag * 3.5, pot: 0 };
    const kick = { netela_tail: 1.6, braid: 1.8, hair_puff: 1.2, skirt: .9, pot: 1.1 }, sub = Math.ceil(dt / .012), h = dt / sub;
    for (const n in swing) { const q = swing[n]; for (let i = 0; i < sub; i++) { q.v += (-q.k * (q.a - rest[n]) - q.c * q.v + ax * kick[n] * 9) * h; q.a += q.v * h; } q.a = clamp(q.a, -60, 60); }
    if (S.run > .1 && !s.calm) { swing.braid.v += Math.sin(S.phase * 2) * 60 * dt; swing.hair_puff.v += Math.sin(S.phase * 2) * 70 * dt; swing.netela_tail.v += Math.sin(S.phase * 2) * 60 * dt; }

    for (const n in bone) if (n !== 'root') {
      const a = now[n] || [0, 0, 0], [hx, hy] = bone[n].userData.home, extra = swing[n] && n !== 'skirt' ? swing[n].a : 0;
      bone[n].rotation.z = -(a[0] + extra) * rad; bone[n].position.x = hx + a[1] * PX; bone[n].position.y = hy + a[2] * PX;
    }
    const sway = Math.sin(S.t * 1.7) * (s.calm ? 0 : 1);
    bend('skirt', (swing.skirt.a * 2.2) * 1.4 + 3 * sway, clamp(-s.vy / 24, 0, 1) * (s.ground ? 0 : 1), moving ? S.phase : S.t * 1.2, moving ? 5 : 1.5);
    bend('netela_tail', swing.netela_tail.a * -1.9 + 4 * sway, 0, S.t * 3 + S.phase, 4 + 7 * S.run);
    bend('braid', swing.braid.a * -.9, 0, S.t * 2, 1.5);

    // Som liten har hun litt større hode, så uttrykkene synes selv når hun er bitte liten
    now.big = mix(now.big || 1, small ? 1.2 : 1, 1 - Math.exp(-9 * dt)); bone.head.scale.set(now.big, now.big, 1);

    // Ansiktet
    bone.face.position.x += L[2] * PX; bone.pupils.position.x += (L[0] - 2) * PX * .8; bone.pupils.position.y += L[1] * PX * .55;
    bone.brow_near.position.y += L[3] * PX; bone.brow_far.position.y += L[4] * PX; bone.brow_near.rotation.z = L[3] < 0 ? L[3] * 1.6 * rad : 0; bone.brow_far.rotation.z = L[4] < 0 ? -L[4] * 1.6 * rad : 0;
    if ((S.blink -= dt) < 0) S.blink = 1.6 + Math.random() * 3.4;
    const shut = F.eyes === 'closed' || (S.blink < .11 && F.eyes !== 'happy' && F.eyes !== 'wide'), happy = F.eyes === 'happy';
    mesh.lids.visible = shut; mesh.lids_happy.visible = happy;
    // Lokkene dekker øynene, og strekene over dem må vekk når øynene er lukket.
    const wide = F.eyes === 'wide' ? 1 : 0; now.wide = mix(now.wide || 0, wide, kk);
    bone.eyes.scale.y = 1 + .07 * now.wide; bone.pupils.scale.setScalar(1 - .16 * now.wide * (F.tiny ? 1.6 : 1));
    for (const m of ['smile', 'grin', 'oh', 'worry', 'strain']) mesh[`mouth_${m}`].visible = m === F.mouth;
    for (const side of ['front', 'back']) { let hnd = side === 'back' && F.handBack || F.hands; if (side === 'front' && S.carry) hnd = 'fist'; for (const q of ['relax', 'fist', 'open']) mesh[`hand_${side}_${q}`].visible = q === hnd; }

    // En løftet arm må foran hodet og sjalet, ellers forsvinner den bak håret
    const above = Math.abs(now.arm_front[0]) > 100;
    if (above !== S.above) { S.above = above; for (const q of FRONT_ARM) mesh[q].renderOrder = base[q] + (above ? top - base.arm_front + .001 : 0); }

    // Seilet
    S.sail = clamp(S.sail + (s.gliding ? 7 : -9) * dt, 0, 1); const sl = soft(S.sail);
    mesh.sail.visible = S.sail > .02; mesh.netela_tail.visible = S.sail < .5;
    bone.sail.scale.set(mix(.25, 1, sl), mix(.1, 1, sl) * (1 + .03 * Math.sin(S.t * 5)), 1); bone.sail.position.y -= 142 * PX; bone.sail.rotation.z = -now.torso[0] * -.4 * rad;
    if (mesh.sail.visible) bend('sail', 0, 0, S.t * 5, 5);

    // Den laveste sålen står på gulvet, så føttene aldri svever eller synker
    const low = side => {
      const px = [info[`hip_${side}`].pivot, info[`leg_${side}`].pivot, info[`foot_${side}`].pivot], a1 = now[`hip_${side}`][0] * rad, a2 = a1 + now[`leg_${side}`][0] * rad, a3 = a2 + now[`foot_${side}`][0] * rad;
      const y = px[0][1] + (px[1][1] - px[0][1]) * Math.cos(a1) + (px[1][0] - px[0][0]) * Math.sin(a1) + (px[2][1] - px[1][1]) * Math.cos(a2) + (px[2][0] - px[1][0]) * Math.sin(a2);
      return Math.max(...[[-44, 82], [30, 84], [106, 78]].map(([x, d]) => y + d * Math.cos(a3) + x * Math.sin(a3)));
    };
    const lowest = Math.max(low('front'), low('back')) - RIG.ground_y;
    S.fit = s.ground ? mix(S.fit === undefined ? lowest : S.fit, lowest, 1 - Math.exp(-60 * dt)) : mix(S.fit || 0, 0, k);
    S.hopNow = mix(S.hopNow || 0, S.hop, 1 - Math.exp(-40 * dt)); root.position.y = (S.fit + S.hopNow) * PX;

    // Jebenaen holder seg loddrett i hånda
    pot.visible = S.carry;
    if (S.carry) { const tip = S.act && S.act.tip || 0; now.tip = mix(now.tip || 0, tip, 1 - Math.exp(-16 * dt)); const sum = ['torso', 'arm_front', 'fore_front', 'hand_front_fist', 'body'].reduce((q, n) => q + (now[n] ? now[n][0] : 0), 0); pot.rotation.z = (sum - now.tip - swing.pot.a * .5) * rad; }
    group.updateMatrixWorld(true);
    stream.visible = !!(S.carry && S.act && S.act.pour);
    if (stream.visible) {
      const a = S.act; spout.getWorldPosition(v); inv.copy(group.matrixWorld).invert(); const floor = a.y === undefined ? 1.3 / Math.abs(group.scale.y) : (a.y - group.position.y) / Math.abs(group.scale.y);
      v.applyMatrix4(inv); a.long = mix(a.long || 0, 1, 1 - Math.exp(-14 * dt)); stream.position.set(v.x, v.y, v.z + .01); stream.scale.set(1, Math.max(.1, (v.y - floor) * a.long), 1);
      const q = stream.geometry.attributes.position; for (let i = 0; i < q.count; i++) { const y = -q.getY(i); q.setX(i, (i % 2 ? 1 : -1) * (.085 - .03 * y + .012 * Math.sin(y * 16 - S.t * 40)) + .1 * Math.sqrt(y)); } q.needsUpdate = true;
    }
    marks.forEach(m => {
      if ((m.life -= dt) <= 0) { m.mesh.visible = false; return; }
      const q = 1 - m.life / m.all; m.x += m.vx * dt; m.y += m.vy * dt * (1 - q * .6); m.mesh.visible = true; m.mesh.position.set(m.x * PX, m.y * PX, .4); m.mesh.scale.set(m.size * face * soft(q * 7) * (small ? 1.5 : 1), m.size * soft(q * 7) * (small ? 1.5 : 1), 1);
      m.mesh.rotation.z = Math.sin(q * 9) * .14; m.mesh.material.opacity = Math.min(1, (1 - q) * 3.5);
    });
  }
  // Stoffet bøyer seg mer jo lenger ned det henger. puff løfter kantene når hun faller.
  function bend(n, amount, puff, phase, wave) {
    const m = mesh[n], q = m.geometry.attributes.position, r = m.userData.rest, up = n === 'sail', len = (info[n].box[3] - info[n].box[1]) * PX;
    for (let i = 0; i < q.count; i++) {
      const x = r[i * 3], y = r[i * 3 + 1], d = clamp((up ? y : -y) / len, 0, 1), d2 = d * d;
      q.array[i * 3] = x * (1 + .16 * puff * d) - amount * PX * d2 * 1.6 + Math.sin(phase + d * 4) * wave * PX * d;
      q.array[i * 3 + 1] = y + (Math.sin(phase * 1.3 + x * 1.1) * wave * .7 * d2 + 46 * puff * d2 * (Math.abs(x) / (len || 1)) * 2) * PX;
    }
    q.needsUpdate = true;
  }

  const api = {
    group, update, act, mark, holds: true,   // hun tegner selv jebenaen i hånda
    carry(on) { S.carry = !!on; },
    get carrying() { return S.carry; },
    get busy() { return !!(S.act && LOCK[S.act.name]); },
    get acting() { return S.act ? S.act.name : ''; },
    get pouring() { return !!(S.act && S.act.pour); },
    get spout() { return spout.getWorldPosition(new THREE.Vector3()); },
    lengths: LENGTH,
    habit(name) { S.habit = { name, t: 0, length: 2.6 }; S.last = name; },
  };
  return api;
}
