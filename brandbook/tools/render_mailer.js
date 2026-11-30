// Render stills of the 3D mailer page. Files are served through Playwright routing
// (no local server), so WebGL can read the panel textures without a tainted canvas.
// Usage: node brandbook/tools/render_mailer.js <out_dir>
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../packaging/mailer-0427');
const out = process.argv[2] || path.join(root, 'renders');
fs.mkdirSync(out, {recursive: true});
const types = {'.html': 'text/html', '.svg': 'image/svg+xml', '.json': 'application/json', '.png': 'image/png'};
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const shots = [
    ['mailer-closed-premium.png', '', null],
    ['mailer-open-premium.png', '#open', null],
    ['mailer-flat-premium.png', '#flat', null],
    ['mailer-folding-premium.png', '#mid', null],
    ['mailer-closed-kraft.png', '#kraft', null],
  ];
  for (const [name, hash, button] of shots) {
    const p = await b.newPage({viewport: {width: 1600, height: 1000}, deviceScaleFactor: 1});
    p.on('pageerror', e => console.log('pageerror', e.message));
    p.on('console', m => { if (m.type() === 'error') console.log('console', m.text()); });
    await p.route('http://mailer.local/**', r => {
      const rel = decodeURIComponent(new URL(r.request().url()).pathname).replace(/^\//, '') || 'index.html';
      const f = path.join(root, rel);
      if (!fs.existsSync(f)) return r.fulfill({status: 404, body: ''});
      let body = fs.readFileSync(f);
      if (rel === 'index.html') body = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' + body;
      r.fulfill({status: 200, contentType: types[path.extname(f)] || 'application/octet-stream', body});
    });
    await p.goto('http://mailer.local/index.html' + hash, {waitUntil: 'networkidle'});
    await p.waitForFunction(() => /Premium|Kraft/.test(document.getElementById('status').textContent), null, {timeout: 60000});
    if (button) await p.click('#' + button);
    await p.waitForTimeout(2500);
    const stage = await p.$('.stage');
    await stage.screenshot({path: path.join(out, name)});
    console.log('wrote', name);
    await p.close();
  }
  await b.close();
})();
