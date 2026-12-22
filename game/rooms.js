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
    start: { x: 22, z: 5.5 }, snow: [46, 92, 8, 44], looseZ: -1,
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
  let poured = 0, steamer = 0, coffee = [];
  const smokeX = () => smoke.x + burner.at * travel;
  return {
    goal: 'Finn bønnene i mesoben.', next: 'hallway', won: ['Der lå de!', 'Noen har gjemt bønner i foten av mesoben. Sporet går videre ut i gangen.'],
    start: { x: 6, z: L.level.play_z }, snow: [18, 78, 6, 35], looseZ: 1.7, fade: .92,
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
      const [spot] = L.level.stand_for; e.jebena(spot.x, spot.y, -.3);
    },
    draw(dt) {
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
  let beans = false, drift = 0;
  const lined = () => SLOTS.map((_, i) => boots.find(b => b.slot === i));
  return {
    goal: 'Hent bønnene i støvelen og kom deg ut under døra.', next: null, won: ['Ute i snøen!', 'Hun har bønnene fra støvelen og er på vei ut på verandaen. Den kommer senere.'],
    start: { x: 14.5, z: 5.5 }, snow: [44, 104, -4, 36], looseZ: 2.6,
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
    },
    draw(dt) {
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
