// Spiller gjennom kjøkkenet i en ekte nettleser med de samme tastene som en spiller.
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
    const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
    const errors = []; page.on('pageerror', e => errors.push(e.message));
    page.on('response', r => { if (r.status() >= 400) errors.push(r.status() + ' ' + r.url()); });
    await page.route(/fonts\.g/, r => r.abort());
    await page.goto(`http://localhost:${server.address().port}/`);
    await page.waitForFunction(() => window.jebena); await page.waitForLoadState('networkidle');
    const snap = async n => { if (!shots) return; await page.evaluate(() => { for (let i = 0; i < 3; i++) jebena.draw(1); }); await page.screenshot({ path: path.join(shots, n + '.png') }); };
    await snap('0-start');
    await page.click('#go');
    await page.evaluate(() => { jebena.paused = true; });
    // Hold taster nede til en betingelse er oppfylt, i spillets egen tid.
    const act = (hold, until, taps = [], max = 6) => page.evaluate(([hold, until, taps, max]) => {
      const j = jebena, done = new Function('s', 'return ' + until);
      for (const k in j.keys) j.keys[k] = false; hold.forEach(k => j.keys[k] = true); taps.forEach(k => j.press(k));
      let n = 0; while ((n < (taps.length ? 6 : 0) || !done(j.state())) && n++ < max * 120) j.step();
      for (const k in j.keys) j.keys[k] = false; return { ...j.state(), timedOut: n > max * 120 };
    }, [hold, until, taps, max]);
    const still = () => act([], 's.ground && Math.abs(s.vx) < .01');
    let s;

    await act(['right'], 's.x > 27'); await page.evaluate(() => { jebena.keys.right = true; for (let i = 0; i < 9; i++) { jebena.step(); jebena.draw(1 / 60); } });
    if (shots) await page.screenshot({ path: path.join(shots, '1-gange.png') });
    await act(['right'], 's.x > 30.5'); await still(); await snap('1-skuff');
    s = await act([], 'true', ['size']); s = await act([], 'true', ['use']); assert(!s.drawers[0], 'liten kan ikke dra ut skuffen');
    await act([], 'true', ['size']); s = await act([], 'true', ['use']); assert(s.drawers[0], 'stor kan dra ut den første skuffen');
    await act(['right'], 's.x > 35.5'); await still(); s = await act([], 'true', ['use']); assert(s.drawers[1], 'og den andre');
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
    s = await act([], 'true', ['use']); assert(s.lid, 'løfter av lokket');
    await act([], 'true', ['size']); await act(['right'], 's.x > 64', [], 2); await still(); await snap('5-injera');
    await act(['right', 'jump'], 's.x > 67.5', ['jump']);
    await act([], 's.y > 15'); await snap('6-sprett');
    s = await act(['right'], 's.ground && s.y > 10', [], 4); assert(s.y === 18, 'spretter opp på hylla');
    await act(['left'], 's.x < 73'); s = await act(['left', 'jump'], 's.ground && s.y !== 18', ['jump']); assert(s.y === 21, 'hopper til krydderhylla'); await snap('7-krydderhylla');
    await act(['left'], 's.x < 61.3'); s = await act(['left', 'jump'], 's.ground && s.y !== 21', ['jump']); assert(s.y === 24, 'hopper til toppen av skapet'); await snap('8-toppen');
    s = await act(['left'], 's.won'); assert(s.won, `finner kaffebønnene etter ${s.time.toFixed(0)} sekunder`);
    assert(await page.isVisible('#end'), 'sluttkortet vises'); await snap('9-slutt');
    await page.click('#again'); s = await act([], 'true'); assert(!s.won && !s.lid && s.x === 22, 'kan spille igjen');
    assert(!errors.length, 'ingen feil i nettleseren ' + errors.join());
  } finally { await browser.close(); server.close(); }
})().catch(e => { console.error(e.message); process.exitCode = 1; });
