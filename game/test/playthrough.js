// Spiller gjennom rommene i en ekte nettleser med de samme tastene som en spiller.
// Kjør fra roten av repoet: node game/test/playthrough.js [mappe for skjermbilder]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), shots = process.argv[2];
const types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.webp': 'image/webp' };
const assert = (ok, msg) => { if (!ok) throw new Error('FEIL: ' + msg); console.log('ok:', msg); };

(async () => {
  const server = http.createServer((q, r) => {
    const f = path.join(root, q.url === '/' ? 'index.html' : decodeURIComponent(q.url.split('?')[0]));
    if (!f.startsWith(root) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain' }); fs.createReadStream(f).pipe(r);
  }).listen(0);
  const browser = await chromium.launch();
  try {
    const open = async room => {
      const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
      const errors = []; page.on('pageerror', e => errors.push(e.message));
      page.on('response', r => { if (r.status() >= 400) errors.push(r.status() + ' ' + r.url()); });
      await page.route(/fonts\.g/, r => r.abort());
      await page.goto(`http://localhost:${server.address().port}/`);
      const ready = () => page.waitForFunction(() => window.jebena && !jebena.state().loading);
      const snap = async n => { if (!shots) return; await page.evaluate(() => { for (let i = 0; i < 3; i++) jebena.draw(1); }); await page.screenshot({ path: path.join(shots, `${room}-${n}.png`) }); };
      await ready(); if (room === 'kitchen') await snap('0-start');
      await page.click(`[data-room=${room}]`); await ready();
      await page.evaluate(() => { jebena.paused = true; }); await snap('0-inn');
      // Hold taster nede til en betingelse er oppfylt, i spillets egen tid.
      const act = (hold, until, taps = [], max = 6) => page.evaluate(([hold, until, taps, max]) => {
        const j = jebena, done = new Function('s', 'return ' + until);
        for (const k in j.keys) j.keys[k] = false; hold.forEach(k => j.keys[k] = true); taps.forEach(k => j.press(k)); hold.forEach(k => j.keys[k] = true);
        let n = 0; while ((n < (taps.length ? 6 : 0) || !done(j.state())) && n++ < max * 120) { j.step(); if (n % 12 === 0) j.tick(.1); }
        for (const k in j.keys) j.keys[k] = false; return { ...j.state(), timedOut: n > max * 120 };
      }, [hold, until, taps, max]);
      const still = async () => { await act([], 'false', [], .05); return act([], 's.ground && Math.abs(s.vx) < .01'); };
      return { page, snap, act, still, errors, ready, check: (ok, msg) => assert(ok, `${room}: ${msg}`) };
    };
    const kitchen = async () => {
    const { page, snap, act, still, errors, ready, check: assert } = await open('kitchen');
    let s;
    await act(['right'], 's.x > 27'); await page.evaluate(() => { jebena.keys.right = true; for (let i = 0; i < 9; i++) { jebena.step(); jebena.draw(1 / 60); } });
    if (shots) await page.screenshot({ path: path.join(shots, '1-gange.png') });
    await act(['right'], 's.x > 30.5'); await still(); await snap('1-skuff');
    s = await act([], 'true', ['size']); s = await act([], '!(s.busy > 0)', ['use']); assert(!s.drawers[0], 'liten kan ikke dra ut skuffen');
    await act([], 'true', ['size']); s = await act([], '!(s.busy > 0)', ['use']); assert(s.drawers[0], 'stor kan dra ut den første skuffen');
    await act(['right'], 's.x > 35.5'); await still(); s = await act([], '!(s.busy > 0)', ['use']); assert(s.drawers[1], 'og den andre');
    await act(['left'], 's.x < 31'); await still();
    s = await act(['jump'], 's.ground && s.y > 0', ['jump']); assert(s.y === 3, 'hopper opp på første skuff');
    s = await act(['jump', 'right'], 's.ground && s.y > 3', ['jump']); assert(s.y === 6, 'videre til andre skuff'); await still(); await snap('2-trapp');
    s = await act(['jump'], 's.ground && s.y > 6', ['jump']); assert(s.y === 9, 'og opp på benken');
    s = await act(['right'], 's.x > 45', [], 2); assert(s.timedOut && s.x < 40, 'stor får ikke plass under skapet');
    await act([], 'true', ['size']); await act(['right'], 's.x > 45', [], 3); await still();
    s = await act([], 'true', ['size']); assert(s.small, 'kan ikke vokse under skapet'); await snap('3-under-skapet');
    for (let i = 0; i < 12 && (s = await act([], 'true')).x < 58.5; i++) {
      const x = s.x; s = await act(['right'], 's.x > 58.5', [], .5);
      if (s.x - x < .5) await act(['right', 'jump'], 's.ground && s.vy === 0 && s.time', ['jump']);
    }
    assert(s.x > 58.4, 'kommer seg over glasset og koppen'); await still();
    s = await act([], 'true', ['size']); assert(!s.small, 'kan vokse ved vinduet'); await snap('4-vinduet');
    s = await act([], '!(s.busy > 0)', ['use']); assert(s.lid, 'løfter av lokket');
    await act([], 'true', ['size']); await act(['right'], 's.x > 64', [], 2); await still(); await snap('5-injera');
    await act(['right', 'jump'], 's.x > 67.5', ['jump']);
    await act([], 's.y > 15'); await snap('6-sprett');
    s = await act(['right'], 's.ground && s.y > 10', [], 4); assert(s.y === 18, 'spretter opp på hylla');
    await act(['left'], 's.x < 73'); s = await act(['left', 'jump'], 's.ground && s.y !== 18', ['jump']); assert(s.y === 21, 'hopper til krydderhylla'); await snap('7-krydderhylla');
    await act(['left'], 's.x < 61.3'); s = await act(['left', 'jump'], 's.ground && s.y !== 21', ['jump']); assert(s.y === 24, 'hopper til toppen av skapet'); await snap('8-toppen');
    s = await act(['left'], 's.won'); assert(s.won, `finner kaffebønnene etter ${s.time.toFixed(0)} sekunder`);
    assert(await page.isVisible('#end'), 'sluttkortet vises'); await snap('9-slutt');
    await page.click('#again'); s = await act([], 'true'); assert(!s.won && !s.lid && s.x === 22, 'kan spille igjen');
    await act([], 'true'); await page.evaluate(() => { jebena.set(45, 24, true); jebena.step(); });
    await page.click('#next'); await ready(); s = await act([], 'true'); assert(s.room === 'livingroom' && !s.won, 'går videre til stua');
    assert(!errors.length, 'ingen feil i nettleseren ' + errors.join());
    };
    const livingroom = async () => {
      const { snap, act, still, errors, check } = await open('livingroom'); let s;
      await act(['right'], 's.x > 31.5'); await still(); s = await act([], '!(s.busy > 0)', ['use']); check(s.carry, 'tar med jebenaen');
      await act(['left'], 's.x < 27'); await still(); await snap('0-baerer');
      for (let i = 1; i < 4; i++) { s = await act([], '!(s.busy > 0)', ['use']); check(s.poured === i, `heller kopp ${i}`); }
      await act(['right'], 's.x > 36'); await still(); s = await act([], '!(s.busy > 0)', ['use']); check(!s.carry, 'setter fra seg jebenaen');
      s = await act([], '!(s.busy > 0)', ['dance']); check(s.ground, 'danser eskista');
      await act(['right'], 's.x > 44'); await still(); await snap('1-karet');
      await act([], 'true', ['size']); s = await act([], '!(s.busy > 0)', ['use']); check(!s.pushed, 'liten kan ikke skyve karet');
      await act(['right'], 's.x > 58.6'); await still(); s = await act(['jump'], 's.inside', ['jump'], 1.2); check(!s.inside, 'kommer ikke inn uten røyken');
      await act(['left'], 's.x < 46', [], 4); await still(); await act([], 'true', ['size']); s = await act([], '!(s.busy > 0)', ['use']); check(s.pushed, 'stor skyver karet');
      await act([], 'false', [], 2);
      await act([], 'true', ['size']); await act(['right'], 's.x > 52.6'); await still();
      s = await act([], 'true');
      s = await act(s.x > 56.2 ? ['left'] : ['right'], s.x > 56.2 ? 's.x < 56.4' : 's.x > 56'); await still(); await snap('2-ved-mesoben');
      s = await act(['jump'], 's.y > 5', ['jump'], 3); check(!s.timedOut, 'røyken løfter henne'); await snap('3-royk');
      s = await act(['right'], 's.inside', [], 2); check(s.inside, 'kommer inn i mesoben'); await snap('4-inni');
      s = await act([], 'true', ['size']); check(s.small, 'kan ikke vokse inni mesoben');
      await act(['right'], 's.x > 62', [], 3); await still(); await act(['left'], 's.x < 61', [], 3); s = await act([], 's.won', [], 3);
      check(s.won, 'finner bønnene i mesoben'); await snap('5-slutt'); check(!errors.length, 'ingen feil i nettleseren ' + errors.join());
    };
    const hallway = async () => {
      const { snap, act, still, errors, check } = await open('hallway'); let s;
      s = await act(['right'], 's.x > 35', [], 3); check(s.timedOut && s.x < 35, 'vannet stopper henne'); await snap('1-vannet');
      const shove = async x => { const l = (await act([], 'true')).x > x; await act([l ? 'left' : 'right'], l ? `s.x < ${x}` : `s.x > ${x}`); await still(); const r = await act([], '!(s.busy > 0)', ['use']); await act([], 'false', [], 1); return r; };
      await shove(27.2); await shove(22.5); await shove(17.8); s = await shove(13.1);
      check(s.boots.felt === 0 && s.boots.red === 3, 'støvlene legger seg i rekke');
      await act(['right'], 's.x > 29'); await still(); await act([], 'true', ['size']); await act(['right'], 's.x > 31.8'); await still();
      s = await act(['right', 'jump'], 's.ground && s.y > 1', ['jump'], 1); check(s.timedOut, 'den høye støvelen er for høy fra gulvet');
      await act(['left'], 's.x < 29', [], 2); await act([], 'true', ['size']);
      await act([], '!(s.busy > 0)', ['use']); await act([], 'false', [], .5); s = await act([], '!(s.busy > 0)', ['use']); check(s.boots.felt === -1 && s.boots.fur === -1, 'hun kan dra støvler tilbake');
      await act([], 'false', [], 1); await shove(13.1); s = await shove(17.8); check(s.boots.fur === 0 && s.boots.felt === 1, 'lav støvel står nærmest'); await snap('2-rekka');
      await act(['right'], 's.x > 29.5'); await still(); await act([], 'true', ['size']); await act(['right'], 's.x > 32'); await still();
      s = await act(['right', 'jump'], 's.ground && s.y > 1', ['jump'], 1); check(s.y === 3.4, 'hopper opp på støvelen med pels');
      for (const [x, y] of [[41.1, 3.9], [46.5, 3.9], [51.9, 3]]) {
        await still(); s = await act(['right', 'jump'], `s.x > ${x + .9}`, ['jump'], 2); await act([], 's.ground', [], 2); s = await still(); check(Math.abs(s.y - y) < .01 && s.x > x, `hopper til neste støvel (${s.x.toFixed(1)})`); if (x === 46.5) { check(s.beans, 'finner bønnene'); await snap('3-bonner'); }
      }
      s = await act([], 'true', ['size']); check(s.small, 'kan ikke vokse over vannet');
      await act(['right'], 's.x > 53.4'); await still(); s = await act(['jump'], 's.y > 21.7', ['jump'], 5); check(!s.timedOut, 'klatrer opp skjerfet'); s = await act(['jump'], 's.ground', [], 2); await snap('4-hattehylla'); check(s.y === 21.75, 'står på hattehylla');
      s = await act(['right', 'jump'], 's.ground && s.y < 1', [], 5); check(s.x > 60 && s.time > 0, 'svever ned på den andre siden'); s = await act([], 'true', ['size']); check(s.small, 'kan ikke vokse i trekken');
      s = await act(['right'], 's.won', [], 5); check(s.won, 'kryper ut under døra'); await snap('5-slutt'); check(!errors.length, 'ingen feil i nettleseren ' + errors.join());
    };
    const done = await Promise.allSettled([kitchen(), livingroom(), hallway()]);
    done.filter(d => d.reason).forEach(d => { console.error(d.reason.message.split('\n').slice(0, 3).join(' ')); process.exitCode = 1; });
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e.message); process.exitCode = 1; });
