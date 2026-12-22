// Lyd og musikk, laget mens spillet går: krar (strenger), kebero (tromme), klapp, vind og skjæra.
// Hvert rom har sin egen etiopiske skala. Musikken blir lys og lett når hun er liten.
'use strict';
const SOUND = (() => {
  const EIGHTH = 1 / 2.15 / 2;   // samme takt som dansen i hero.js
  const SCALES = { tizita: [0, 2, 4, 7, 9], bati: [0, 3, 5, 7, 10], ambassel: [0, 1, 5, 7, 8], anchihoye: [0, 1, 5, 6, 9] };
  // Trinn i skalaen, seks åttendedeler i takten. Punktum er pause.
  const SONGS = {
    kitchen: { scale: 'tizita', root: 50, pace: .3, lines: ['0.12.34.32..3.21.20.....', '5.43.45.65..4.32.12..1..', '0.12.34.56..5.43.24.....', '4.32.13.21..2.10.10.....'] },
    livingroom: { scale: 'bati', root: 48, pace: .29, beat: true, lines: ['4.34..5.43..3.23.42.....', '0.23.45.4...3.42.12..0..', '7.65.46.54..5.43.23.....', '4.32..3.21..2.10.10.....'] },
    hallway: { scale: 'ambassel', root: 47, pace: .34, lines: ['0..2..3.2...1..2..0.....', '3..4..5.4...3..2..3.....', '5..43.4..3..2.1.2.0.....', '0..1..2.....3.2.1.0.....'] },
    veranda: { scale: 'anchihoye', root: 48, pace: .36, lines: ['0.....2..3..4.....3.....', '5..4..3.....2..1..0.....', '3..4..5..7..6.....5.....', '4..3..2.....1.....0.....'] },
    party: { scale: 'tizita', root: 50, pace: EIGHTH, beat: true, full: true, lines: ['5.55.65.43..3.33.43.21..', '0.12.34.54..5.65.45.....', '7.77.65.65..5.55.43.45..', '4.34.23.12..0.12.10.....'] },
  };
  const DANCE = ['5.45.65.45.33.23.43.23.4', '7.67.56.54.55.43.24.32.0'];
  let ctx, master, tunes, echo, muted = false, wind, windGain, noise, strings = {}, timer;
  let song = SONGS.kitchen, small = false, step = 0, at = 0, dancing = 0, quiet = false, choir = false, volume = 1;
  const hz = midi => 440 * 2 ** ((midi - 69) / 12);

  function init() {
    if (ctx) { ctx.resume(); return; }
    try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
    const squeeze = ctx.createDynamicsCompressor(); master = ctx.createGain(); master.gain.value = muted ? 0 : .9; master.connect(squeeze).connect(ctx.destination);
    tunes = ctx.createGain(); tunes.gain.value = .55; tunes.connect(master);
    echo = ctx.createDelay(1); echo.delayTime.value = .31; const back = ctx.createGain(), wet = ctx.createGain(); back.gain.value = .32; wet.gain.value = .22;
    tunes.connect(echo); echo.connect(back).connect(echo); echo.connect(wet).connect(master);
    noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const src = ctx.createBufferSource(), band = wind = ctx.createBiquadFilter(); src.buffer = noise; src.loop = true; band.type = 'bandpass'; band.frequency.value = 380; band.Q.value = 1.4;
    windGain = ctx.createGain(); windGain.gain.value = 0; src.connect(band).connect(windGain).connect(master); src.start();
    at = ctx.currentTime + .4; timer = setInterval(plan, 70);
    document.addEventListener('visibilitychange', () => document.hidden ? ctx.suspend() : ctx.resume());
  }
  // Karplus-Strong: en streng som er knipset
  function string(midi) {
    if (strings[midi]) return strings[midi];
    const rate = ctx.sampleRate, n = Math.floor(rate * 1.5), b = ctx.createBuffer(1, n, rate), d = b.getChannelData(0), len = Math.round(rate / hz(midi)), ring = new Float32Array(len);
    let low = 0, top = 0; for (let i = 0; i < len; i++) ring[i] = low = low * .45 + (Math.random() * 2 - 1) * .55;
    for (let i = 0; i < n; i++) { const k = i % len; d[i] = ring[k]; ring[k] = (ring[k] + ring[(k + 1) % len]) * .4978; top = Math.max(top, Math.abs(d[i])); }
    for (let i = 0; i < n; i++) d[i] *= Math.min(1, (n - i) / 4000) / top;
    return strings[midi] = b;
  }
  function pick(midi, t, vol, out = tunes) {
    const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = string(Math.round(midi)); g.gain.value = vol; s.connect(g).connect(out); s.start(t);
  }
  function drum(t, deep, vol) {
    const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.setValueAtTime(deep ? 128 : 250, t); o.frequency.exponentialRampToValueAtTime(deep ? 56 : 165, t + .11);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.001, t + (deep ? .32 : .13)); o.connect(g).connect(tunes); o.start(t); o.stop(t + .35);
    if (!deep) hiss(t, 1900, .05, vol * .5);
  }
  function hiss(t, freq, length, vol, out = master, q = 1.2) {
    const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(); s.buffer = noise; f.type = 'bandpass'; f.frequency.value = freq; f.Q.value = q;
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(.0008, t + length); s.connect(f).connect(g).connect(out); s.start(t, Math.random()); s.stop(t + length + .02);
  }
  const clap = (t, vol) => [0, .011, .023].forEach(d => hiss(t + d, 1350, .07, vol, tunes));
  function voice(midi, t, length, vol) {
    const f = ctx.createBiquadFilter(), g = ctx.createGain(); f.type = 'bandpass'; f.frequency.value = 760; f.Q.value = 1.1;
    g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + .25); g.gain.linearRampToValueAtTime(0, t + length); f.connect(g).connect(tunes);
    for (const d of [-7, 5]) { const o = ctx.createOscillator(); o.type = 'sawtooth'; o.frequency.value = hz(midi); o.detune.value = d; o.connect(f); o.start(t); o.stop(t + length); }
  }
  function plan() {
    if (!ctx || ctx.state !== 'running') return;
    if (at < ctx.currentTime - .3) at = ctx.currentTime + .05;
    while (at < ctx.currentTime + .22) {
      const lively = dancing > 0 || song.full, beat = lively ? EIGHTH : song.pace, i = step % 24, bar = i % 6;
      const line = dancing > 0 ? DANCE[Math.floor(step / 24) % 2] : song.lines[Math.floor(step / 24) % 4], c = line[i], scale = SCALES[song.scale];
      const note = n => song.root + 12 + scale[n % 5] + 12 * Math.floor(n / 5) + (small ? 12 : 0);
      const swing = at + (bar % 3 === 1 ? beat * .06 : 0);
      if (!quiet) {
        if (c >= '0' && c <= '9') { pick(note(+c), swing, (bar === 0 ? .5 : .38) * (small ? .7 : 1)); if (lively && bar === 0) pick(note(+c) + 12, swing + .02, .16); }
        if (bar === 0 && !small) pick(song.root + (Math.floor(i / 6) % 2 ? 7 : 0), at, .42);
        if (lively) {
          if (bar === 0 || bar === 3) drum(at, true, .75); if (bar === 2 || bar === 5) drum(at, false, .34); if (bar === 4) drum(at, false, .16);
          if (bar === 0 || bar === 3) clap(at, .16);
          if (choir && i % 12 === 0) [0, 2, 4].forEach(n => voice(song.root + 12 + scale[n], at, beat * 11, .05));
        } else if (song.beat && !small) { if (bar === 0) drum(at, true, .26); if (bar === 5) drum(at, false, .07); }
      }
      step++; at += beat; if (dancing > 0) dancing--;
    }
  }
  const go = f => (...a) => { if (ctx && ctx.state === 'running') return f(ctx.currentTime, ...a); };
  return {
    init, mute(v) { muted = v; if (ctx) master.gain.setTargetAtTime(v ? 0 : .9, ctx.currentTime, .03); },
    room(name) { song = SONGS[name] || SONGS.kitchen; step = 0; dancing = 0; quiet = false; choir = name === 'livingroom'; if (ctx) { at = ctx.currentTime + .35; } },
    size(v) { small = v; }, hush(v) { quiet = v; },
    dance: go((t, bars = 4) => { step = 0; at = t + .03; dancing = bars * 6; }),
    stop() { dancing = 0; },
    pluck: go((t, notes, gap = .07, vol = .12) => notes.forEach((f, i) => pick(69 + 12 * Math.log2(f / 440), t + i * gap, vol * 3.2, master))),
    foot: go((t, tiny) => hiss(t, tiny ? 1500 : 320, .05, tiny ? .035 : .11)),
    wind: go((t, v) => { windGain.gain.setTargetAtTime(v * .5, t, .12); wind.frequency.setTargetAtTime(300 + v * 620, t, .2); }),
    caw: go((t, happy) => { for (let i = 0; i < (happy ? 4 : 6); i++) { const s = t + i * .075; hiss(s, happy ? 2500 + i * 180 : 1750, .055, .3, master, 5); const o = ctx.createOscillator(), g = ctx.createGain(); o.type = 'sawtooth'; o.frequency.setValueAtTime(happy ? 900 + i * 90 : 620, s); o.frequency.linearRampToValueAtTime(happy ? 1100 : 480, s + .05); g.gain.setValueAtTime(.045, s); g.gain.exponentialRampToValueAtTime(.001, s + .06); o.connect(g).connect(master); o.start(s); o.stop(s + .07); } }),
    crackle: go(t => hiss(t, 900 + Math.random() * 2400, .03, .1 + Math.random() * .12, master, 3)),
    whoosh: go(t => hiss(t, 520, .8, .4, master, .8)),
  };
})();
