// Merge the three mailer dielines into one true-scale PDF (one sheet per page).
// Usage: node brandbook/tools/mailer_pdf.js
const {chromium} = require('playwright');
const fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../packaging/mailer-0427');
const files = ['dieline-outside-premium.svg', 'dieline-inside.svg', 'dieline-outside-kraft.svg'];
(async () => {
  const svg0 = fs.readFileSync(path.join(dir, files[0]), 'utf8');
  const [, w, h] = svg0.match(/width="([\d.]+)mm" height="([\d.]+)mm"/);
  const pages = files.map(f => `<section>${fs.readFileSync(path.join(dir, f), 'utf8')}</section>`).join('');
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    @page{size:${w}mm ${h}mm;margin:0} html,body{margin:0}
    section{width:${w}mm;height:${h}mm;break-after:page;overflow:hidden} section:last-child{break-after:auto}
    section svg{display:block;width:${w}mm;height:${h}mm}</style></head><body>${pages}</body></html>`;
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(html);
  await p.pdf({path: path.join(dir, 'Olde-Worlde-Mailer-0427-dielines.pdf'), width: w + 'mm', height: h + 'mm', printBackground: true, preferCSSPageSize: true});
  await b.close(); console.log('pdf', w, 'x', h, 'mm');
})();
