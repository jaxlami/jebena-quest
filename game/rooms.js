// Rommene: hva hun kan stå på, gåten og det som beveger seg. Bildene plasseres av layers.json.
// Hvert rom er en funksjon som får verktøyene fra game.js og gir tilbake et objekt.
'use strict';
const ROOMS = {};

/* ---------- Kjøkkenet: skuffene, lokket og injeraen ---------- */
ROOMS.kitchen = e => {
  const COUNTER = 9, BOUNCE = 9.6, BEANS = { x: 44.6, y: 24 };
  const drawers = [{ x: 28, w: 5.4, top: 3 }, { x: 33.7, w: 5.4, top: 6 }].map(d => ({ ...d, out: 0, open: false }));
  const lid = { x: 65.6, w: 5.8, h: 5, moved: 0, open: false }, injera = { x: 66, w: 5, h: 1.6, squash: 0 };
  const on = s => ({ from: COUNTER, z: -2, ...s });
  let art = {};
  return {
    goal: 'Finn posen med kaffebønner.', next: 'livingroom', won: ['Du fant bønnene!', 'Men posen er nesten tom. Resten må være et annet sted i huset.'],
    start: { x: 22, z: 5.5 }, snow: [46, 92, 8, 44], looseZ: -1, greeting: 'Kra! Skjæra har tatt kaffebønnene!',
    perches: [[37.4, 13.9, -5], [53, 24, -1.8], [75.6, 18, -2.2], [31, 11.4, -5.2]],
    loose: [[30.7, 5.2], [36.4, 8.2], [49.8, 11.8], [61, 11], [75, 19.6], [64, 22.6]],
    reset() { drawers.forEach(d => { d.open = false; d.out = 0; }); lid.open = false; lid.moved = 0; },
    state: () => ({ lid: lid.open, drawers: drawers.map(d => d.open) }),
    solids: () => [
      on({ x: 42, y: 14, w: 15, h: 10 }), on({ x: 46.4, y: 9, w: 1.7, h: 1.8 }), on({ x: 51.2, y: 9, w: 1.7, h: 1.3 }),
      on(lid.open ? { x: injera.x, y: 9, w: injera.w, h: injera.h, bouncy: BOUNCE } : { x: lid.x, y: 9, w: lid.w, h: lid.h }),
    ],
    ledges: () => [
      { x: 0, w: 80, y: 0, z: 5.5 }, ...drawers.filter(d => d.open).map(d => ({ x: d.x, w: d.w, y: d.top, z: 2.2 })),
      { x: 26, w: 52, y: COUNTER, z: -2 }, { x: 72, w: 7, y: 18, z: -2 }, { x: 61, w: 8, y: 21, z: -2 },
    ],
    nearby(p) {
      if (p.y < 1 && p.ground) {
        const d = drawers.filter(d => !d.open).map(d => [Math.abs(p.x - d.x - d.w / 2), d]).sort((a, b) => a[0] - b[0])[0];
        if (d && d[0] < 4) return { drawer: d[1], x: d[1].x + d[1].w / 2, y: d[1].top - 1, z: 1, text: 'Dra ut skuffen' };
      }
      if (!lid.open && Math.abs(p.y - COUNTER) < .1 && p.x > 57.5) return { x: lid.x + lid.w / 2, y: COUNTER + lid.h + .4, z: -2, text: 'Løft av lokket' };
      return null;
    },
    use(n) {
      if (n.drawer) e.act('pull', () => { n.drawer.open = true; e.pluck([196, 220, 262]); });
      else e.act('lift', () => { lid.open = true; e.pluck([262, 330, 392]); e.say('Injera! Myk som en trampoline når du er liten.', 4); });
    },
    hint(p) {
      if (p.y > 17) return 'Hopp videre mot venstre. Posen ligger oppå det røde skapet.';
      if (lid.open) return 'Bli liten, og hopp opp på injeraen. Hold mot høyre i lufta og land på hylla.';
      if (p.y >= COUNTER - .1 && p.x > 57) return 'Her er det plass. Bli stor og løft av lokket ved siden av deg.';
      if (p.y >= COUNTER - .1) return 'Bli liten, og gå under det røde skapet.';
      if (drawers.every(d => d.open)) return 'Skuffene er en trapp. Hopp opp på benken.';
      return 'Som stor kan du dra ut de to treskuffene i benken.';
    },
    step(p) { if (Math.abs(p.x - BEANS.x) < (p.small ? 1.4 : 3.1) && Math.abs(p.y - BEANS.y) < 1) e.win(); },
    bounced() { injera.squash = 1; },
    build() {
      const { sprite, box, flat } = e;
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
      art.injera = sprite('kitchen_injera', injera.x, 9, injera.w, injera.h, -2.5, 90);
      art.lid = sprite('kitchen_mesob_lid', lid.x, 9, lid.w, lid.h, -2.4);
      art.beans = sprite('kitchen_beans', BEANS.x - 1.1, 24, 2.2, 2.3, -2.4, 110);
      drawers.forEach(d => {
        d.front = sprite('kitchen_drawer', d.x, d.top - 2.4, d.w, 2.4, .1); d.front.renderOrder = -1;
        d.box = box(d.x, d.top - 2.4, d.w, 2.4, 0, 1, '#c98e58', '#6d3f25');
      });
      art.front = [sprite('kitchen_foreground_left', 3, 0, 12, 4, 11, 40), sprite('kitchen_foreground_right', 66, 0, 7, 6.5, 11, 40)];
      art.front.forEach(m => m.renderOrder = 5);
      e.jebena(31.5, COUNTER, -5);
    },
    draw(dt) {
      drawers.forEach(d => { d.out = e.ease(d.out, d.open ? 1 : 0, 9, dt); const z = .1 + d.out * 4; d.front.position.z = z; d.box.scale.z = z - .02; d.box.position.z = z / 2 - .01; });
      lid.moved = e.ease(lid.moved, lid.open ? 1 : 0, 6, dt); injera.squash = Math.max(0, injera.squash - dt * 4);
      art.lid.position.set(lid.x + lid.w / 2 + lid.moved * 6.6, 9 + lid.h / 2 + Math.sin(lid.moved * Math.PI) * 4, -2.4 - lid.moved * 2.8);
      art.injera.scale.set(1 + injera.squash * .08, 1 - injera.squash * .4, 1); art.injera.position.y = 9 + injera.h * (1 - injera.squash * .4) / 2;
      const p = e.hero(); art.beans.visible = !(Math.abs(p.y - BEANS.y) < 1 && Math.abs(p.x - BEANS.x) < 1.5);
      art.front.forEach(m => m.material.opacity = e.ease(m.material.opacity, p.small ? .12 : 1, 6, dt));
    },
  };
};

/* ---------- Stua: røkelsesrøyken løfter henne inn i mesoben ---------- */
ROOMS.livingroom = e => {
  const L = window.ROOM_ART.livingroom, { push, smoke, hole, beans, surfaces, inside } = L.level;
  const travel = push.to_x - push.from_x, TOP = 6.2, burner = { at: 0, pushed: false };
  const small = new Set(['kopp', 'bønnepanne', 'røkelseskar', 'kurv med popkorn']);
  const still = surfaces.filter(s => s.what !== 'røkelseskar' && s.layer !== 'livingroom_mesob' && s.layer !== inside.show[0])
    .map(s => ({ ...s, small: small.has(s.what), z: s.layer === 'livingroom_sofa' ? -4.4 : .3 }));
  const shelves = surfaces.filter(s => s.layer === inside.show[0]).map(s => ({ ...s, z: .3 }));
  let indoors = false, light = 0, told = false, plumes = [], puffTimer = 0;
  const CUPS = [23.6, 24.92, 26.24], ROUNDS = ['Abol, den første og sterkeste runden.', 'Tona, den andre runden.', 'Baraka, velsignelsen. Nå er kaffen klar til gjestene!'];
  let poured = 0, steamer = 0, coffee = [], watch, sing = 0;
  const smokeX = () => smoke.x + burner.at * travel;
  return {
    goal: 'Finn bønnene i mesoben.', next: 'hallway', won: ['Der lå de!', 'Noen har gjemt bønner i foten av mesoben. Sporet går videre ut i gangen.'],
    start: { x: 6, z: L.level.play_z }, snow: [18, 78, 6, 35], looseZ: 1.7, fade: .92,
    perches: [[24, 10.1, -4.5], [60.5, 13.6, .1], [67, 18.4, -5.2], [11.2, 18.5, -5.2]],
    loose: [[19, 9.4], [27.6, 6.4], [39.2, 5.4], [45, 5.4], [50.2, 4.4], [74, 4.5]],
    reset() { burner.at = 0; burner.pushed = false; indoors = false; light = 0; told = false; poured = 0; },
    state: () => ({ pushed: burner.pushed, inside: indoors, poured }),
    bounds: () => indoors ? [57.7, 63] : [0, 79],
    ledges: () => indoors ? [{ x: 50, w: 20, y: 0, z: .3 }, ...shelves] : [
      { x: 0, w: 80, y: 0, z: L.level.play_z }, ...still, { x: smokeX() - .9, w: 1.8, y: 2.5, z: .5, small: true },
    ],
    noGrow: () => indoors ? 'Her inne er det for trangt til å vokse.' : null,
    nearby(p) {
      if (burner.pushed || !p.ground || p.y > .1 || Math.abs(p.x - smoke.x) > 4.5) return null;
      return { x: smoke.x, y: 3.6, z: .3, text: 'Skyv røkelseskaret' };
    },
    use(n) {
      if (n.cup === undefined) return e.act('heavy', () => { burner.pushed = true; e.pluck([196, 247, 294]); e.say('Røyken stiger rett opp ved mesoben nå.', 3.5); });
      e.act('pour', () => { poured++; e.pluck([392, 440, 523, 587], .1); e.say(ROUNDS[poured - 1], 4); }, { y: 4.3 });
    },
    // Tre kopper, en for hver runde i kaffeseremonien
    pour: p => p.ground && poured < 3 && Math.abs(p.x - 25.5) < 8.5 ? { cup: poured, reach: 3.6, x: CUPS[poured], y: 6.2, at: [CUPS[poured] + 3, 1.6], z: .3, text: ['Hell den første koppen', 'Hell den andre koppen', 'Hell den tredje koppen'][poured] } : null,
    hint: () => indoors ? 'Klatre ned hyllene. Bønnene ligger på bunnen.'
      : burner.pushed ? 'Bli liten og hopp inn i røyken ved mesoben. Den løfter deg. Styr mot hullet.'
      : 'Røkelsesrøyken løfter det som er lett. Som stor kan du skyve karet bort til mesoben.',
    step(p, dt) {
      light -= dt;
      if (indoors) { if (Math.abs(p.x - beans.x) < 1.3 && p.y < .6) e.win(); return; }
      // Netelaen fanger røyken når hun er liten og i lufta
      if (p.small && !p.ground && Math.abs(p.x - smokeX()) < 1.7 && p.y > .8 && p.y < TOP + 1) {
light = .8; p.cut = false; p.vy += (Math.max(-3, Math.min(6, (TOP - p.y) * 4)) + 4.2 - p.vy) * Math.min(1, dt * 10);
      }
      if (p.small && Math.abs(p.x - hole.x) < 1 && p.y > 3.2 && p.y < 6.4) {
        if (light > 0) { indoors = true; Object.assign(p, { x: hole.x + .4, y: 3.75, vx: 0, vy: 0, zTo: .3, climb: false }); e.pluck([392, 440, 523]); e.say('Inne i mesoben! Klatre ned til bønnene.', 3.5); }
        else if (!told) { told = true; e.say('Hun får ikke tak i kanten. Noe må løfte henne.', 3.5); }
      }
    },
    build() {
      const s = L.parts.smoke;
      plumes = [0, 1].map(() => { const m = e.paper(e.texture('livingroom_smoke'), s.w * .62, s.h * .8); m.renderOrder = -.2; e.add(m); return m; });
      coffee = CUPS.map(x => { const m = e.picture('coffee.webp', .8, .24, -.05); m.position.set(x, 4.2, .15); e.add(m); return m; });
      const heads = [0, 1].flatMap(j => Array.from({ length: 4 - j }, (_, i) => [18.47 + i * 3.22 + j * 1.61, 19.4 - j * 2.75]));
      watch = makeEyes(e.THREE, e, heads.flatMap(([x, y]) => [[x - .29, y, .52], [x + .29, y, .52]]), -6.66, -8.96);
      const [spot] = L.level.stand_for; e.jebena(spot.x, spot.y, -.3);
    },
    draw(dt) {
      const glad = e.girl().acting === 'dance'; watch(dt, e.hero(), glad);
      if (glad && !e.calm && (sing -= dt) < 0) { sing = .46; e.toss('note', 17.5 + Math.random() * 11, 19, -6, (Math.random() - .5) * 3, 3, 1.3, 1.8, 0); }
      burner.at = e.ease(burner.at, burner.pushed ? 1 : 0, 3.5, dt);
      coffee.forEach((m, i) => m.visible = i < poured);
      if (poured && !e.calm && (steamer += dt) > .35) { steamer = 0; e.wisp(CUPS[Math.floor(Math.random() * poured)], 4.7, .4, (Math.random() - .5) * .4, 1.3, .35, .5); }
      const off = burner.at * travel, t = performance.now() / 1000, b = e.node(push.layer);
      b.mesh.position.x = b.x + b.w / 2 + off;
      const g = L.glows.findIndex(g => g.follows === push.layer); e.glow(g).mesh.position.x = L.glows[g].x + off;
      plumes.forEach((m, i) => {
        const q = e.calm ? .5 : (t * .16 + i * .5) % 1;
        m.position.set(smokeX() + (e.calm ? 0 : .4 * Math.sin(t * .7 + i * 3)), smoke.y + 3 + q * 3.2, .6); m.scale.set((i ? -1 : 1) * (.5 + q * .7), .7 + q * .5, 1); m.material.opacity = Math.sin(q * Math.PI) * .9;
      });
      e.node(inside.hide).mesh.visible = !indoors; inside.show.forEach(n => e.node(n).mesh.visible = indoors);
    },
  };
};

/* ---------- Gangen: støvlene over smeltevannet ---------- */
ROOMS.hallway = e => {
  const WATER = [33, 56], COLD = 57.5, SLOTS = [35.4, 40.8, 46.2, 51.6];
  // Den røde og den med pels er lave nok til at hun når opp fra gulvet som liten. De to andre er det ikke.
  const boots = [['felt', 3.9, 11.5], ['fur', 3.4, 16.2], ['beans', 3.9, 20.9], ['red', 3, 25.6]].map(([name, top, home]) => ({ name, top, home, x: home, slot: -1 }));
  let beans = false, drift = 0, watch;
  const lined = () => SLOTS.map((_, i) => boots.find(b => b.slot === i));
  return {
    goal: 'Hent bønnene i støvelen og kom deg ut under døra.', next: 'veranda', won: ['Ute i snøen!', 'Hun har bønnene fra støvelen, men resten av posen har skjæra tatt med seg ut på verandaen.'],
    start: { x: 14.5, z: 5.5 }, snow: [44, 104, -4, 36], looseZ: 2.6,
    perches: [[27.8, 8.6, -4.3], [40.6, 24.6, -4.8], [62.5, 7.3, -5.8], [12, 0, 3]],
    loose: [[20, 7], [30, 5], [43.8, 6.4], [36, 23.4], [46, 23.4], [64, 2.6]],
    reset() { boots.forEach(b => { b.x = b.home; b.slot = -1; }); beans = false; },
    state: () => ({ boots: Object.fromEntries(boots.map(b => [b.name, b.slot])), beans }),
    ledges: () => [
      { x: 0, w: WATER[0], y: 0, z: 5.5 }, { x: WATER[1], w: 80 - WATER[1], y: 0, z: 5.5 }, { x: WATER[0], w: WATER[1] - WATER[0], y: 0, z: 5.5, wet: true },
      ...boots.map(b => ({ x: b.x + .3, w: 2.4, y: b.top, z: 2.5, small: true })),
      { x: 17.6, w: 11.6, y: 8.6, z: -4.2 }, { x: 31, w: 26, y: 21.75, z: -4.2 },
    ],
    climbs: () => [{ x: 53.85, w: 2.4, y: 5.6, top: 21.9, z: -3.2 }],
    dry: p => p.y > .5 || p.x < WATER[0] - (p.small ? .8 : 2.6) || p.x > WATER[1] + .8,
    noGrow: p => p.x > COLD ? 'Det trekker fra døra. Jebenaen damper ikke i kulda.' : p.x > WATER[0] - 1 ? 'Ikke voks her, du faller i vannet!' : null,
    nearby(p) {
      if (!p.ground || p.y > .1 || p.x > WATER[0]) return null;
      const near = boots.filter(b => b.slot < 0).map(b => [Math.abs(p.x - b.x - 1.6), b]).sort((a, b) => a[0] - b[0])[0];
      if (near && near[0] < 2.6) return { boot: near[1], x: near[1].x + 1.6, y: near[1].top + 1, z: 2.4, text: 'Skyv støvelen ut i vannet' };
      const first = lined().find(Boolean);
      if (first && p.x > 27) return { back: first, x: first.x + 1.6, y: first.top + 1, z: 2.4, text: 'Dra støvelen tilbake' };
      return null;
    },
    use(n) {
      if (n.back) return e.act('pull', () => { n.back.slot = -1; e.pluck([262, 220, 196]); });
      e.act('heavy', () => {
      // Støvelen glir til den ledige plassen som er lengst unna
      const line = lined(); let i = SLOTS.length - 1; while (line[i]) i--;
      n.boot.slot = i; e.pluck([196, 220, 262]);
      if (i === 0 && n.boot.top > 3.6) e.say('Den ytterste her er høy. Når hun opp på den som liten?', 4);
      });
    },
    hint(p) {
      const line = lined();
      if (beans) return p.x > WATER[1] ? 'Kryp ut under døra helt til høyre.' : 'Du har bønnene. Hopp videre til døra.';
      if (p.small && p.y > .5) return 'Hopp fra støvel til støvel. Skjerfet til høyre kan du klatre i.';
      if (!line.every(Boolean)) return 'Som stor kan du skyve støvlene ut i vannet. Den første glir lengst ut, den siste blir nærmest deg.';
      if (line[0].top > 3.6) return 'Støvelen nærmest deg er for høy. Dra den tilbake, og la en lav støvel stå nærmest.';
      return 'Bli liten, og hopp opp på den nærmeste støvelen.';
    },
    step(p) {
      const b = boots[2];
      if (!beans && p.small && p.ground && Math.abs(p.y - b.top) < .1 && Math.abs(p.x - b.x - 1.5) < 1.8) { beans = true; e.pluck([523, 659, 784]); e.say('Du fant bønner i støvelen!', 3); }
      if (p.x > 74.5 && p.y < .3) {
        if (!beans) { if (p.vx > 0) e.say('Bønnene er igjen. Se etter dem i støvlene.'); }
        else { p.zTo = -9; e.win(); }
      }
    },
    build() {
      e.box(17.6, .9, 11.6, 7.65, -6.9, -3.85, '#d29a5e', '#5a2c1c'); e.box(31.05, 21, 25.9, .75, -6.9, -3.65, '#cf9258', '#5b3020');
      e.jebena(24, 8.6, -4.8);
      watch = makeEyes(e.THREE, e, Array.from({ length: 17 }, (_, i) => -7 + i * 5.9).flatMap(x => [[x - .39, 25.6, .74], [x + .39, 25.6, .74]]), -6.97, -9.95);
    },
    draw(dt) {
      watch(dt, e.hero(), e.girl().acting === 'dance');
      boots.forEach(b => {
        const to = b.slot < 0 ? b.home : SLOTS[b.slot], n = e.node('hallway_boot_' + b.name);
        b.x = e.ease(b.x, to, 4, dt); if (Math.abs(b.x - to) < .02) b.x = to;
        n.mesh.position.x = b.x + n.w / 2;
      });
      // Snø i trekken fra døra
      if (!e.calm && (drift += dt) > .3) { drift = 0; e.wisp(76 - Math.random() * 4, .4 + Math.random() * 1.6, -3 + Math.random() * 5, -3 - Math.random() * 2, .2, .12 + Math.random() * .08, .9); }
    },
  };
};

/* ---------- Verandaen: gloa gjennom vinden, bålet og dansekampen mot skjæra ---------- */
ROOMS.veranda = e => {
  const BOXES = [{ x: 35.5, w: 5, h: 2.55 }, { x: 45, w: 5, h: 3.05 }, { x: 54.4, w: 5.4, h: 2.95 }].map(b => ({ ...b, y: 0, z: 4 }));
  const LANTERN = 26.6, PAN = 66.6, PERIOD = 4.6, STAGE = { girl: 62, bird: 73 }, ARROW = { left: '←', right: '→', jump: '↑' }, TONE = { left: 392, right: 523, jump: 659 };
  const LENGTHS = [3, 4, 5], BEAT = .465;
  let ember = false, lit = false, clock = 0, caught = 0, duel = null, party = 0, told = false, art = {}, room;
  const sheltered = p => p.x < 31.5 || BOXES.some(b => p.x > b.x - 3.4 && p.x < b.x && p.y < b.h);
  const phase = () => clock % PERIOD, blowing = () => !lit && phase() > 3.2, warning = () => !lit && phase() > 2.5 && phase() <= 3.2;
  const show = () => {
    const box = e.beats; box.hidden = !duel || duel.phase === 'meet'; if (box.hidden) return;
    const open = duel.phase === 'show' || duel.help;
    box.replaceChildren(Object.assign(document.createElement('span'), { textContent: duel.phase === 'show' ? 'Skjæra danser' : 'Din tur' }), ...duel.seq.map((d, i) => {
      const b = document.createElement('b'); const seen = duel.phase === 'show' ? i <= duel.i : open || i < duel.i; b.textContent = seen ? ARROW[d] : '·';
      b.className = duel.phase === 'show' ? (i === duel.i ? 'now' : '') : i < duel.i ? 'ok' : i === duel.i ? 'now' : ''; return b;
    }));
  };
  const round = n => {
    const names = Object.keys(ARROW), seq = []; while (seq.length < LENGTHS[n]) { const d = names[Math.floor(Math.random() * 3)]; if (seq.slice(-2).filter(q => q === d).length < 2) seq.push(d); }
    duel = { ...duel, round: n, seq, phase: 'wait', i: -1, t: .9, help: false }; e.say(['Se hva skjæra danser, og gjør det samme med piltastene.', 'Hun kan flere trinn!', 'Siste runde. Nå gir hun alt.'][n], 3);
  };
  const begin = p => { duel = { phase: 'meet', t: 0, seq: [] }; p.face = 1; const b = e.bird(); b.wild = false; b.sack.visible = true; b.go(STAGE.bird, 0, 5.4); b.cawing(false); SOUND.hush(true); };
  const celebrate = p => {
    duel = null; show(); party = .001; room.party = true; p.lean = p.hop = 0; SOUND.hush(false); SOUND.room('party'); const b = e.bird(); b.sack.visible = false; b.given = true; b.cawing(true);
    e.say('Skjæra bøyer nakken og gir fra seg posen. Hun ville bare bli bedt med på kaffen!', 5); e.pluck([523, 659, 784, 1047], .1); if (!SAVE.has('veranda')) e.dropFeather(b.x, 4);
  };
  return room = {
    goal: 'Få varmen i bålpanna, og få bønnene tilbake.', next: null, outdoors: true, party: false,
    won: ['Kaffen er servert!', () => SAVE.all() >= 24 ? 'Alle bønnene er funnet, og alle er med rundt bålet. Så god har kaffen aldri smakt. Du har fått et sjal med gullstøv.' : `Bestemor, mamma, pappa, naboen og til og med skjæra får kaffe. Du har funnet ${SAVE.all()} av 24 løse bønner i huset.`],
    greeting: 'Brr! Her ute er det for kaldt til å vokse.', start: { x: 4, z: 5.5, small: true }, snow: [-14, 94, -2, 40], looseZ: 1.5, fade: .25,
    perches: [[76.2, 21.4, -4.4]], loose: [[14, 4.4], [21.5, 7], [38, 5], [47.5, 5.6], [52.4, 5.2], [73, 15.5]],
    reset() { ember = lit = told = false; clock = 0; caught = 0; duel = null; party = 0; room.party = false; room.gust = 0; e.beats.hidden = true; },
    state: () => ({ ember, lit, windy: blowing(), phase: phase(), duel: duel && { phase: duel.phase, round: duel.round, i: duel.i, seq: duel.seq }, party }),
    solids: () => BOXES,
    ledges: () => [{ x: -10, w: 100, y: 0, z: 5.5 }, { x: 11.7, w: 4.4, y: 2.5, z: .1, small: true }, { x: 17.5, w: 11.8, y: 4.58, z: 0, small: true }],
    noGrow: () => lit ? null : 'For kaldt! Jebenaen damper ikke før hun får varmen.',
    dry: p => lit || p.x < 31,
    nearby(p) {
      if (party || duel) return null;
      if (!lit && !ember && p.small && p.y > 4 && Math.abs(p.x - LANTERN) < 2) return { light: true, ember: true, x: LANTERN, y: 7.6, z: 0, text: 'Ta en glo fra lykta' };
      if (!lit && p.small && p.ground && p.y < .1 && Math.abs(p.x - PAN) < 4.6) return { light: true, pan: true, x: PAN, y: 5, z: 2.6, text: ember ? 'Tenn bålet' : 'Bålpanna er kald' };
      if (lit && p.ground && p.x > 56) return p.small ? { light: true, grow: true, x: PAN, y: 7.5, z: 2.6, text: 'Bli stor i varmen (Q)' } : { duel: true, x: PAN + 3, y: 10, z: 2.6, text: 'By skjæra opp til dans' };
      return null;
    },
    use(n) {
      const p = e.hero();
      if (n.ember) { ember = true; e.pluck([392, 494, 587]); e.say('Bær gloa til bålpanna. Søk ly når vinden kommer!', 4.5); }
      else if (n.pan && !ember) e.no('Den trenger ild. Det brenner et lys i lykta på benken.');
      else if (n.pan) { ember = false; lit = true; SOUND.whoosh(); SOUND.wind(.06); e.puff(); e.girl().act('cheer'); e.pluck([262, 330, 392, 523], .1); e.say('Så godt og varmt! Nå damper jebenaen igjen.', 4); }
      else if (n.grow) window.jebena.press('size');
      else if (n.duel) begin(p);
    },
    dance(p) { if (lit && !p.small && !duel && !party && p.x > 50) { begin(p); return true; } return !!(duel || party); },
    input(a) {
      if (party) return true; if (!duel) return false;
      if (duel.phase !== 'play' || !ARROW[a]) return true;
      e.pluck([TONE[a]], .07, .16); duel.move = a; duel.m = .38; duel.t = 0;
      if (a === duel.seq[duel.i]) { duel.i++; e.toss('note', e.hero().x, 14, 6, 2, 7, 1.6, 1, 6); if (duel.i >= duel.seq.length) { duel.phase = 'good'; duel.t = 1.2; e.bird().cawing(true); e.girl().act('cheer'); } }
      else { duel.phase = 'wrong'; duel.t = 1.2; e.bird().cawing(false); e.say('Kra-kra! Ikke helt. Se en gang til.', 2); }
      show(); return true;
    },
    hint(p) {
      if (duel) return 'Husk rekken med piler, og gjenta den i ditt eget tempo.';
      if (lit) return p.small ? 'Bli stor ved bålet.' : 'Skjæra elsker eskista. By henne opp til dans ved bålet.';
      if (ember) return 'Når snøen fyker, må hun stå på venstre side av kassen, snølykta eller vedstabelen. Løp når vinden stilner.';
      return 'Klatre fra kassen opp på benken, og hent en glo fra lykta.';
    },
    view: p => party ? { x: 54, h: 33 } : duel ? { x: 67, h: 25 } : null,
    step(p, dt) {
      clock += dt;
      if (party) {
        p.busy = .1; p.goal = 58; party += dt;
        if (party > 10.5) e.win(); return;
      }
      if (duel) {
        p.busy = .1; p.goal = STAGE.girl; p.face = 1; duel.t += duel.phase === 'meet' || duel.phase === 'play' ? dt : -dt; const b = e.bird();
        duel.m = Math.max(0, (duel.m || 0) - dt); const k = Math.sin(duel.m / .38 * Math.PI);
        p.lean = { left: .22, right: -.22 }[duel.move] * k || 0; p.hop = duel.move === 'jump' ? k * 3 : 0;
        if (duel.phase === 'meet' && duel.t > 1.6 && !b.flying) round(0);
        else if (duel.phase === 'wait' && duel.t <= 0) { duel.phase = 'show'; duel.i = -1; duel.t = 0; }
        else if (duel.phase === 'show' && duel.t <= 0) {
          duel.i++; duel.t = BEAT * 1.25;
          if (duel.i >= duel.seq.length) { duel.phase = 'play'; duel.i = 0; duel.t = 0; } else { const d = duel.seq[duel.i]; b.strike(d); e.pluck([TONE[d] / 2, TONE[d]], .04, .14); }
          show();
        } else if (duel.phase === 'play' && duel.t > 9) { duel.phase = 'wait'; duel.t = .4; duel.help = true; }
        else if (duel.phase === 'wrong' && duel.t <= 0) { duel.phase = 'wait'; duel.t = .3; duel.help = true; show(); }
        else if (duel.phase === 'good' && duel.t <= 0) { if (duel.round === 2) return celebrate(p); round(duel.round + 1); show(); }
        return;
      }
      if (lit) return;
      if (blowing() && p.small && !sheltered(p)) {
        caught += dt; const x = p.x - 4.5 * dt; if (!BOXES.some(b => x - .42 < b.x + b.w && x + .42 > b.x && p.y < b.h)) p.x = x;
        if (ember && caught > .22) { ember = false; e.puff(); e.pluck([330, 262, 196]); e.girl().act('surprise'); e.say('Vinden slukket gloa! Hent en ny i lykta, og søk ly bak kassene.', 4); }
      } else caught = 0;
    },
    build() {
      const { paper, texture, add } = e, make = (name, w, h, order) => { const m = paper(texture(name), w, h); m.renderOrder = order; add(m); return m; };
      art.fire = [0, 1].map(i => make('fire', 5.4, 6.2, -.3 + i * .01)); art.ember = make('flame', 1.3, 1.3, 3.4); art.glow = make('light', 1, 1, 3.3); art.warm = make('light', 1, 1, -.35);
      art.glow.material.map = art.warm.material.map = texture('light', 1, 1, 128);
      [art.glow, art.warm].forEach(m => { m.material.blending = e.THREE.AdditiveBlending; m.material.color.set('#ff9f45'); });
      art.guests = [['mama', 41.5, 6.6, 14], ['emama', 48, 6.4, 12.4], ['papa', 34.6, 6.6, 14.6], ['neighbour', 77.5, 6.4, 15.4]].map(([n, x, w, h], i) => { const m = make('veranda_' + n, w, h, .2 + i * .01); m.userData = { x, h }; return m; });
      art.table = make('veranda_table', 11.4, 6.2, 4.2); art.table.position.set(45, 3.1, 7.4); e.jebena(57.6, 2.95, 3.9);
    },
    draw(dt) {
      const p = e.hero(), t = e.calm ? 0 : performance.now() / 1000, gust = blowing() ? 1 : warning() ? .35 : lit ? 0 : .06;
      room.gust = e.ease(room.gust || 0, gust, 6, dt); if (!lit) SOUND.wind(room.gust);
      if (lit && Math.random() < dt * 9) SOUND.crackle();
      art.fire.forEach((m, i) => { const k = lit ? 1 : 0, s = m.userData.s = e.ease(m.userData.s || 0, k, 4, dt); m.visible = s > .02; const h = s * (1 + .12 * Math.sin(t * (9 + i * 4) + i * 2)); m.scale.set((i ? -.78 : 1) * s * (1 + .06 * Math.sin(t * 7 + i)), h, 1); m.position.set(PAN + (i ? .5 : -.1), 2.5 + 3.1 * h, 2.5); });
      art.warm.visible = lit; art.warm.position.set(PAN, 5, 2.4); art.warm.scale.setScalar(30 * (1 + .04 * Math.sin(t * 8))); art.warm.material.opacity = .5;
      if (lit && !e.calm && Math.random() < dt * 7) e.toss('light', PAN + (Math.random() - .5) * 3, 6, 2.6, (Math.random() - .5) * 2, 5, .35, 1.4, -2);
      art.ember.visible = art.glow.visible = ember; art.ember.position.set(p.x + p.face * .95, p.y + 1.9, p.z + .2); art.ember.rotation.z = p.vx * .03 + (room.gust || 0) * .5; art.ember.scale.set(1, 1 + .15 * Math.sin(t * 13), 1);
      art.glow.position.copy(art.ember.position); art.glow.scale.setScalar(6.5 + .4 * Math.sin(t * 11)); art.glow.material.opacity = .65;
      const on = Math.min(1, party / 1.6), beat = t * 2.15 * Math.PI;
      art.table.visible = party > 0; art.table.material.opacity = on;
      art.guests.forEach((m, i) => { const q = m.userData, k = Math.max(0, Math.min(1, party / 1.5 - i * .25)); m.visible = k > 0; m.material.opacity = k; m.position.set(q.x + (1 - k) * (i === 3 ? 8 : -8), q.h / 2 + Math.abs(Math.sin(beat + i)) * .45, -.4); m.rotation.z = Math.sin(beat + i * 1.3) * .035; });
      if (party && !e.calm && Math.random() < dt * 16) e.toss('popcorn', 30 + Math.random() * 48, 30, Math.random() * 8 - 2, (Math.random() - .5) * 4, -2, .9, 3.2, 12);
      if (party && e.girl().acting === '' && party < 9.5) e.girl().act('dance');
    },
  };
};
