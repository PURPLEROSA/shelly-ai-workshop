// Render a reel's frames with headless Chromium.
//   node scripts/render.mjs <id> --snap 0,1.2,3.5 [--safe]      -> work/<id>/snaps/*.jpg (+ a contact sheet)
//   node scripts/render.mjs <id> --frames [--workers 3]         -> work/<id>/out/%05d.jpg (every frame)
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const id = args[0];
const opt = (k, d) => { const i = args.indexOf('--' + k); return i < 0 ? d : (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true); };
const ROOT = process.cwd();
const data = JSON.parse(fs.readFileSync(`work/${id}/data.json`, 'utf8'));

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const p = path.normalize(path.join(ROOT, decodeURIComponent(req.url.split('?')[0])));
  if (!p.startsWith(ROOT)) { res.writeHead(403); return res.end(); }
  fs.readFile(p, (err, buf) => {
    if (err) { res.writeHead(404); return res.end('nf'); }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(buf);
  });
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const url = `http://127.0.0.1:${port}/template/reel.html?id=${id}${opt('safe') ? '&safe=1' : ''}`;

const browser = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-lcd-text', '--font-render-hinting=none'] });
async function newPage() {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('pageerror', (e) => console.error('PAGE ERROR', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('console:', m.text()); });
  await page.goto(url);
  await page.waitForFunction('window.REEL_READY === true', null, { timeout: 60000 });
  return page;
}

if (opt('snap')) {
  const times = String(opt('snap')).split(',').map(Number);
  const dir = `work/${id}/snaps${opt('safe') ? '_safe' : ''}`;
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const page = await newPage();
  let k = 0;
  for (const t of times) {
    const f = Math.min(data.nframes - 1, Math.round(t * data.fps));
    await page.evaluate((f) => window.seekFrame(f), f);
    await page.screenshot({ path: `${dir}/${String(k++).padStart(2, '0')}_${t.toFixed(2)}.jpg`, type: 'jpeg', quality: 88 });
  }
  await page.close();
  console.log('snaps', dir, times.length);
} else {
  const workers = Number(opt('workers', 3));
  const dir = `work/${id}/out`;
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  let done = 0;
  const from = Number(opt('from', 0)), to = Number(opt('to', data.nframes));
  await Promise.all([...Array(workers)].map(async (_, w) => {
    const page = await newPage();
    const n = to - from, a = from + Math.floor((n * w) / workers), b = from + Math.floor((n * (w + 1)) / workers);
    for (let f = a; f < b; f++) {
      await page.evaluate((f) => window.seekFrame(f), f);
      await page.screenshot({ path: `${dir}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 96 });
      if (++done % 150 === 0) console.log(`${done}/${n} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    await page.close();
  }));
  console.log('rendered', to - from, 'frames in', ((Date.now() - t0) / 1000).toFixed(0), 's');
}
await browser.close();
server.close();
