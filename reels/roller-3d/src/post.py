"""python post.py EXRDIR OUTDIR [first last step] [procs]    Linear frames -> finished 1080p pictures.
Temporal clean-up along the known camera path, haze from distance, sun disc, shafts, glare, lens ghosts, exposure, AgX, enlargement, grain."""
import sys, os, numpy as np, cv2, OpenEXR, numba as nb
F32 = np.float32; HERE = os.path.dirname(os.path.abspath(__file__)); B = os.environ.get('BUILD', os.path.join(os.path.dirname(HERE), 'build')); T = dict(np.load(B + '/track.npz')); AG = np.load(B + '/agx.npz'); FPS = 30; NF = len(T['ev']); EYE, ROT, LENS, SUN, EV = T['cam'], T['crot'], T['lens'], T['sun'], T['ev']; OW, OH = 1920, 1080; FAR = 20000.; SKYTINT = 1.                       # 0 when the renderer has already coloured the sky
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
STORE = {}
def load(d, i):
    if i not in STORE:
        p = f'{d}/f{i:04d}.exr'; q = None
        if os.path.exists(p):
            c = m = None
            for part in OpenEXR.File(p).parts:
                for name, ch in part.channels.items():
                    full = part.name() + '.' + name; x = np.asarray(ch.pixels, F32)
                    if 'Combined' in full: c = x[..., :3]
                    elif 'Mist' in full: m = x if x.ndim == 2 else x[..., 0]
            q = (np.nan_to_num(c, posinf=500.).clip(0, 500).copy(), m.copy())
        STORE[i] = q
        for k in [k for k in STORE if abs(k - i) > 4]: del STORE[k]
    return STORE[i]
def cam_rays(i, w, h): k = LENS[i] / 36 * w; y, x = np.mgrid[0:h, 0:w].astype(F32); return np.stack([(x + .5 - w / 2) / k, (h / 2 - y - .5) / k, -np.ones_like(x)], -1)
def squash(c): return cv2.GaussianBlur(c / (c + .25), (0, 0), 1.3)
def temporal(d, i, reach=2):
    """Average with neighbours looked up through the camera; anything that moved by itself is left alone."""
    c, m = load(d, i); h, w = m.shape; acc, wt = c.copy(), np.ones((h, w), F32); ref = None; r = cam_rays(i, w, h); L = np.linalg.norm(r, axis=-1); P = None
    for j in [i + s * n for n in range(1, reach + 1) for s in (-1, 1)]:
        if not 0 <= j < NF: continue
        ang = np.degrees(np.arccos(np.clip((np.trace(ROT[i, 1].T @ ROT[j, 1]) - 1) / 2, -1, 1)))
        if ang > 4.5 or load(d, j) is None: continue
        if ref is None: ref = squash(c); dist = np.minimum(m * FAR, FAR); P = (r / L[..., None] * dist[..., None]) @ ROT[i, 1].T.astype(F32) + EYE[i, 1].astype(F32)
        cj, mj = load(d, j); q = (P - EYE[j, 1].astype(F32)) @ ROT[j, 1].astype(F32); z = np.maximum(-q[..., 2], 1e-3); k = LENS[j] / 36 * w; mx, my = (q[..., 0] / z * k + w / 2 - .5).astype(F32), (h / 2 - q[..., 1] / z * k - .5).astype(F32); dd = np.linalg.norm(q, axis=-1)
        s = np.maximum(cv2.remap(cj, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0); zj = cv2.remap(mj, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * FAR; bad = (mx < 2) | (my < 2) | (mx > w - 3) | (my > h - 3) | (q[..., 2] > 0)
        g = np.exp(-((zj - dd) / (.04 * dd + .03)) ** 2 - (np.abs(squash(s) - ref).max(-1) / .030) ** 2) * (.9 - .15 * abs(i - j)); g[bad] = 0; acc += s * g[..., None]; wt += g
    return acc / wt[..., None], m
def split(c, m):
    """A pixel on the edge of a leaf averages near and sky distances. Undo that: distance of the near part, and how much of the pixel is sky."""
    near = cv2.erode(m, np.ones((7, 7), np.uint8)); mixed = m - near > .02; s = np.where(mixed, np.clip((m - near) / np.maximum(1 - near, 1e-3), 0, 1), m > .999).astype(F32); dist = np.where(mixed, near, m) * FAR
    g = np.log2(np.maximum(c.mean(-1), 1e-3)).astype(F32); bx = lambda x: cv2.blur(x.astype(F32), (7, 7)); mg, ms = bx(g), bx(s); a = (bx(g * s) - mg * ms) / (bx(g * g) - mg * mg + .02); q = np.clip(bx(a) * g + bx(ms - a * mg), 0, 1); edge = (cv2.dilate(s.astype(F32), np.ones((5, 5))) - cv2.erode(s.astype(F32), np.ones((5, 5)))) > .02; return np.where(edge, q, s).astype(F32), cv2.medianBlur(dist.astype(F32), 5)
def hg(c, g): return (1 - g * g) / (1 + g * g - 2 * g * c) ** 1.5
KT = [0, 6, 13.5, 19.6, 24, 30]
def key(*v): return lambda t: np.array([np.interp(t, KT, k) for k in zip(*v)], F32)
AMB = key((.40, .46, .56), (.42, .50, .62), (.42, .50, .62), (.20, .12, .17), (.19, .10, .15), (.18, .08, .13)); SUNC = key((1.6, 1.32, .98), (1.6, 1.42, 1.15), (1.6, 1.45, 1.2), (2.1, 1.05, .52), (2.2, .98, .42), (2.3, .88, .34)); THICK = key((2.6,), (1.8,), (1.6,), (3.4,), (3.4,), (2.7,)); GLOW = key((1.,), (1.,), (1.,), (.50,), (.42,), (.20,))
def indoors(i): x, y, z = EYE[i, 1]; return float(ss(33.8, 34.6, x) * ss(68.4, 67.6, x) * ss(29.4, 30.6, y) * ss(74.6, 73.4, y) * (z < 7))
def project(i, v, w, h):
    q = v @ ROT[i, 1]; k = LENS[i] / 36 * w
    return (None if q[2] > -.02 else (q[0] / -q[2] * k + w / 2, h / 2 - q[1] / -q[2] * k)), -q[2]
def air(c, m, i):
    t = i / FPS; h, w = m.shape; R = ROT[i, 1].astype(F32); r = cam_rays(i, w, h); r /= np.linalg.norm(r, axis=-1, keepdims=True); d = r @ R.T; sky, dist = split(c, m); far = sky[..., None]; dz = d[..., 2]; H = 90.; b = THICK(t)[0] * 1e-4 * (1 - .93 * indoors(i)); z0 = max(EYE[i, 1, 2], 0); q = np.where(np.abs(dz) < 1e-4, 1e-4, dz) * dist / H; tau = b * np.exp(-z0 / H) * dist * np.where(np.abs(q) < 1e-3, 1, (1 - np.exp(-np.clip(q, -30, 30))) / np.where(q == 0, 1, q)); tau = np.minimum(tau, 1.2); ts = b * H * 3.0 * np.exp(-np.maximum(dz, 0) * 7); tr = (np.exp(-tau) * (1 - sky) + np.exp(-ts) * sky)[..., None].astype(F32)
    s = SUN[i].astype(F32); cs = d @ s; sc = SUNC(t); lit = AMB(t) + sc * GLOW(t) * (.045 * hg(cs, .70) + .02 * hg(cs, .2))[..., None]; ang = np.degrees(np.arccos(np.clip(cs, -1, 1))); low = float(ss(16, 4, np.degrees(np.arcsin(s[2])))); disc = (sky * (1 - ss(.38, .62, ang)))[..., None]; k = float(ss(18.4, 21.5, t)) * SKYTINT; c = c * (1 - far * k) + far * k * c * (np.stack([np.interp(dz, (0, .10, .28, .7), v) for v in ((1.02, .96, .74, .50), (.60, .50, .40, .36), (.34, .52, .72, .86))], -1).astype(F32)); c = c * tr + lit * (1 - tr) + disc * sc * (150. - 60 * low)
    near = (np.exp(-(ang / 5.) ** 2) * .30 + np.exp(-(ang / 16.) ** 2) * .10)[..., None] * far; return (c + near * sc * GLOW(t) ** 1.5).astype(F32), sky, d
def sun_seen(m, i):
    """Share of the sun's disc not hidden by leaves, people, walls or the frame edge."""
    h, w = m.shape; p, f = project(i, SUN[i], w, h)
    if p is None: return p, 0.
    x, y = p; r = max(3., .55 / 57.3 * LENS[i] / 36 * w * 1.3); X, Y = np.meshgrid(np.linspace(-r, r, 11), np.linspace(-r, r, 11)); k = X ** 2 + Y ** 2 <= r * r; X, Y = X[k] + x, Y[k] + y; inb = (X >= 0) & (X < w) & (Y >= 0) & (Y < h); v = np.zeros(len(X)); v[inb] = m[Y[inb].astype(int), X[inb].astype(int)] > .9995; return p, float(v.mean())
def shafts(c, sky, i, p, f):
    """Light spilling from the sun through gaps. Held back while the camera is at her face (22-24 s), so the veil does not wash it out."""
    if p is None: return c
    t = i / FPS; k = float(ss(.02, .45, f)) * (1 - .9 * indoors(i)) * (1 - .55 * float(ss(21.7, 22.5, t) * ss(24.4, 23.6, t))); h, w = sky.shape; hh, ww = h // 4, w // 4; s = cv2.resize(sky, (ww, hh), interpolation=cv2.INTER_AREA); y, x = np.mgrid[0:hh, 0:ww].astype(F32); X, Y = p[0] / 4, p[1] / 4; off = np.hypot(max(0, -p[0], p[0] - w), max(0, -p[1], p[1] - h)) / w; k *= float(np.exp(-(off / .25) ** 2))
    if k < .01: return c
    r = np.hypot(x - X, y - Y) / ww; a = s * (np.exp(-(r / .05) ** 2) + .22 * np.exp(-(r / .20) ** 2))
    for step in (.012, .05, .19):
        acc = np.zeros_like(a)
        for n in range(8): z = 1 - step * n; acc += cv2.warpAffine(a, np.float32([[z, 0, X * (1 - z)], [0, z, Y * (1 - z)]]), (ww, hh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP) * .93 ** n
        a = acc / 6.2
    return c + cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC).clip(0)[..., None] * SUNC(t) * .50 * k * GLOW(t) ** 1.4
_psf = {}
def glare(c, wide=1.):
    h, w = c.shape[0] // 2, c.shape[1] // 2; s = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA); k = w / 960; s4 = np.minimum(s, 30); out = .016 * cv2.GaussianBlur(s4, (0, 0), 1.8 * k) + .012 * cv2.GaussianBlur(s4, (0, 0), 8 * k); q = cv2.resize(s4, (w // 8, h // 8), interpolation=cv2.INTER_AREA); out += .012 * cv2.resize(cv2.GaussianBlur(q, (0, 0), 7 * k) + cv2.GaussianBlur(q, (0, 0), 26 * k), (w, h)); hot = np.maximum(s - 9, 0)
    if hot.max() > 0:
        if (h, w) not in _psf:
            y, x = np.mgrid[0:2 * h, 0:2 * w].astype(F32); y -= h; x -= w; r2, a = (x * x + y * y) / k ** 2, np.arctan2(y, x); g = np.random.default_rng(8); ray = sum(np.cos(n * a + g.uniform(0, 6.28)) * g.uniform(.4, 1) for n in (7, 14, 23, 37, 58, 91)); p = .011 / (r2 + 40) * np.exp(.50 * ray * np.clip(np.sqrt(r2) / 18, 0, 1)) * np.exp(-np.sqrt(r2) / 300) / k ** 2; p += .00022 * np.exp(-np.abs(y) / (1.1 * k)) * np.exp(-np.abs(x) / (190 * k)) / k                      # star, plus the flat streak of an anamorphic lens
            _psf[h, w] = np.fft.rfft2(np.fft.ifftshift(p))
        for j in range(3): out[..., j] += np.fft.irfft2(np.fft.rfft2(hot[..., j], (2 * h, 2 * w)) * _psf[h, w], (2 * h, 2 * w))[:h, :w].clip(0)
    return c * .965 + cv2.resize(out.astype(F32), (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR)
GH = [(-.35, .030, (.9, .5, .2), .55, 0), (.28, .018, (.3, .8, 1.), .75, 0), (.46, .052, (.95, .35, .55), .40, 1), (.62, .022, (1., .75, .3), .85, 0), (1.18, .040, (.35, .9, .6), .34, 1), (1.36, .088, (.55, .4, 1.), .24, 1), (1.62, .030, (1., .55, .25), .50, 0), (1.95, .150, (.9, .45, .35), .15, 1), (2.25, .060, (.3, .65, 1.), .26, 1)]
def ghosts(c, i, p, seen):
    """Reflections between lens elements: seven-bladed discs strung on the line from the sun through the middle of the frame."""
    if p is None or seen <= 0: return c
    h, w = c.shape[:2]; q = 2; hh, ww = h // q, w // q; y, x = np.mgrid[0:hh, 0:ww].astype(F32); cx, cy = ww / 2, hh / 2; X, Y = p[0] / q, p[1] / q; lay = np.zeros((hh, ww, 3), F32); edge = float(np.clip(min(p[0], w - p[0], p[1], h - p[1]) / (.06 * w), 0, 1)); sc = SUNC(i / FPS); k = seen * edge
    for u, r, col, a, ring in GH:
        for j in range(3):
            v = u * (1 + .012 * (j - 1)); gx, gy = X + (cx - X) * v, Y + (cy - Y) * v; dx, dy = (x - gx) / ww, (y - gy) / ww; an = np.arctan2(dy, dx) + .4; rr = np.hypot(dx, dy) * (np.cos((an % (2 * np.pi / 7)) - np.pi / 7) / np.cos(np.pi / 7)) / (r * (1 + .02 * (j - 1))); s = 1 - ss(.90, 1.03, rr); s = s * (.45 + .55 * rr ** 3) if ring else s * (1 - .35 * rr); lay[..., j] += s * a * col[j]
    d = np.hypot(x - X, y - Y) / ww; an = np.arctan2(y - Y, x - X)
    for j, r in enumerate((.300, .291, .282)): lay[..., j] += .16 * np.exp(-((d - r) / .010) ** 2) * (.6 + .4 * np.sin(an * 3 + 1))
    lay = cv2.GaussianBlur(lay, (0, 0), .9 * ww / 960); return c + cv2.resize(lay, (w, h), interpolation=cv2.INTER_LINEAR) * (.35 * sc + .10) * .25 * k
def _h(a, b, c): n = (a.astype(np.int64) * 374761393 + b.astype(np.int64) * 668265263 + c.astype(np.int64) * 2147483647) & 0xFFFFFFFF; n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF; return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.
def glitter(c, m, d, i):
    """Sun on the sea: facets that happen to mirror it flash. Drawn after denoising so they stay points. From logan-view."""
    t = i / FPS; P = EYE[i, 1] + d.astype(np.float64) * (m * FAR)[..., None]; wet = (np.abs(P[..., 2]) < 1.2) & (m < .9995) & (P[..., 0] < -21)
    if not wet.any(): return c
    y, x = np.nonzero(wet); p, v, dist = P[y, x], d[y, x], m[y, x] * FAR; h = SUN[i] - v; sl = np.hypot(h[:, 0], h[:, 1]) / np.maximum(h[:, 2], 1e-3); size = 2. ** np.round(np.log2(np.maximum(dist * .0022, .010))); a, b, l = np.floor(p[:, 0] / size), np.floor(p[:, 1] / size), np.round(np.log2(size)) + 64; ph = _h(a, b, l); tick = np.floor(t * 11 + ph * 7); r = _h(a + 17 * tick, b - 5 * tick, l); on = r < .085 * np.exp(-sl ** 2 / (2 * .19 ** 2)) + .008 * np.exp(-sl ** 2 / (2 * .42 ** 2)); f = np.sin(np.pi * ((t * 11 + ph * 7) % 1.)) ** 2; amp = (3. + 45. * _h(b, a, l + tick) ** 5) * f * np.minimum(1, 26 / dist) ** .35; lay = np.zeros(c.shape[:2], F32); lay[y[on], x[on]] = amp[on]; return c + cv2.GaussianBlur(lay, (0, 0), .55 * c.shape[1] / 1920 + .15)[..., None] * SUNC(t) * .9
@nb.njit(fastmath=True)
def agx(c, lut, lo, hi):
    h, w, _ = c.shape; n = lut.shape[0]; o = np.empty((h, w, 3), np.float32)
    for y in range(h):
        for x in range(w):
            I = [0, 0, 0]; f = [0., 0., 0.]
            for k in range(3): v = min(max((np.log2(max(c[y, x, k], 1e-5)) - lo) / (hi - lo) * (n - 1), 0.), n - 1.001); I[k] = int(v); f[k] = v - I[k]
            for k in range(3):
                s = 0.
                for a in range(2):
                    for b in range(2):
                        for g in range(2): s += (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if g else 1 - f[2]) * lut[I[0] + a, I[1] + b, I[2] + g, k]
                o[y, x, k] = s
    return o
LUT = AG['lut'].astype(F32); _g = np.random.default_rng(1); GR = np.stack([cv2.GaussianBlur(_g.normal(size=(OH, OW, 3)).astype(F32), (0, 0), .75) for _ in range(4)]); GR = (GR * .45 + GR.mean(-1, keepdims=True) * .9); GR /= GR.std(); _y, _x = np.mgrid[0:OH, 0:OW].astype(F32); VIG = (1 - .30 * (((_x / OW - .5) ** 2 * 1.25 + (_y / OH - .5) ** 2) / .5625) ** 1.15)[..., None]
def fringe(x, k=.0007):
    out = x.copy()
    for j, s in ((0, 1 + k), (2, 1 - k)): out[..., j] = cv2.warpAffine(x[..., j], np.float32([[s, 0, OW / 2 * (1 - s)], [0, s, OH / 2 * (1 - s)]]), (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out
def look(x, t):
    """Quiet split tone: teal-leaning shade by day, magenta-violet shade and warm light towards sunset."""
    l = x.mean(-1, keepdims=True); k = float(ss(18.6, 21, t)); sh = np.array([-.006, .002, .010], F32) * (1 - k) + np.array([.010, -.006, .016], F32) * k; hl = np.array([.012, .004, -.012], F32) * (1 - k) + np.array([.022, .002, -.016], F32) * k; x = x + sh * (1 - l) ** 2 * 1.4 + hl * l; g = x.mean(-1, keepdims=True); return g + (x - g) * (1.12 + .10 * k)
def finish(d, i, clean=True):
    t = i / FPS; c, m = temporal(d, i) if clean else load(d, i); c, sky, dd = air(c, m, i); p, seen = sun_seen(m, i); f = project(i, SUN[i], 10, 10)[1]; c = glitter(c, m, dd, i); c = shafts(c, sky, i, p, f); c = glare(c); c = ghosts(c, i, p, seen); c = c * F32(2. ** (EV[i] - .22 * float(ss(20.5, 23, t)) - .30 * float(ss(26.2, 28.6, t))))
    if c.shape[1] != OW: s = np.log2(np.maximum(c, 1e-5)); s = cv2.resize(s, (OW, OH), interpolation=cv2.INTER_LANCZOS4); s = s + .55 * (s - cv2.GaussianBlur(s, (0, 0), 1.25)).clip(-.5, .5); c = 2. ** s
    x = agx(np.ascontiguousarray((fringe(c) * VIG).astype(F32)), LUT, float(AG['lo']), float(AG['hi'])); x = look(x, t); g = np.random.default_rng(i); n = np.roll(GR[i % 4][::g.choice([1, -1]), ::g.choice([1, -1])], (int(g.integers(OH)), int(g.integers(OW))), (0, 1)); l = x.mean(-1, keepdims=True).clip(0, 1); x = x + n * (.003 + .010 * np.sqrt(l) * (1 - .75 * l)); x = x * float(1 - ss(29.55, 29.93, t)); return (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
def job(a):
    d, out, i, q = a; cv2.setNumThreads(1)
    if not os.path.exists(f'{d}/f{i:04d}.exr'): return i, False
    cv2.imwrite(f'{out}/p{i:04d}.' + q, finish(d, i)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2] if q == 'png' else [cv2.IMWRITE_JPEG_QUALITY, 93]); return i, True
if __name__ == '__main__':
    from multiprocessing import get_context
    a = sys.argv[1:]; d, out = a[0], a[1]; lo, hi, st = (map(int, a[2:5]) if len(a) > 4 else (0, NF - 1, 1)); pr = int(a[5]) if len(a) > 5 else 3; q = a[6] if len(a) > 6 else 'png'; os.makedirs(out, exist_ok=True); ids = [i for i in range(lo, hi + 1, st) if os.path.exists(f'{d}/f{i:04d}.exr') and not os.path.exists(f'{out}/p{i:04d}.{q}')]
    with get_context('spawn').Pool(pr) as P: n = sum(ok for _, ok in P.imap(job, [(d, out, i, q) for i in ids], chunksize=max(1, min(12, len(ids) // pr + 1))))
    print('@@ finished', n, 'of', len(ids))
