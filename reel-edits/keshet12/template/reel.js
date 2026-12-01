/* Deterministic reel renderer: window.seekFrame(f) draws frame f (footage frame + every overlay) and resolves when ready. */
(async function () {
  const q = new URLSearchParams(location.search);
  const id = q.get('id');
  await new Promise((res, rej) => { const s = document.createElement('script'); s.src = `/work/${id}/data.js`; s.onload = res; s.onerror = rej; document.head.appendChild(s); });
  const D = window.REEL, FPS = D.fps;
  if (q.get('safe')) document.body.classList.add('safe');
  const $ = (s) => document.querySelector(s);
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
  const ltrWrap = (w) => w.replace(/([A-Za-z0-9@_.]+)/g, '<span class="ltr">$1</span>');
  const root = document.documentElement;

  // ---------- static content
  $('#kicker span').textContent = D.kicker;
  $('#sting .st-k span').textContent = D.kicker;
  $('#nametag .nm b').textContent = D.name;
  $('#nametag .rl > span').innerHTML = ltrWrap(D.role);
  $('#endcard .hd').textContent = D.handle;
  $('#bug .hd').textContent = D.handle;
  $('#endcard .ec-name').textContent = D.name;
  $('#endcard .ec-role').innerHTML = ltrWrap(D.role);
  const titleHtml = D.title.map((ln) => '<span class="tl">' + ln.map((tk) => `<span class="${tk.p ? 'p' : ''}">${ltrWrap(tk.w)}</span>`).join('') + '</span>').join('');
  $('#title').innerHTML = `<div class="kick"><i></i><span>${D.kicker}</span></div>` + titleHtml + '<div class="rule"></div>';
  $('#sting .st-t').innerHTML = titleHtml;
  $('#sting .st-s').textContent = D.name + ' ב״חדשות הבוקר״';

  const hasRow = !!(D.chips || D.path);
  root.style.setProperty('--capY', hasRow ? '1272px' : '1302px');
  root.style.setProperty('--capSize', hasRow ? '86px' : '100px');

  // captions
  const caps = $('#caps');
  D.caps.forEach((c) => {
    const g = el('div', 'g' + (c.q ? ' q' : ''));
    if (c.q) g.appendChild(el('div', 'ql', `<i></i><span>${c.q === true ? 'השאלה' : c.q}</span>`));
    c.lines.forEach((ln) => {
      const l = el('div', 'ln');
      ln.forEach((tk) => { const w = el('span', 'w' + (tk.p ? ' p' : '') + (tk.s ? ' s' : ''), ltrWrap(tk.w)); tk.el = w; l.appendChild(w); });
      g.appendChild(l);
    });
    c.el = g; caps.appendChild(g);
  });
  // slam
  if (D.slam) {
    const s = $('#slam');
    D.slam.lines.forEach((ln) => {
      const l = el('div', 'ln' + (ln.some((t) => t.p) ? ' big' : ''));
      ln.forEach((tk) => { const w = el('span', 'w' + (tk.p ? ' p' : ''), ltrWrap(tk.w)); tk.el = w; l.appendChild(w); });
      s.appendChild(l);
    });
  }
  // chips row
  const row = D.chips || D.path;
  const chipEls = [];
  if (row) {
    const c = $('#chips');
    row.forEach((it, i) => {
      if (D.path && i > 0) c.appendChild(el('span', 'arrow', '←'));
      const ch = el('div', 'chip', `<span class="n">${i + 1}</span><span class="lb">${ltrWrap(it.label)}</span><span class="ring"></span>`);
      c.appendChild(ch); chipEls.push(ch);
    });
  }
  // safe guide
  const safe = $('#safe');
  [[0, 0, 1080, 220], [0, 1470, 1080, 450], [0, 220, 35, 1250], [1045, 220, 35, 935], [980, 1155, 100, 315]].forEach(([x, y, w, h]) => {
    const i = el('i'); i.style.cssText = `left:${x}px;top:${y}px;width:${w}px;height:${h}px`; safe.appendChild(i);
  });

  await document.fonts.ready;
  await Promise.all(['900 100px Heebo', '800 100px Heebo', '700 30px Heebo', '500 30px Heebo'].map((f) => document.fonts.load(f, 'שלום AI')));

  // fit long caption lines into the safe width
  const MAXW = 900;
  D.caps.forEach((c) => {
    c.el.style.visibility = 'visible';
    const w = Math.max(...[...c.el.querySelectorAll('.ln')].map((l) => l.scrollWidth));
    if (w > MAXW) c.el.querySelectorAll('.ln').forEach((l) => { l.style.fontSize = `calc(var(--capSize) * ${(MAXW / w).toFixed(4)})`; });
    c.el.style.visibility = '';
  });
  if (D.slam) {
    const s = $('#slam'); s.style.visibility = 'visible';
    s.querySelectorAll('.ln').forEach((l) => { const w = l.scrollWidth; if (w > 960) l.style.fontSize = (parseFloat(getComputedStyle(l).fontSize) * 960 / w).toFixed(1) + 'px'; });
    s.style.visibility = '';
  }
  ['#title .tl', '#sting .st-t .tl'].forEach((sel) => document.querySelectorAll(sel).forEach((l) => {
    const lim = sel.startsWith('#title') ? 950 : 990; const w = l.scrollWidth;
    if (w > lim) l.style.fontSize = (parseFloat(getComputedStyle(l).fontSize) * lim / w).toFixed(1) + 'px';
  }));

  gsap.set('#nametag .nmclip b', { yPercent: 110 });
  gsap.set('#nametag .rl > span', { yPercent: -110 });
  gsap.set('#nametag .nm', { '--bar': 0 });
  gsap.set(['#endcard .ec-ig', '#endcard .ec-handle', '#endcard .ec-name', '#endcard .ec-role'], { autoAlpha: 0 });
  gsap.set('#endcard .ec-line', { scaleX: 0 });

  // ---------- timeline (everything that animates)
  const tl = gsap.timeline({ paused: true, defaults: { ease: 'power3.out' } });
  const T = (t) => Math.max(0, t);
  const firstShot = D.shots[0];
  const endT = D.speech_end;

  // word pops
  const pop = (w, t, big) => tl.fromTo(w, { autoAlpha: 0, scale: big ? 1.35 : 1.22, filter: `blur(${big ? 26 : 18}px)` },
    { autoAlpha: 1, scale: 1, filter: 'blur(0px)', duration: big ? 0.26 : 0.2, immediateRender: false }, T(t));
  D.caps.forEach((c) => {
    tl.set(c.el, { autoAlpha: 1 }, T(c.t0 - 0.01));
    c.lines.forEach((ln) => ln.forEach((tk) => {
      pop(tk.el, tk.t, false);
      if (tk.s) tl.fromTo(tk.el, { '--strike': 0 }, { '--strike': 1, duration: 0.22, ease: 'power2.inOut', immediateRender: false }, tk.t + 0.16);
    }));
    const out = Math.min(0.1, (c.t1 - c.t0) / 4);
    tl.to(c.el, { autoAlpha: 0, filter: 'blur(10px)', duration: out, ease: 'power1.in' }, c.t1 - out - 0.002);
    tl.set(c.el, { autoAlpha: 0 }, c.t1 - 0.002);
  });

  // shots: visibility of mode-bound elements + cut flashes
  let seenTight = false, tagT = null;
  D.shots.forEach((sh, i) => {
    const t0 = i === 0 ? 0 : sh.t0 - 0.002;
    const wide = sh.mode === 'wide', tight = sh.mode === 'tight' || sh.mode === 'mid';
    tl.set('#title', { autoAlpha: wide ? 1 : 0 }, t0);
    tl.set('#kicker', { autoAlpha: tight ? 1 : 0 }, t0);
    tl.set('#panel', { autoAlpha: wide || tight || sh.mode === 'slam' ? 1 : 0 }, t0);
    tl.set('#sting', { autoAlpha: sh.mode === 'full' ? 1 : 0 }, t0);
    tl.set('#nametag', { autoAlpha: sh.tag ? 1 : 0 }, t0);
    if (sh.tag && !seenTight) { seenTight = true; tagT = sh.t0; }
    if (i > 0) tl.fromTo('#flash', { opacity: 1 }, { opacity: 0, duration: 0.22, ease: 'power1.out', immediateRender: false }, sh.t0 - 0.002);
    if (wide && i > 0 && D.shots[i - 1].mode !== 'full') tl.fromTo('#title', { scale: 1.04 }, { scale: 1, duration: 0.3, immediateRender: false }, sh.t0);
  });
  // title rule draw (first wide beat) + kicker
  const firstWide = D.shots.find((s) => s.mode === 'wide');
  tl.fromTo('#title .rule', { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: 'power2.out' }, firstWide.t0 + 0.05);
  // name tag entrance: name slides up from its mask, role follows
  if (tagT != null) {
    tl.fromTo('#nametag .nmclip b', { yPercent: 110 }, { yPercent: 0, duration: 0.42, ease: 'expo.out', immediateRender: false }, tagT + 0.06);
    tl.fromTo('#nametag .nm', { '--bar': 0 }, { '--bar': 1, duration: 0.34, ease: 'power2.out', immediateRender: false }, tagT + 0.04);
        tl.fromTo('#nametag .rl > span', { yPercent: -110 }, { yPercent: 0, duration: 0.42, ease: 'expo.out', immediateRender: false }, tagT + 0.2);
  }
  // sting
  const st = D.shots.find((s) => s.mode === 'full');
  if (st) {
    tl.fromTo('#sting .st-t', { scale: 1.07 }, { scale: 1, duration: 0.6, ease: 'power2.out' }, 0);
    tl.fromTo('#sting .st-s', { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: 0.3 }, 0.12);
  }
  // chips
  if (row) {
    const tightStory = D.shots.find((x) => row[0].t >= x.t0 - 1e-6 && row[0].t < x.t1) || D.shots.filter((x) => x.mode === 'tight').pop();   // the shot the row starts in
    if (D.path) {
      $('#chips').classList.add('path');
      const arrows = [...document.querySelectorAll('#chips .arrow')];
      tl.set('#chips', { autoAlpha: 1 }, Math.max(row[0].t - 0.05, tightStory.t0));
      row.forEach((it, i) => {
        const ch = chipEls[i];
        if (i > 0) {
          tl.fromTo(arrows[i - 1], { autoAlpha: 0, x: 16 }, { autoAlpha: 1, x: 0, duration: 0.25, immediateRender: false }, it.t - 0.06);
          tl.set(chipEls[i - 1], { className: 'chip done' }, it.t);
        }
        tl.set(ch, { className: 'chip on', autoAlpha: 1 }, it.t);
        tl.fromTo(ch.querySelector('.lb'), { opacity: 0, filter: 'blur(10px)' }, { opacity: 1, filter: 'blur(0px)', duration: 0.22, immediateRender: false }, it.t);
        tl.fromTo(ch, { scale: 1.14 }, { scale: 1, duration: 0.32, ease: 'back.out(2)', immediateRender: false }, it.t);
        tl.fromTo(ch.querySelector('.ring'), { opacity: 1, scale: 1 }, { opacity: 0, scale: 1.22, duration: 0.45, ease: 'power2.out', immediateRender: false }, it.t);
      });
    } else {
      const showT = Math.max(row[0].t - 2.2, tightStory.t0 + 0.05);
      tl.set('#chips', { autoAlpha: 1 }, showT);
      tl.fromTo(chipEls, { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: 0.3, stagger: 0.06, immediateRender: false }, showT);
      row.forEach((it, i) => {
        const ch = chipEls[i];
        tl.set(ch, { className: 'chip on' }, it.t);
        tl.fromTo(ch.querySelector('.lb'), { opacity: 0, filter: 'blur(10px)' }, { opacity: 1, filter: 'blur(0px)', duration: 0.22, immediateRender: false }, it.t);
        tl.fromTo(ch, { scale: 1.12 }, { scale: 1, duration: 0.3, ease: 'back.out(2)', immediateRender: false }, it.t);
        tl.fromTo(ch.querySelector('.ring'), { opacity: 1, scale: 1 }, { opacity: 0, scale: 1.22, duration: 0.45, ease: 'power2.out', immediateRender: false }, it.t);
      });
    }
    tl.set('#chips', { autoAlpha: 0 }, endT - 0.002);
  }
  // slam
  if (D.slam) {
    const s0 = D.slam.t0;
    tl.set('#slam', { autoAlpha: 1 }, s0);
    tl.fromTo('#dim', { opacity: 0 }, { opacity: 0.66, duration: 0.3, ease: 'power2.out', immediateRender: false }, s0);
    D.slam.lines.forEach((ln) => ln.forEach((tk) => pop(tk.el, tk.t, tk.p)));
    tl.to('#slam', { autoAlpha: 0, filter: 'blur(18px)', scale: 1.05, duration: 0.17, ease: 'power1.in' }, endT - 0.02);
  }
  // handle bug (top left) for the closing seconds of the talk
  {
    const lastTalk = D.shots.filter((x) => x.mode === 'tight' || x.mode === 'mid').pop();
    const stop = D.slam ? D.slam.t0 : endT;
    const bt = Math.max(stop - 4.0, lastTalk.t0 + 0.4);
    if (stop - bt > 1.2) {
      tl.set('#bug', { autoAlpha: 1 }, bt);
      tl.fromTo('#bug', { x: -26, opacity: 0 }, { x: 0, opacity: 1, duration: 0.35, immediateRender: false }, bt);
      tl.set('#bug', { autoAlpha: 0 }, stop - 0.002);
    }
  }
  const shortEnd = D.nframes / FPS - endT < 0.7;
  // end card
  tl.set('#endcard', { autoAlpha: 1 }, endT - 0.002);
  tl.set(['#kicker', '#nametag', '#title'], { autoAlpha: 0 }, endT - 0.002);
  tl.to('#seam', { autoAlpha: 0, duration: 0.2, ease: 'power1.out' }, endT);
  tl.fromTo('#endcard', { opacity: 0 }, { opacity: 1, duration: 0.22, ease: 'power1.out', immediateRender: false }, endT);
  if (!shortEnd) tl.fromTo('#endcard .ec-ig', { scale: 0.6, autoAlpha: 0, rotation: -14 }, { scale: 1, autoAlpha: 1, rotation: 0, duration: 0.45, ease: 'back.out(1.8)', immediateRender: false }, endT + 0.13);
  if (!shortEnd) tl.fromTo('#endcard .ec-handle', { autoAlpha: 0, y: 26, filter: 'blur(12px)' }, { autoAlpha: 1, y: 0, filter: 'blur(0px)', duration: 0.34, immediateRender: false }, endT + 0.25);
  if (!shortEnd) tl.fromTo('#endcard .ec-line', { scaleX: 0 }, { scaleX: 1, duration: 0.42, ease: 'power2.out', immediateRender: false }, endT + 0.38);
  if (!shortEnd) tl.fromTo(['#endcard .ec-name', '#endcard .ec-role'], { autoAlpha: 0, y: 18 }, { autoAlpha: 1, y: 0, duration: 0.34, stagger: 0.09, immediateRender: false }, endT + 0.48);
  tl.fromTo('#endcard .ec-glow', { scale: 0.7, opacity: 0.4 }, { scale: 1.08, opacity: 1, duration: 2.2, ease: 'sine.out', immediateRender: false }, endT);
  tl.set({}, {}, D.nframes / FPS + 0.5);

  // ---------- footage placement (pure function of time)
  const vid = $('#vid');
  const ease3 = (x) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  const MODES = {
    wide: { s: D.scale.wide, cy: 255, ay: 255 * D.scale.wide, panel: D.panel.wide },
    tight: { s: D.scale.tight, cy: 232, ay: 232 * D.scale.tight, panel: D.panel.tight },
    mid: { s: 2.0, cy: 240, ay: 480, panel: 1060 },
    full: { s: 1920 / 720, cy: 360, ay: 960, panel: 1920 },
    slam: { s: 4.3, cy: 232, ay: 800, panel: 1920 },
  };
  function place(t) {
    let i = D.shots.findIndex((s) => t >= s.t0 - 1e-6 && t < s.t1 - 1e-6);
    let sh = i >= 0 ? D.shots[i] : D.shots[D.shots.length - 1];
    if (i < 0) i = D.shots.length - 1;
    const ended = t >= endT - 1e-6;
    const m = MODES[sh.mode];
    const span = Math.max(0.3, sh.t1 - sh.t0), u = Math.min(1.2, (t - sh.t0) / span);
    const cutAmp = i === 0 ? 0 : (sh.jump ? 0.085 : 0.05), cutDur = sh.jump ? 0.42 : 0.32;
    const punch = 1 + cutAmp * (1 - ease3((t - sh.t0) / cutDur));
    const drift = sh.mode === 'tight' || sh.mode === 'mid' ? 0.035 : sh.mode === 'full' ? 0.07 : sh.mode === 'slam' ? 0.09 : 0.02;
    let s = m.s * (sh.zoom || 1) * punch * (1 + drift * u);
    let blur = 0, bright = 1;
    if (sh.mode === 'slam') { const k = ease3((t - sh.t0) / 0.3); blur = 26 * k; s = (MODES.tight.s + (m.s - MODES.tight.s) * k) * (1 + drift * u); }
    if (ended && sh.mode !== 'slam') { const k = ease3((t - endT) / 0.25); blur = 24 * k; s *= 1 + 0.05 * k; }
    const ay = sh.mode === 'slam' ? MODES.tight.ay + (m.ay - MODES.tight.ay) * ease3((t - sh.t0) / 0.3) : m.ay;
    const tx = 540 - sh.cx * s, ty = ay - m.cy * s;
    vid.style.transform = `translate(${tx.toFixed(2)}px, ${ty.toFixed(2)}px) scale(${(s / 2).toFixed(5)})`;
    vid.style.filter = `contrast(1.06) saturate(1.03) brightness(${(0.985 * bright).toFixed(3)})` + (blur > 0.2 ? ` blur(${(blur / (s / 2)).toFixed(2)}px)` : '');
    // the slam pushes in while the panel drops away, so the broadcast's own lower third never shows
    const panelY = sh.mode === 'slam' ? MODES.tight.panel + (1920 - MODES.tight.panel) * ease3((t - sh.t0) / 0.3) : m.panel;
    root.style.setProperty('--panelY', panelY + 'px');
    $('#tone').style.opacity = sh.mode === 'full' ? 0 : 1;
  }

  let cur = -1;
  window.seekFrame = async (f) => {
    const src = `/work/fc/${String(D.frames[f]).padStart(6, '0')}.jpg`;
    if (D.frames[f] !== cur) { vid.src = src; await vid.decode(); cur = D.frames[f]; }
    const t = f / FPS + 0.0005;
    place(t);
    tl.time(t, false);
    return true;
  };
  window.REEL_READY = true;
})();
