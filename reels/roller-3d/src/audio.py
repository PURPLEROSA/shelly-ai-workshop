"""python audio.py OUT.wav    The whole soundtrack from oscillators and noise, placed by the same track that moves the picture:
wheels follow her speed and the ground under them, every orange and box is heard when it lands, everything is panned and dimmed from the camera."""
import sys, os, numpy as np, wave; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample
import choreo as C
SR = 48000; DUR = 30.; N = int(SR * DUR); tt = np.arange(N) / SR; g = np.random.default_rng(7); HERE = os.path.dirname(os.path.abspath(__file__)); T = dict(np.load(os.environ.get('BUILD', os.path.join(os.path.dirname(HERE), 'build')) + '/track.npz')); FR = np.arange(C.NF) / C.FPS
at = lambda v: np.interp(tt, FR, v); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); bump = lambda a, b, c, d: ss(a, b, tt) * (1 - ss(c, d, tt)); noise = lambda n=N: g.normal(size=n)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), min(hi / (SR / 2), .99)], 'band', output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def sweep(x, fc, q=.8, B=1024):
    """Band-pass whose centre follows fc: short blocks, overlapped."""
    n = len(x); o = np.zeros(n + B); w = np.hanning(B); f = np.fft.rfftfreq(B, 1 / SR)
    for a in range(0, n - B, B // 2): c = fc[a + B // 2]; X = np.fft.rfft(x[a:a + B] * w); o[a:a + B] += np.fft.irfft(X * np.exp(-(np.log2(np.maximum(f, 1) / c) / q) ** 2)) 
    return o[:n]
CAM, ROT = T['cam'][:, 1], T['crot'][:, 1]
def place(x, P, ref=1.6, roll=1.):
    """Mono sound at a moving point (per frame, or fixed) -> stereo at the camera."""
    P = np.broadcast_to(np.asarray(P, float), (C.NF, 3)); v = P - CAM; d = np.linalg.norm(v, axis=1); r = np.einsum('ni,ni->n', v, ROT[:, :, 0]) / np.maximum(d, .3); a = at((ref / np.maximum(d, ref)) ** roll); p = at(np.convolve(np.pad(r, 4, 'edge'), np.ones(9) / 9, 'valid')) * .75; return np.stack([x * a * np.cos((p + 1) * np.pi / 4), x * a * np.sin((p + 1) * np.pi / 4)], 1)
IN = at(((CAM[:, 0] > 34) & (CAM[:, 0] < 68) & (CAM[:, 1] > 30) & (CAM[:, 1] < 74)).astype(float)); IN = np.convolve(IN, np.ones(6000) / 6000, 'same'); OUT = 1 - IN; mix = np.zeros((N, 2)); room = np.zeros((N, 2)); stems = {}
def add(name, s, gain=1., wet=0.):
    global mix, room
    s = np.asarray(s); s = np.stack([s, s], 1) * .707 if s.ndim == 1 else s; stems[name] = float(np.sqrt((s * s).mean()) * gain); mix += s * gain; room += s * gain * wet
def hit(t, x):
    o = np.zeros(N); a = int(t * SR); n = min(len(x), N - a)
    if n > 0 and a >= 0: o[a:a + n] = x[:n]
    return o
def put(o, t, x, k=1.):
    a = int(t * SR); n = min(len(x), len(o) - a)
    if n > 0 and a >= 0: o[a:a + n] += x[:n] * k
env = lambda n, a, d: np.minimum(np.arange(n) / SR / a, 1) * np.exp(-np.arange(n) / SR / d)

# ---------------------------------------------------------------- wheels
root = T['root']; sp = at(T['speed']); foot = T['foot'].reshape(C.NF, 2, 3); hgt = at(foot[:, :, 2].min(1)); base = np.where(root[:, 0] < 6, C.G, 0.); ground = 1 - ss(.10, .16, at(foot[:, :, 2].min(1) - base) - float(np.percentile(foot[:, :, 2].min(1) - base, 8))); X, Y = root[:, 0], root[:, 1]; walk = at((X < 6).astype(float)); tile = at(((X > 34) & (X < 68) & (Y > 30) & (Y < 74)).astype(float)); road = np.clip(1 - walk - tile, 0, 1); vv = np.clip(sp / 7., 0, 2.2)
w = sweep(noise(), 420 + 900 * vv + 900 * tile, .9) * (1.1 * road + .7 * walk + .45 * tile) + sweep(noise(), 2600 + 1500 * vv, .6) * (.30 * road + .16 * walk + .10 * tile); ph = np.cumsum(2 * np.pi * (70 + 48 * sp) / SR); w = w * 3.2 + .10 * (np.sin(ph) + .5 * np.sin(2.02 * ph)) * (tile * 1.4 + .5); w *= vv ** 1.25 * ground; w = lp(w, 9000)
jt = np.zeros(N); sx, sy = np.where(X < 6, 2.4, np.where((X > 34) & (Y > 30) & (Y < 74), .46, 1e9)), np.where(X < 6, 1.8, np.where((X > 34) & (Y > 30) & (Y < 74), .46, 1e9)); cell = np.floor(at(Y) / at(np.minimum(sy, 60))) + 97 * np.floor(at(X) / at(np.minimum(sx, 60)))
for a in np.flatnonzero(np.diff(cell) != 0):
    t = a / SR; k = ground[a] * min(vv[a], 1.5) * (.9 if walk[a] > .5 else .16)
    if k > .02 and (walk[a] > .5 or tile[a] > .5): [put(jt, t + q * .078 / max(sp[a], 1.), bp(noise(900), 700, 3600) * env(900, .0004, .004), k * (.8 + .4 * g.random())) for q in range(4)]
add('wheels', place(w + jt * 1.6, root + (0, 0, .1), 1.5, .8), .33, .25)
for t in np.concatenate([np.arange(.5, 4.4, .62), np.arange(5.4, 6.8, .5), np.arange(8.1, 10.4, .56), np.arange(18.7, 21., .55)]): n = int(.30 * SR); e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5; add('push', place(hit(t, sweep(noise(n), np.linspace(1500, 3800, n), .7) * e), root, 1.5), .75, .2)
put_ = lambda f, d, k=1.: np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-np.arange(int(d * 4 * SR)) / SR / .012))) / SR) * env(int(d * 4 * SR), .001, d) * k
add('land', place(hit(7.58, put_(74, .06, 1.) [:9000] + .7 * bp(noise(9000), 300, 2500) * env(9000, .0005, .018)[:9000]), root, 1.5), .75, .5); add('jumpwind', bp(noise(), 300, 1500) * bump(6.75, 7.1, 7.4, 7.62), .10)
for t, d in ((4.75, .75), (10.55, .9), (.0, 2.4)): n = int(d * SR); e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.3; add('whirl', hit(t, sweep(noise(n), 500 + 1400 * e, .6) * e), .32 if d < 2 else .20)

# ---------------------------------------------------------------- place: sea, people, birds, traffic, shop
sea = sum(np.stack([bp(noise(), 90, 700) * a + .5 * hp(lp(noise(), 6000), 900) * a ** 2, bp(noise(), 90, 700) * b + .5 * hp(lp(noise(), 6000), 900) * b ** 2], 1) for a, b in [(.45 + .55 * np.sin(2 * np.pi * tt / p + q) ** 2, .45 + .55 * np.sin(2 * np.pi * tt / p + q + .7) ** 2) for p, q in ((11., .3), (14.5, 2.))]); add('sea', sea * (at(np.clip(12 / np.maximum(CAM[:, 0] + 20, 12), 0, 1) ** .8) * (1 - .93 * IN))[:, None], .11)
def voice(n, f0):
    """A far voice: buzz through two wandering formants, broken into syllables."""
    f = f0 * (1 + .12 * np.interp(np.arange(n), np.linspace(0, n, 40), g.normal(size=40))); s = (np.cumsum(f) / SR % 1.) * 2 - 1; k = int(n / SR * 9) + 3; sy = np.interp(np.arange(n), np.linspace(0, n, k), g.random(k) ** 1.5 * (g.random(k) > .22)); a = bp(s, 420, 900) * sy; b = bp(s, 1200, 2300) * np.roll(sy, 900) * .5; return a + b
cr = np.zeros((N, 2))
for k in range(16): v = voice(N, g.choice([115, 130, 190, 210, 235]) * g.uniform(.9, 1.1)) * np.interp(tt, np.linspace(0, DUR, 9), g.random(9)); p = g.uniform(0, np.pi / 2); cr += np.stack([v * np.cos(p), v * np.sin(p)], 1)
lvl = np.interp(tt, [0, 3, 6, 10, 13, 14, 19, 20, 22, 25, 28, 30], [.8, 1.2, 1., .8, .7, .55, .3, .5, .35, .5, .25, .12]); add('crowd', cr * lvl[:, None], .16, .5)
def cheer(n=60000): x = sum(voice(n, f) for f in (260, 310, 350, 290, 240, 380)); return x * np.sin(np.pi * np.linspace(0, 1, n)) ** .7
for t, k in ((5.0, .20), (7.3, .16), (21.7, .20), (25.7, .18)): add('cheer', hit(t, cheer()), k, .5)
def gull(n=11000, f=1500): e = np.sin(np.pi * np.linspace(0, 1, n)) ** .6; ph = np.cumsum(2 * np.pi * f * (1 + .35 * np.sin(np.pi * np.linspace(0, 1, n) ** .6)) / SR); return (np.sin(ph) + .6 * np.sin(2 * ph) + .35 * np.sin(3 * ph)) * e * (1 + .3 * np.sin(2 * np.pi * 38 * np.arange(n) / SR))
for t, p in ((.5, .3), (.82, .3), (1.12, .3), (3.4, -.5), (3.7, -.5), (5.6, .6), (5.86, .6), (6.1, .6), (8.6, -.3), (8.9, -.3), (26.6, -.6), (26.95, -.6), (28.1, .2), (28.4, .2)): x = hit(t, gull(f=g.uniform(1250, 1650))); add('gulls', np.stack([x * (1 - p) / 2, x * (1 + p) / 2], 1), .055, .8)
add('traffic', lp(noise(), 160) * (1.2 + .5 * np.sin(tt * .9)) * (1 - .9 * IN) * np.interp(tt, [0, 6, 9, 12, 20, 24, 30], [.4, .7, 1.3, .8, .4, 1., .8]), .32)
for t0, y0, x, v in ((8.0, 46., 9.7, -9.), (9.3, 40, 16.3, 9.), (25.6, 60, 9.7, -9.), (26.6, 90, 9.7, -10.), (27.6, 110, 9.7, -9.)): P = np.stack([0 * FR + x, y0 + v * (FR - t0), 0 * FR + .6], 1); add('pass', place(lp(noise(), 700) * 1.4 + bp(noise(), 700, 2600) * .5, P, 3., 1.35), .50)
def horn(d=.17): n = int(d * SR); u = np.arange(n) / SR; return lp(sum(np.sign(np.sin(2 * np.pi * f * u)) for f in (415, 523)), 2600) * np.minimum(1, np.minimum(u / .008, (d - u) / .02))
for t in (9.02, 9.26): add('horn', hit(t, horn()), .045, .7)
bell = lambda f, d=.9: sum(a * np.sin(2 * np.pi * f * k * np.arange(int(d * 2 * SR)) / SR) for k, a in ((1, 1), (2.01, .45), (3.02, .2))) * env(int(d * 2 * SR), .002, d * .35)
add('chime', hit(13.62, bell(659)) + hit(13.92, bell(523)), .12, .6); add('doors', bp(noise(), 250, 1400) * (bump(13.35, 13.45, 13.9, 14.0) + .5 * bump(15.3, 15.4, 15.8, 15.9)), .10, .3); add('hum', (np.sin(2 * np.pi * 120 * tt) + .4 * np.sin(2 * np.pi * 240 * tt) + .2 * np.sin(2 * np.pi * 360 * tt)) * IN, .010)

# ---------------------------------------------------------------- things that fall, each at the moment it lands
O, BX = C.groceries(); u = np.arange(14.5, 20.5, 1 / 240)
def landings(z, thr):
    v = np.gradient(z, u); return [(u[k], v[k] - v[k - 1] if False else -v[k - 2], k) for k in range(3, len(u) - 2) if v[k - 1] < -.25 and v[k + 1] > v[k - 1] + thr]
imp, box = np.zeros((N, 2)), np.zeros((N, 2)); last = {}
def pan(x, p, t): f = min(int(t * C.FPS), C.NF - 1); v = p - CAM[f]; d = np.linalg.norm(v); r = v @ ROT[f][:, 0] / max(d, .3) * .8; a = min(1, 1.8 / max(d, .5)); return np.stack([x * a * np.cos((r + 1) * np.pi / 4), x * a * np.sin((r + 1) * np.pi / 4)], 1)
no = nb_ = 0
for k, o in enumerate(O):
    P = np.array([C.orange(o, t)[0] for t in u]); q = -9
    for t, v, j in landings(P[:, 2], .3):
        if t - q < .05: continue
        q = t; n = 5000; s = pan((np.sin(2 * np.pi * g.uniform(105, 150) * np.arange(n) / SR * (1 + .8 * np.exp(-np.arange(n) / 300))) * env(n, .001, .022) + .25 * bp(noise(n), 500, 2200) * env(n, .0006, .006)) * min(abs(v) / 3, 1.2), P[j], t); a = int(t * SR); imp[a:a + n] += s[:max(0, min(n, N - a))]; no += 1
for k, b in enumerate(BX):
    P = np.array([C.faller(b, t)[0] for t in u]); q = -9
    for t, v, j in landings(P[:, 2], .5):
        if t - q < .09: continue
        q = t; n = 9000; x = (bp(noise(n), 160, 900) * env(n, .001, .030) * 1.5 + bp(noise(n), 1200, 4200) * env(n, .0006, .012) * .7 + .5 * np.sin(2 * np.pi * g.uniform(130, 210) * np.arange(n) / SR) * env(n, .001, .03)) * min(abs(v) / 4, 1.2); a = int(t * SR); s = pan(x, P[j], t); box[a:a + n] += s[:max(0, min(n, N - a))]; nb_ += 1
add('oranges', imp, .55, .5); add('boxes', box, .42, .6); add('swipe', hit(14.80, sweep(noise(14000), np.linspace(700, 2600, 14000), .7) * np.sin(np.pi * np.linspace(0, 1, 14000))), .6, .3)

# ---------------------------------------------------------------- the can
n = 6000; add('catch', hit(C.T_CATCH, bp(noise(n), 500, 3000) * env(n, .0005, .010) + .8 * put_(210, .035)[:n] + .4 * np.sin(2 * np.pi * 1870 * np.arange(n) / SR) * env(n, .0005, .02)), .45, .4); add('tab', hit(C.T_CRACK - .09, bp(noise(2400), 2500, 7000) * env(2400, .0003, .004)), .40, .2)
n = int(1.6 * SR); u_ = np.arange(n) / SR; crack = hp(noise(n), 1500) * np.exp(-u_ / .020) * 2.6 + bp(noise(n), 2600, 11000) * (np.exp(-u_ / .22) * .9 + np.exp(-u_ / .75) * .22) + np.sin(2 * np.pi * 1250 * u_) * np.exp(-u_ / .012); fz = np.zeros(n)
for _ in range(900): t = g.exponential(.42); put(fz, t, np.sin(2 * np.pi * g.uniform(2500, 9000) * np.arange(260) / SR) * env(260, .0003, .0012), g.random() ** 2)
add('crack', hit(C.T_CRACK, crack + fz * .7), .62, .35)
for t in (17.62, 17.84, 18.04): n = int(.12 * SR); u_ = np.arange(n) / SR; add('gulp', hit(t, np.sin(2 * np.pi * np.cumsum(150 + 260 * (u_ / .12) ** 2) / SR) * np.sin(np.pi * u_ / .12) ** 2), .16, .1)
add('shutter', place(sum(hit(t, bp(noise(5000), 600, 3800) * env(5000, .001, .018) + .4 * np.sin(2 * np.pi * 330 * np.arange(5000) / SR) * env(5000, .001, .03)) * k for t, k in ((19.28, .7), (19.36, 1.), (19.43, .6), (19.52, .8), (19.62, .4))), (50, 30, 2.2), 1.5), .40, .6)
add('toss', hit(C.T_TOSS, sweep(noise(12000), np.linspace(900, 2400, 12000), .6) * np.sin(np.pi * np.linspace(0, 1, 12000))), .35)
for t, k in ((21.02, 1.), (21.2, .5), (21.31, .28)): n = 9000; u_ = np.arange(n) / SR; add('clank', hit(t, sum(a * np.sin(2 * np.pi * f * u_) * np.exp(-u_ / d) for f, a, d in ((1420, 1, .05), (2310, .7, .035), (3890, .5, .02), (5230, .3, .015)))), .07 * k, .7)

# ---------------------------------------------------------------- engines, siren, wind
cr_ = np.array([(*C.CR(t)[:2], .8) for t in FR]); cv = np.linalg.norm(np.gradient(cr_, 1 / C.FPS, axis=0), axis=1)
def engine(rpm, cyl=8): ph = np.cumsum(rpm / 60 * cyl / 2 / SR); s = sum(np.sin(2 * np.pi * ph * k * .5 + k) / k ** .8 for k in range(1, 14)); return lp(s * (1 + .25 * np.sin(2 * np.pi * ph * .25)) + .6 * lp(noise(), 300), 900)
r = at(np.clip(900 + 230 * (cv % 9.) + 45 * cv, 850, 4200)); r = np.convolve(r, np.ones(9000) / 9000, 'same'); add('cruiser', place(engine(r) * ss(20.0, 20.4, tt), cr_, 3.5, .9), .13, .2); pc = np.array([(C.car_x(t), 15, .6) for t in FR]); add('purple', place(engine(780 + 500 * bump(18.9, 19.3, 21., 22.), 6) * ss(18.6, 19.3, tt) * (1 - ss(23, 25, tt)), pc, 5., 1.1), .13, .3)
sir = np.zeros(N)
for t0, d in ((20.42, .55), (21.02, .55), (24.6, .5), (27.2, .6)): e = bump(t0, t0 + .04, t0 + d - .12, t0 + d); f = 520 + 1000 * ss(t0, t0 + d * .75, tt); sir += e * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .5 + e * np.sin(2 * np.pi * np.cumsum(f) / SR)
add('siren', place(lp(hp(sir, 500), 3400), cr_, 6., .85), .10, 1.1); cs = np.linalg.norm(np.gradient(CAM, 1 / C.FPS, axis=0), axis=1); ws = at(np.convolve(np.pad(cs, 6, 'edge'), np.ones(13) / 13, 'valid')); add('wind', np.stack([sweep(noise(), 260 + 55 * ws, .8), sweep(noise(), 290 + 52 * ws, .8)], 1) * (np.clip(ws / 10, 0, 1.4) ** 1.4 * (1 - .75 * IN))[:, None], .55); add('trunkgrab', place(hit(C.T_GRAB, put_(120, .04)[:7000] + bp(noise(7000), 400, 2600) * env(7000, .0006, .012)), root, 1.5), .5, .3)
fx = mix.copy(); fxr = room.copy()

# ---------------------------------------------------------------- music: 120 beats a minute, fifteen bars; the drop is the sunset
BPM = 120.; b_ = 60 / BPM; midi = lambda n: 440 * 2 ** ((n - 69) / 12); saw = lambda f, n, p=0.: 2 * ((f * np.arange(n) / SR + p) % 1.) - 1; CH = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 64, 67), (55, 59, 62, 67)]; dr, bs, pad, plk, led = (np.zeros((N, 2)) for _ in range(5)); st = lambda x, p=0.: np.stack([x * np.cos((p + 1) * np.pi / 4), x * np.sin((p + 1) * np.pi / 4)], 1) * 1.2
def pt(o, t, x, k=1.):
    a = int(round(t * SR)); n = min(len(x), N - a)
    if n > 0: o[a:a + n] += x[:n] * k
kick = np.sin(2 * np.pi * np.cumsum(46 + 130 * np.exp(-np.arange(16000) / SR / .022)) / SR) * env(16000, .0008, .13) + .15 * hp(noise(16000), 2000) * env(16000, .0002, .003); clap = sum(np.roll(bp(noise(12000), 900, 5200) * env(12000, .0006, .010 if k < 3 else .085), int(k * .010 * SR)) for k in range(4)) * .55; hat = hp(noise(5000), 7500) * env(5000, .0004, .018); oh = hp(noise(14000), 6800) * env(14000, .001, .075)
def playing(t): return 2. <= t < 16.5 or 20. <= t < 29.
for k in range(60):
    t = k * b_
    if playing(t):
        pt(dr, t, st(kick), .95 if not 14 <= t < 16.5 else .7)
        if k % 2 == 1: pt(dr, t, st(clap, .05), .55)
        [pt(dr, t + h * b_ / 4, st(hat, .3), (.10, .16, .20, .13)[h] * g.uniform(.8, 1.1)) for h in range(4)]; pt(dr, t + b_ / 2, st(oh, -.25), .11)
for j, t in enumerate(np.concatenate([np.arange(18.5, 19.5, .25), np.arange(19.5, 20, .125)])): pt(dr, t, st(bp(noise(7000), 300, 5000) * env(7000, .0006, .035) + .5 * put_(190, .04)[:7000]), .14 + .035 * j)
rise = sweep(noise(), 400 + 6000 * ss(17.6, 20, tt) ** 2, .5) * ss(17.8, 20, tt) ** 2 * (tt < 19.96); crash = hp(noise(90000), 3500) * env(90000, .001, .55)
for t, k in ((2., .14), (20., .34), (24., .12), (28., .20)): pt(dr, t, st(crash, .1), k)
for bar in range(15):
    t0 = bar * 2.; ch = CH[bar % 4]; n = int(2.1 * SR); e = np.minimum(1, np.minimum(np.arange(n) / SR / .06, (n - np.arange(n)) / SR / .12)); loud = 1. if t0 >= 20 else (.55 if 2 <= t0 < 16 else .32)
    for q in ch: x = np.stack([sum(saw(midi(q + 12) * (1 + d), n, g.random()) for d in (-.004, .001, .005)), sum(saw(midi(q + 12) * (1 + d), n, g.random()) for d in (-.005, -.001, .004))], 1) * e[:, None]; pt(pad, t0, x, .055 * loud)
    if playing(t0) or t0 == 28:
        for s in range(8 if t0 < 28 else 1): m = int(.24 * SR) if t0 < 28 else int(1.9 * SR); f = midi(ch[0] - 24 + (12 if s % 4 == 3 else 0)); x = lp(saw(f, m) + .6 * np.sin(2 * np.pi * f * np.arange(m) / SR), 520 if t0 < 20 else 780) * env(m, .004, .16 if t0 < 28 else .7); pt(bs, t0 + s * b_ / 2, st(x), .50)
        if t0 < 28:
            for s in range(16): q = ch[(s * 3) % 4] + 24 + (12 if s % 8 == 6 else 0); m = int(.22 * SR); x = (np.sign(np.sin(2 * np.pi * midi(q) * np.arange(m) / SR)) * .4 + np.sin(2 * np.pi * midi(q) * np.arange(m) / SR)) * env(m, .002, .055); pt(plk, t0 + s * b_ / 4, st(x, .5 * (-1) ** s), .060 if t0 >= 4 else .03)
MEL = [(20, 76, 1.5), (21.5, 79, .5), (22, 81, 1.5), (23.5, 79, .5), (24, 76, 1.), (25, 72, .5), (25.5, 74, .5), (26, 74, 1.), (27, 71, .5), (27.5, 74, .5), (28, 76, 1.9)]
for t, q, d in MEL: n = int(d * SR * 1.05); u_ = np.arange(n) / SR; f = midi(q) * (1 + .005 * np.sin(2 * np.pi * 5.4 * u_) * np.minimum(u_ / .4, 1)); ph = np.cumsum(f) / SR; x = lp((2 * (ph % 1) - 1) + (2 * ((ph * 1.006) % 1) - 1) + .5 * np.sign(np.sin(2 * np.pi * ph * .5)), 2600) * np.minimum(1, np.minimum(u_ / .015, (n / SR - u_) / .06)); pt(led, t, st(x), .10)
dl = np.zeros_like(led); s_ = plk * .8 + led
for k in range(1, 5): a = int(k * b_ * .75 * SR); dl[a:] += s_[:-a][:, ::(-1) ** k] * .42 ** k
duck = np.ones(N)
for k in range(60):
    if playing(k * b_): a = int(k * b_ * SR); n = min(int(.34 * SR), N - a); duck[a:a + n] = np.minimum(duck[a:a + n], .32 + .68 * ss(0, .30, np.arange(n) / SR))
open_ = np.interp(tt, [0, 1.6, 2., 13.6, 14.1, 16.8, 16.88, 17.5, 19.9, 20.], [350, 2500, 9000, 9000, 2600, 2600, 300, 400, 5000, 16000]); mus = dr + (bs + pad + plk + led + dl) * duck[:, None] + st(rise) * .5; mus *= np.interp(tt, [0, 2, 13.7, 14.1, 16.80, 16.88, 17.6, 18.5, 20, 29, 30], [.8, .82, .82, .62, .62, .05, .10, .55, 1., 1., .9])[:, None]
B = 2048; w_ = np.hanning(B)[:, None]; f_ = np.fft.rfftfreq(B, 1 / SR)[:, None]; mo = np.zeros((N + B, 2)); mp = np.concatenate([np.zeros((B // 2, 2)), mus, np.zeros((B, 2))])
for a in range(0, N, B // 2): c = open_[min(a, N - 1)]; H = 1 / np.sqrt(1 + (f_ / c) ** 6); H = H * (1 / np.sqrt(1 + (260 / np.maximum(f_, 1)) ** 4)) ** IN[min(a, N - 1)]; mo[a:a + B] += np.fft.irfft(np.fft.rfft(mp[a:a + B] * w_, axis=0) * H, B, axis=0)[:len(mo[a:a + B])]
mus = mo[B // 2:B // 2 + N]
def verb(x, d, pre=.012, tone=5200): n = int(d * 3 * SR); ir = np.stack([lp(noise(n), tone), lp(noise(n), tone)], 1) * np.exp(-np.arange(n) / SR / (d / 2.2))[:, None]; ir[:int(pre * SR)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); return np.stack([fftconvolve(x[:, k], ir[:, k])[:N] for k in (0, 1)], 1)
fxm = fx + verb(fxr * OUT[:, None], 1.0) * .30 + verb(fxr * IN[:, None], 1.5) * .55; musm = mus + verb(mus * np.interp(tt, [0, 30], [1, 1])[:, None], 1.8) * .16
MG = float(sys.argv[2]) if len(sys.argv) > 2 else .62; out = fxm * 1.0 + musm * MG; out = hp(out.T, 28).T; fade = (1 - ss(29.35, 29.97, tt)) * ss(0, .03, tt); out *= fade[:, None]
try: import pyloudnorm as pl; L0 = pl.Meter(SR).integrated_loudness(out); out *= 10 ** ((-14. - L0) / 20)
except ImportError: L0 = 20 * np.log10(np.sqrt((out ** 2).mean())); out *= 10 ** ((-17. - L0) / 20)
pk = np.abs(out).max(1); a = np.minimum(1, .84 / np.maximum(np.max(np.stack([np.roll(pk, k) for k in range(-240, 241, 24)]), 0), 1e-6)); a = np.minimum(a, np.convolve(a, np.hanning(960) / np.hanning(960).sum(), 'same')); out *= a[:, None]; out = np.clip(np.tanh(out * 1.02) if np.abs(out).max() > 1 else out, -.89, .89)
with wave.open(sys.argv[1], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((out * 32767).astype('<i2').tobytes())
print('oranges land', no, 'boxes land', nb_, 'peak', round(float(np.abs(out).max()), 3)); print({k: round(v, 4) for k, v in stems.items()}); rm = lambda x, a, b: round(float(20 * np.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)), 1); print('per 2 s, dB: effects', [rm(fxm, a, a + 2) for a in range(0, 30, 2)], 'music', [rm(musm * MG, a, a + 2) for a in range(0, 30, 2)])
