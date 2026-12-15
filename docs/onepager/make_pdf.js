// docs/html/<이름>/index.html을 A4 가로 PDF(<이름>.pdf)로 만든다.
// node docs/onepager/make_pdf.js [이름=work-plan-brief] [배율=0.8]
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const name = process.argv[2] || 'work-plan-brief';
  const scale = Number(process.argv[3] || 0.8);
  const dir = path.resolve(__dirname, '..', 'html', name);
  const out = path.join(dir, name + '.pdf');
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(dir, 'index.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'print', colorScheme: 'light' });
  await p.pdf({ path: out, preferCSSPageSize: true, scale, printBackground: true });
  await b.close();
  console.log(out);
})();
