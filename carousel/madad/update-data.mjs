// Refreshes data.js from the live public index (madad-hamivtzaim.vercel.app/madad.js).
// Keeps only what the slides draw: no store names, no product names, no URLs.
// Run:  node carousel/madad/update-data.mjs   then   node carousel/madad/render.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SRC = process.argv[2] || 'https://madad-hamivtzaim.vercel.app/madad.js';
const dir = path.dirname(fileURLToPath(import.meta.url));

const raw = SRC.startsWith('http') ? await (await fetch(SRC)).text() : fs.readFileSync(SRC, 'utf8');
const m = JSON.parse(raw.slice(raw.indexOf('{'), raw.lastIndexOf('}') + 1));

// The clearest "written vs real" case: a struck-through price that was not the pre-sale price.
const gap = d => d.claimed - d.real;
const ex = m.deals.filter(d => d.strike && !d.strike_ok && d.claimed).sort((a, b) => gap(b) - gap(a))[0];

const out = {
  updated: m.updated,
  last_day: m.last_day,
  event: m.event,
  overall: m.overall,
  n_products: m.n_products,
  n_stores: m.n_stores,
  raised_count: m.raised_count,
  cats: m.cats.map(c => ({ name: c.name, n: c.n, now: c.now, chg: c.chg, series: c.series })),
  example: ex ? { strike: ex.strike, before: ex.before, now: ex.now, claimed: ex.claimed, real: ex.real } : null,
};
fs.writeFileSync(path.join(dir, 'data.js'), 'window.MADAD=' + JSON.stringify(out) + ';\n');
console.log(`data.js written · updated ${out.updated} · ${out.overall.length} days · ${out.cats.length} categories · example`, out.example);
