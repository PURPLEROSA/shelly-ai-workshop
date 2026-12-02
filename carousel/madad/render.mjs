// Exports every .slide in slides.html to export/NN-name.png at 1080x1440 (Instagram 3:4).
// Run from anywhere:  node carousel/madad/render.mjs      (SCALE=2 for a 2160x2880 master)
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const { chromium } = createRequire(import.meta.url)('playwright');

const dir = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(dir, 'export');
const names = ['cover', 'index', 'stores', 'real-discounts', 'no-discounts', 'written-vs-real', 'method', 'cta'];
const scale = Number(process.env.SCALE || 1);

fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: scale });
const errors = [];
page.on('pageerror', e => errors.push(String(e)));
await page.goto(pathToFileURL(path.join(dir, 'slides.html')).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(300);

const slides = await page.$$('.slide');
for (let i = 0; i < slides.length; i++) {
  const file = path.join(out, `${String(i + 1).padStart(2, '0')}-${names[i] || 'slide'}.png`);
  await slides[i].screenshot({ path: file });
  console.log('wrote', path.relative(process.cwd(), file));
}
// A slide whose content is taller than the frame would be silently cropped: report it.
const overflow = await page.$$eval('.slide', els => els.map((el, i) => {
  const box = el.getBoundingClientRect(), pad = parseFloat(getComputedStyle(el).paddingBottom);
  const kids = [...el.children].filter(c => !c.classList.contains('glow'));
  const bottom = Math.max(...kids.map(c => c.getBoundingClientRect().bottom));
  return [i + 1, Math.round(bottom - (box.bottom - pad))];
}).filter(x => x[1] > 0));
if (overflow.length) console.log('OVERFLOW (slide, px):', JSON.stringify(overflow));
if (errors.length) console.log('PAGE ERRORS:', errors);
await browser.close();
