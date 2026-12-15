// 한 장 요약 HTML을 A4 가로 1쪽 PDF로 만든다.
// node docs/onepager/make_pdf.js
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const dir = path.resolve(__dirname, '..', 'html', 'work-plan-brief');
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + path.join(dir, 'index.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'print', colorScheme: 'light' });
  await p.pdf({ path: path.join(dir, 'work-plan-brief.pdf'), preferCSSPageSize: true, scale: 0.8, printBackground: true });
  await b.close();
  console.log(path.join(dir, 'work-plan-brief.pdf'));
})();
