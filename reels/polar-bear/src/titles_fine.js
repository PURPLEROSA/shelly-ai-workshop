// node titles_fine.js OUTDIR [cameras in dark ink]   The quiet English captions of the beach version, each a transparent 1080x1920 picture. Fraunces and Hanken Grotesk (SIL OFL) from build/fonts.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const out = process.argv[2], F = path.join(__dirname, '../build/fonts'), INK = '#2A1B1A', DARK = new Set((process.argv[3] || '').split(',').filter(Boolean).map(Number)); fs.mkdirSync(out, { recursive: true });   // cameras whose sky is too bright for white
const N = [['Tracking shot', 'running ahead'], ['Low angle', 'left on the ground'], ['Top shot', 'straight down'], ['Dutch angle', 'crooked on purpose'], ['Rack focus', 'focus jumps too'], ['Silhouette', 'into the sun'], ['Crash zoom', 'straight to the face'], ['Skate cam', 'bolted to the boot'], ['Dolly zoom', 'the beach runs away'], ['360° orbit', 'all the way round'], ['FPV drone', 'under the arms'], ['POV', 'from the bear’s head']];
const src = f => `url(data:font/woff2;base64,${fs.readFileSync(`${F}/${f}.woff2`).toString('base64')})`, X = 74, BAR = 204;
const fr = (style, w, size, lh, opsz) => `font:${style} ${w} ${size}px/${lh} FR;font-variation-settings:"opsz" ${opsz};`;                                   // Fraunces is drawn thinner the larger it is meant to be seen: the numerals take the hairline cut, small words a sturdier one
const css = ['italic', 'normal'].map(s => `@font-face{font-family:FR;font-weight:100 900;font-style:${s};src:${src('fraunces-opsz-' + s)}}`).join('') + [300, 400].map(w => `@font-face{font-family:H;font-weight:${w};src:${src(`hanken-grotesk-${w}-normal`)}}`).join('') + `
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:transparent;position:relative;overflow:hidden;color:#fff;font-feature-settings:"lnum"}
.k{color:${INK}}
.tag{position:absolute;left:${X}px;top:210px}.num{${fr('italic', 130, 322, .80, 144)}letter-spacing:-.02em;width:max-content}.name{${fr('normal', 300, 57, 1, 60)}letter-spacing:-.012em;margin-top:32px}.sub{font:300 34px/1.2 H;letter-spacing:.006em;margin-top:12px}
.bar{position:relative;width:${BAR}px;height:2px;margin-top:26px}.bar:before{content:"";position:absolute;inset:0;background:currentColor;opacity:.32}.bar i{position:absolute;top:-1px;height:4px;width:${BAR / 12}px;background:currentColor}
.hook{position:absolute;left:0;right:0;top:210px;text-align:center;word-spacing:.17em;color:${INK}}.hook .a{${fr('normal', 200, 140, 1, 144)}letter-spacing:-.028em}.hook .b{${fr('italic', 160, 140, 1, 144)}letter-spacing:-.022em;margin-top:22px}
.band{word-spacing:.05em;position:absolute;left:0;right:0;top:800px;height:320px;background:#FFD0E0;color:#3B0A2A;text-align:center;display:flex;flex-direction:column;justify-content:center}.band .q{${fr('normal', 260, 82, 1, 110)}letter-spacing:-.022em}.band em{font-style:italic;margin-left:.05em}.band .c{font:400 32px/1 H;letter-spacing:.01em;margin-top:32px}
.w{text-shadow:0 0 26px rgba(70,28,20,.34),0 0 5px rgba(70,28,20,.16)}.cell{position:absolute;${fr('italic', 220, 92, .8, 110)}}`;
(async () => {
  const br = await chromium.launch(), p = await br.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const shot = async (n, h) => {
    await p.setContent(`<!doctype html><meta charset=utf-8><style>${css}</style><body>${h}</body>`); await p.evaluate(() => document.fonts.ready);
    await p.evaluate(x => document.querySelectorAll('.num').forEach(e => { const c = document.createElement('canvas').getContext('2d'); c.font = 'italic 130 322px FR'; e.style.marginLeft = c.measureText(e.textContent).actualBoundingBoxLeft - 3 + 'px'; }), X);   // ink, not its box, stands on the margin
    await p.waitForTimeout(40); await p.screenshot({ path: `${out}/${n}.png`, omitBackground: true });
  };
  const hook = (a, b) => `<div class=hook><div class=a style="visibility:${a}">Same jump.</div><div class=b style="visibility:${b}">12 different films.</div></div>`; await shot('hook1', hook('visible', 'hidden')); await shot('hook2', hook('visible', 'visible')); await shot('hook3', hook('hidden', 'visible'));
  const ink = k => DARK.has(k + 1) ? 'k' : 'w';
  for (let k = 0; k < 12; k++) await shot('n' + String(k + 1).padStart(2, '0'), `<div class="tag ${ink(k)}" style="${k == 11 ? 'left:692px;top:132px' : k == 10 ? 'left:692px' : ''}"><div class=num>${k + 1}</div><div class=name>${N[k][0]}</div><div class=sub>${N[k][1]}</div><div class=bar><i style="left:${k * BAR / 12}px"></i></div></div>`);
  await shot('cells', N.map((_, k) => `<div class="cell ${ink(k)}" style="left:${(k % 3) * 360 + (k > 9 ? 232 : 24)}px;top:${[0, 400, 1120, 1520][Math.floor(k / 3)] + 28}px">${k + 1}</div>`).join('')); await shot('band', `<div class=band><div class=q>Which number is <em>pure cinema?</em></div><div class=c>Shelly Or Gisser · SHOTCALLER · Blender + Claude</div></div>`);
  await br.close();
})();
