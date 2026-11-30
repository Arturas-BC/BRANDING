// Record the mailer showcase film frame by frame from the real fold model (film mode).
// Usage: node brandbook/tools/film_mailer.js <frames_dir> [fps] [width] [height]
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../packaging/mailer-0427');
const out = process.argv[2]; const FPS = +(process.argv[3] || 25);
const WIDTH = +(process.argv[4] || 1920), HEIGHT = +(process.argv[5] || 1080);
fs.mkdirSync(out, {recursive: true});
const types = {'.html': 'text/html', '.svg': 'image/svg+xml', '.json': 'application/json', '.png': 'image/png', '.mp3': 'audio/mpeg'};

// ---------- timeline (seconds) ----------
const T = {title: [0, 3.6], fold: [3.6, 11.6], orbit: [11.6, 15.6], open: [15.6, 19.6], swap: [19.6, 20.4],
           kOrbit: [20.4, 23.6], kOpen: [23.6, 26.8], both: [26.8, 31.0], end: [31.0, 34.5]};
const DUR = T.end[1];
const clamp = x => Math.max(0, Math.min(1, x));
const ease = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const seg = (t, [a, b]) => clamp((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
const lerp3 = (a, b, k) => a.map((v, i) => lerp(v, b[i], k));
const orbit = (tgt, r, h, deg) => [tgt[0] + r * Math.sin(deg * Math.PI / 180), h, tgt[2] + r * Math.cos(deg * Math.PI / 180)];

const FRONT = {cam: [255, 200, 400], tgt: [0, 38, 0]};
const FLAT = {cam: [40, 980, 380], tgt: [0, 0, -95]};
const OPEN = {cam: [-430, 470, 600], tgt: [0, 75, -35]};

function state(t) {
  const s = {fold: 1, open: 0, two: false, one: true, overlay: null};
  if (t < T.title[1]) { s.one = false; s.cam = FRONT.cam; s.tgt = FRONT.tgt; s.overlay = {kind: 'title', a: seg(t, [0.2, 1.4]), out: seg(t, [3.0, 3.6])}; return s; }
  if (t < T.fold[1]) {
    const k = seg(t, T.fold), e = ease(k);
    s.fold = ease(seg(t, [T.fold[0] + .6, T.fold[1] - .4]));
    const c = ease(seg(t, [T.fold[0] + 1.2, T.fold[1]]));
    s.cam = lerp3(FLAT.cam, FRONT.cam, c); s.tgt = lerp3(FLAT.tgt, FRONT.tgt, c);
    s.overlay = {kind: 'cap', label: 'Premium · E-flute', line: 'Folded from the real dieline.', a: seg(t, [T.fold[0] + .3, T.fold[0] + 1.2]) * (1 - seg(t, [T.fold[1] - .8, T.fold[1]]))};
    return s;
  }
  if (t < T.orbit[1]) {
    const k = ease(seg(t, T.orbit)); const d = Math.hypot(FRONT.cam[0], FRONT.cam[2]);
    const a0 = Math.atan2(FRONT.cam[0], FRONT.cam[2]) * 180 / Math.PI;
    s.cam = orbit(FRONT.tgt, d, lerp(FRONT.cam[1], 170, k), a0 - 95 * k); s.tgt = FRONT.tgt;
    s.overlay = {kind: 'cap', label: 'Premium · Kiln black and brass', line: 'The front flap carries the wordmark.', a: seg(t, [T.orbit[0], T.orbit[0] + .6]) * (1 - seg(t, [T.orbit[1] - .5, T.orbit[1]]))};
    return s;
  }
  if (t < T.swap[0]) {
    const d = Math.hypot(FRONT.cam[0], FRONT.cam[2]); const a0 = Math.atan2(FRONT.cam[0], FRONT.cam[2]) * 180 / Math.PI;
    const from = orbit(FRONT.tgt, d, 170, a0 - 95);
    const k = ease(seg(t, T.open)); s.open = ease(seg(t, [T.open[0] + .3, T.open[1] - .3]));
    s.cam = lerp3(from, OPEN.cam, k); s.tgt = lerp3(FRONT.tgt, OPEN.tgt, k);
    s.overlay = {kind: 'cap', label: 'Inside · white liner', line: 'Made to be touched.', a: seg(t, [T.open[0] + .8, T.open[0] + 1.5])};
    return s;
  }
  if (t < T.swap[1]) { s.open = 1; s.cam = OPEN.cam; s.tgt = OPEN.tgt; s.overlay = {kind: 'wipe', a: Math.sin(Math.PI * seg(t, T.swap))}; s.swap = t >= (T.swap[0] + T.swap[1]) / 2; return s; }
  if (t < T.kOrbit[1]) {
    const k = ease(seg(t, T.kOrbit)); s.open = 1 - ease(seg(t, [T.kOrbit[0], T.kOrbit[0] + 1.4]));
    const d = Math.hypot(FRONT.cam[0], FRONT.cam[2]); const a0 = Math.atan2(FRONT.cam[0], FRONT.cam[2]) * 180 / Math.PI;
    const a = lerp(a0 + 40, a0 - 30, k);
    s.cam = lerp3(OPEN.cam, orbit(FRONT.tgt, d, 210, a), ease(seg(t, [T.kOrbit[0], T.kOrbit[0] + 1.6])));
    s.tgt = lerp3(OPEN.tgt, FRONT.tgt, ease(seg(t, [T.kOrbit[0], T.kOrbit[0] + 1.6])));
    s.overlay = {kind: 'cap', label: 'Kraft · one colour', line: 'The same system, for volume.', a: seg(t, [T.kOrbit[0] + .4, T.kOrbit[0] + 1.1]) * (1 - seg(t, [T.kOrbit[1] - .4, T.kOrbit[1]]))};
    return s;
  }
  if (t < T.kOpen[1]) {
    const d = Math.hypot(FRONT.cam[0], FRONT.cam[2]); const a0 = Math.atan2(FRONT.cam[0], FRONT.cam[2]) * 180 / Math.PI;
    const from = orbit(FRONT.tgt, d, 210, a0 - 30); const k = ease(seg(t, T.kOpen));
    s.open = ease(seg(t, [T.kOpen[0] + .2, T.kOpen[1] - .4]));
    s.cam = lerp3(from, OPEN.cam, k); s.tgt = lerp3(FRONT.tgt, OPEN.tgt, k);
    s.overlay = {kind: 'cap', label: 'Kraft · unprinted inside', line: 'Lower cost, same structure.', a: seg(t, [T.kOpen[0] + .5, T.kOpen[0] + 1.2]) * (1 - seg(t, [T.kOpen[1] - .4, T.kOpen[1]]))};
    return s;
  }
  if (t < T.both[1]) {
    const k = ease(seg(t, T.both));
    s.two = true; s.x1 = -150; s.x2 = 150; s.r1 = -.12; s.r2 = .12;
    s.open = 0; s.open2 = 0;
    s.cam = [lerp(-110, 130, k), lerp(270, 220, k), lerp(640, 600, k)]; s.tgt = [0, 35, 0];
    s.overlay = {kind: 'cap', label: 'Premium and kraft', line: 'Two finishes, one dieline.', a: seg(t, [T.both[0] + .4, T.both[0] + 1.1]) * (1 - seg(t, [T.both[1] - .5, T.both[1]]))};
    return s;
  }
  s.one = false; s.cam = FRONT.cam; s.tgt = FRONT.tgt; s.overlay = {kind: 'end', a: seg(t, [T.end[0], T.end[0] + 1.0])};
  return s;
}

function overlayHTML(o) {
  if (!o) return '';
  const mono = "font-family:'IBM Plex Mono',monospace;letter-spacing:.18em;text-transform:uppercase";
  if (o.kind === 'title' || o.kind === 'end') {
    const a = o.kind === 'title' ? o.a * (1 - o.out) : o.a;
    const sub = o.kind === 'title'
      ? `<div style="${mono};font-size:15px;color:#5F5B55;margin-top:34px">The mailer · FEFCO 0427 · 200 × 125 × 75 mm</div>`
      : `<div style="font-family:'Bodoni Moda',serif;font-style:italic;font-size:44px;color:#141312;margin-top:30px">Made to be touched.</div>
         <div style="${mono};font-size:13px;color:#5F5B55;margin-top:26px">oldeworlde.eu</div>
         <div style="font-family:'Jost',sans-serif;font-size:12px;color:#8C8A86;margin-top:40px;letter-spacing:.02em">OLDE WORLDE is a registered trade mark of URBN SPLY CO LTD in the United Kingdom and the European Union.</div>`;
    return `<div style="position:absolute;inset:0;display:grid;place-items:center;text-align:center;background:radial-gradient(120% 90% at 50% 20%,#E6E3DD,#C9C5BD);opacity:${a}">
      <div style="display:grid;justify-items:center"><img src="olde-worlde-wordmark-kiln.svg" style="width:46vw;transform:translateY(${(1 - a) * 14}px)">${sub}</div></div>`;
  }
  if (o.kind === 'wipe') return `<div style="position:absolute;inset:0;background:#D9D6D0;opacity:${o.a}"></div>`;
  return `<div style="position:absolute;left:64px;bottom:58px;opacity:${o.a};transform:translateY(${(1 - o.a) * 10}px);display:grid;gap:12px">
    <div style="${mono};font-size:14px;color:#5F5B55">${o.label}</div>
    <div style="font-family:'Bodoni Moda',serif;font-size:46px;line-height:1.05;color:#141312">${o.line}</div></div>
    <img src="olde-worlde-wordmark-kiln.svg" style="position:absolute;right:64px;top:52px;width:250px;opacity:.9">`;
}

(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: {width: WIDTH, height: HEIGHT}, deviceScaleFactor: 1});
  p.on('pageerror', e => console.log('pageerror', e.message));
  await p.route('http://mailer.local/**', r => {
    const rel = decodeURIComponent(new URL(r.request().url()).pathname).replace(/^\//, '') || 'index.html';
    const f = path.join(root, rel);
    if (!fs.existsSync(f)) return r.fulfill({status: 404, body: ''});
    let body = fs.readFileSync(f);
    if (rel === 'index.html') body = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + body;
    r.fulfill({status: 200, contentType: types[path.extname(f)] || 'application/octet-stream', body});
  });
  await p.goto('http://mailer.local/index.html#film', {waitUntil: 'networkidle'});
  await p.waitForFunction(() => window.__filmReady === true, null, {timeout: 120000});
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => window.__film.second('kraft'));
  const N = Math.round(DUR * FPS); let swapped = false; const t0 = Date.now();
  const start = +(process.argv[6] || 0);
  for (let i = start; i < N; i++) {
    const t = i / FPS, s = state(t);
    if (s.swap && !swapped) { await p.evaluate(() => window.__film.finish('kraft')); swapped = true; }
    if (!s.swap && t >= T.swap[1] && !swapped) { await p.evaluate(() => window.__film.finish('kraft')); swapped = true; }
    if (t >= T.both[0] && swapped !== 'both') { await p.evaluate(() => window.__film.finish('premium')); swapped = 'both'; }
    await p.evaluate(([st, html]) => { document.getElementById('filmOverlay').innerHTML = html; window.__film.frame(st); }, [s, overlayHTML(s.overlay)]);
    await p.screenshot({path: path.join(out, `f${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 92});
    if (i % 50 === 0) console.log(`frame ${i}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  await b.close();
  console.log('done', N, 'frames');
})();
