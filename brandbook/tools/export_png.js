// Render every logo SVG in assets/logo to a transparent PNG at print-ready width.
// Usage: node brandbook/tools/export_png.js
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../assets/logo');
const out = path.join(dir, 'png');
fs.mkdirSync(out, {recursive: true});
const WIDTH = {wordmark: 4000, 'lockup-horizontal': 4000, 'lockup-stacked': 3000, dial: 2000, seal: 3000};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({deviceScaleFactor: 1});
  for (const f of fs.readdirSync(dir).filter(n => n.endsWith('.svg'))) {
    const kind = Object.keys(WIDTH).find(k => f.includes(k));
    const svg = fs.readFileSync(path.join(dir, f), 'utf8');
    const vb = svg.match(/viewBox="([\d.\s-]+)"/)[1].split(/\s+/).map(Number);
    const w = WIDTH[kind], h = Math.round(w * vb[3] / vb[2]);
    await p.setViewportSize({width: w, height: h});
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace('<svg ', `<svg width="${w}" height="${h}" style="display:block" `)}</body></html>`);
    await p.screenshot({path: path.join(out, f.replace('.svg', '.png')), omitBackground: true, clip: {x: 0, y: 0, width: w, height: h}});
    console.log(f, w + 'x' + h);
  }
  await b.close();
})();
