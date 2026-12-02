// Exports every .slide in slides.html to export/NN-name.png at 1080x1440 (Instagram 3:4).
// Run from anywhere:  node carousel/sale-agent/render.mjs      (SCALE=2 for a 2160x2880 master)
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const { chromium } = createRequire(import.meta.url)('playwright');

const dir = path.dirname(fileURLToPath(import.meta.url));
const out = path.join(dir, 'export');
const names = ['cover', 'report', 'step1-watchlist', 'step2-rules', 'step3-reality-check', 'step4-automation', 'step5-test-run', 'cta'];
const scale = Number(process.env.SCALE || 1);

fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1200, height: 1500 }, deviceScaleFactor: scale });
await page.goto(pathToFileURL(path.join(dir, 'slides.html')).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(300);

const slides = await page.$$('.slide');
for (let i = 0; i < slides.length; i++) {
  const file = path.join(out, `${String(i + 1).padStart(2, '0')}-${names[i] || 'slide'}.png`);
  await slides[i].screenshot({ path: file });
  console.log('wrote', path.relative(process.cwd(), file));
}
await browser.close();
