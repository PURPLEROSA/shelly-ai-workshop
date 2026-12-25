"""python score.py OUT.wav    Thirty seconds at 120 beats a minute, made of oscillators and noise. One jump is one bar: wheels on one, take-off on two, the top of the arc on three, landing on four.
The note at the top of the arc climbs one step with every camera, so the ear counts to twelve as well."""
import sys, numpy as np, wave; from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; DUR = 30.; N = int(SR * DUR); tt = np.arange(N) / SR; g = np.random.default_rng(11); BAR = 2.; noise = lambda n: g.normal(size=n)
def _f(x, w, k, o): return sosfilt(butter(o, np.array(w) / (SR / 2), k, output='sos'), x)
bp = lambda x, a, b, o=2: _f(x, [a, b], 'band', o); lp = lambda x, a, o=2: _f(x, a, 'low', o); hp = lambda x, a, o=2: _f(x, a, 'high', o); midi = lambda n: 440. * 2 ** ((n - 69) / 12); T_ = lambda d: np.arange(int(d * SR)) / SR
def sweep(x, fc, q=.7, B=1024):
    n = len(x); o = np.zeros(n + B); w = np.hanning(B); f = np.fft.rfftfreq(B, 1 / SR)
    for a in range(0, n - B, B // 2): o[a:a + B] += np.fft.irfft(np.fft.rfft(x[a:a + B] * w) * np.exp(-(np.log2(np.maximum(f, 1) / fc[a + B // 2]) / q) ** 2))
    return o[:n]
dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); duck = np.ones(N)
def put(t, x, k=1., pan=0., send=0., bus=None):
    a = int(t * SR); x = np.asarray(x); n = min(len(x), N - a)
    if n <= 0: return
    s = np.stack([x[:n] * np.cos((pan + 1) * np.pi / 4), x[:n] * np.sin((pan + 1) * np.pi / 4)], 1) * k if x.ndim == 1 else x[:n] * k; (dry if bus is None else bus)[a:a + n] += s; wet[a:a + n] += s * send
def pad_(x, a, r): n = len(x); e = np.minimum(np.arange(n) / (a * SR), 1) * np.minimum((n - np.arange(n)) / (r * SR), 1); return x * (e if x.ndim == 1 else e[:, None])
# instruments
def kick(p=1.): t = T_(.34); return np.tanh(1.6 * np.sin(2 * np.pi * (48 * t + 5.2 * (1 - np.exp(-t / .028)))) * np.exp(-t / .13)) + .25 * hp(noise(len(t)), 3000) * np.exp(-t / .004)
def clap(): t = T_(.30); e = sum(np.exp(-np.maximum(t - d, 0) / .009) * (t >= d) for d in (0, .011, .021)) + .55 * np.exp(-t / .085); return bp(noise(len(t)), 900, 5200) * e
def hat(d=.030): t = T_(.16); return hp(noise(len(t)), 7800, 4) * np.exp(-t / d)
def shaker(): t = T_(.09); return bp(noise(len(t)), 4500, 11000) * np.sin(np.pi * np.clip(t / .09, 0, 1)) ** 2
def bass(n, d): t = T_(d); f = midi(n); s = sum(np.sin(2 * np.pi * f * k * t + .3 * k) / k * np.exp(-t * k * 2.6) for k in range(1, 9)); return np.tanh(1.5 * pad_(s + .7 * np.sin(2 * np.pi * f * t), .004, .03))
def pluck(n, d=1.1, b=1.): t = T_(d); f = midi(n); m = np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t / .05) * 1.1 * b; return (np.sin(2 * np.pi * f * t + m) * np.exp(-t / .32) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .16)) * np.minimum(t / .002, 1)
def chord(ns, d, cut=2400.):
    t = T_(d); o = np.zeros((len(t), 2))
    for i, n in enumerate(ns):
        for j, c in enumerate((-.07, 0, .07)): s = 2 * ((midi(n + c) * t + g.random()) % 1.) - 1; p = np.clip((j - 1) * .7 + (i % 2 - .5) * .3, -1, 1); o += np.stack([s * np.cos((p + 1) * np.pi / 4), s * np.sin((p + 1) * np.pi / 4)], 1)
    e = np.minimum(t / .006, 1) * (np.exp(-t / (.45 * d)) * .8 + .2) * np.minimum((d - t) / .03, 1); return np.stack([lp(o[:, k] * e, cut) for k in (0, 1)], 1) / len(ns)
def whoosh(d, f0, f1, peak=.5): n = int(d * SR); u = np.linspace(0, 1, n); e = np.where(u < peak, (u / peak) ** 1.8, ((1 - u) / (1 - peak)) ** 1.4); return sweep(noise(n), f0 + (f1 - f0) * e) * e
def thud(): t = T_(.6); return np.tanh(1.8 * np.sin(2 * np.pi * (38 * t + 2.6 * (1 - np.exp(-t / .045)))) * np.exp(-t / .16)) + .5 * bp(noise(len(t)), 120, 900) * np.exp(-t / .035)
def clack(): o = np.zeros(int(.16 * SR)); [o.__setitem__(slice(int(a * SR), int(a * SR) + 700), o[int(a * SR):int(a * SR) + 700] + bp(noise(700), 1100, 5200) * np.exp(-np.arange(700) / 90.) * k) for a, k in ((0, 1.), (.018, .7), (.041, .5), (.075, .25))]; return o
def roll(d, a=1., b=1.): n = int(d * SR); v = np.linspace(a, b, n); t = np.arange(n) / SR; x = sweep(noise(n), 700 + 900 * v, .8) + .5 * sweep(noise(n), 3300 + 800 * v, .5); tk = np.zeros(n); [tk.__setitem__(slice(int(q * SR), int(q * SR) + 500), bp(noise(500), 700, 3200) * np.exp(-np.arange(500) / 80.) * 1.6) for q in np.arange(.08, d - .03, .27)]; return (x * v ** 1.2 + tk)
def fluff(): t = T_(.26); return bp(noise(len(t)), 250, 1500) * np.sin(np.pi * np.clip(t / .26, 0, 1)) ** 1.5
# ------------------------------------------------------------------ score
PROG = [(41, (57, 60, 64, 67)), (40, (55, 59, 62, 67)), (38, (53, 57, 60, 64)), (43, (55, 59, 62, 65))]; CLIMB = [72, 74, 76, 79, 81, 84, 86, 88, 91, 93, 96, 98]              # F  Em  Dm  G ; the ladder of twelve
def k_(t, v=1.): put(t, kick(), .62 * v); a = int(t * SR); n = min(int(.26 * SR), N - a); duck[a:a + n] = np.minimum(duck[a:a + n], 1 - .55 * np.exp(-np.arange(n) / SR / .085))
mus = np.zeros((N, 2))
def bar(b, root, ch, lvl, top=None, end=False):
    t0 = b * BAR; k_(t0); put(t0 + .5, clap(), .30, .05, .25); k_(t0 + 1.5, .8); put(t0 + 1.5, clap(), .34, -.05, .3)
    if lvl >= 2: k_(t0 + .75, .6)
    air = lambda q: .35 if .5 < q < 1.5 else 1.                                           # while it hangs in the air the band holds its breath
    for i in range(8): put(t0 + i * .25, hat(.05 if i % 2 else .022), .10 * air(i * .25), .25)
    if lvl >= 2: [put(t0 + i * .125, shaker(), .05 * (1.3 if i % 4 == 2 else .8) * air(i * .125), -.35) for i in range(16)]
    for q, d, n in ((0, .22, 0), (.375, .12, 0), (1.5, .20, 0), (1.75, .11, 7), (1.875, .11, 12)) if lvl < 3 else ((0, .22, 0), (.25, .1, 12), (.375, .12, 0), (1.5, .2, 0), (1.625, .1, 12), (1.75, .11, 7), (1.875, .11, 12)): put(t0 + q, bass(root + n - 12 if root > 43 else root + n, d), .30, 0, 0, mus)
    if lvl >= 1: [put(t0 + q, chord(ch, d, 1500 + 700 * lvl), .26 * v, 0, .25, mus) for q, d, v in ((.125, .20, .8), (.5, .95, 1.), (1.625, .22, .9))]
    if lvl >= 3: [put(t0 + i * .125, pluck((ch + tuple(x + 12 for x in ch))[(i * 3) % 8] + 12, .35, .6), .035 * (1.2 if i % 4 == 0 else .8), .5 * (-1) ** i, .4, mus) for i in range(16)]
    if top: put(t0 + 1., pluck(top, 1.6), .20, 0, .7); put(t0 + 1.25, pluck(top, .8, .5), .06, .5, .8); put(t0 + 1., pluck(top - 12, 1.), .09, -.2, .5)
def jump(b, k=1.):
    t0 = b * BAR; put(t0, pad_(roll(.52, .9, 1.), .01, .03), .085 * k); put(t0 + .36, whoosh(.55, 300, 2400, .42), .22 * k, -.1, .25); put(t0 + .5, clack(), .10 * k); put(t0 + .62, whoosh(.88, 260, 900, .55), .10 * k, .1, .3); put(t0 + 1.5, thud(), .58 * k, 0, .10); put(t0 + 1.5, clack(), .34 * k, .05, .25); put(t0 + 1.52, fluff(), .16 * k, 0, .1); put(t0 + 1.5, pad_(roll(.5, 1.05, .85), .02, .06), .095 * k)
# the opening: sea, a breath, two blinks and an ear
sea = np.stack([bp(noise(N), 90, 800) * (.6 + .4 * np.sin(2 * np.pi * tt / 9. + p) ** 2) + .4 * bp(noise(N), 1200, 5000) * (.3 + .7 * np.sin(2 * np.pi * tt / 9. + p + .5) ** 4) for p in (.2, 1.)], 1); dry += sea * (.030 * np.interp(tt, [0, 1.6, 2.1, 26, 29, 30], [1.6, 1.6, .45, .45, .8, .8]))[:, None]
put(.0, pad_(chord((53, 57, 60, 64, 67), 2.0, 900), .25, .1), .30, 0, .5); put(.41, pluck(84, .3, .3), .10, -.2, .5); put(1.12, pluck(88, .3, .3), .10, .2, .5); put(1.18, pluck(83, .3, .3), .07, .2, .5); put(1.50, pluck(96, .2, .2), .06, .4, .5); put(1.66, pluck(96, .2, .2), .045, .4, .5)
sn = T_(.42); put(1.24, bp(noise(len(sn)), 180, 1100) * np.sin(np.pi * np.clip(sn / .42, 0, 1)) ** 2 * (1 + .5 * np.sin(2 * np.pi * 23 * sn)), .30, 0, .15); put(1.0, whoosh(1.02, 300, 5200, .97), .20, 0, .3); put(1.75, clap(), .18, 0, .3); put(1.875, clap(), .24, 0, .3)
for c in range(12): r, ch = PROG[c % 4]; bar(c + 1, r, ch, 0 if c < 2 else 1 if c < 4 else 2 if c < 8 else 3, CLIMB[c]); jump(c + 1, {8: 1.3}.get(c + 1, 1.))
# what each camera brings along
S_ = lambda c, t: c * BAR + t
put(S_(7, .48), whoosh(.30, 900, 6500, .8), .26, 0, .2); put(S_(7, 1.40), whoosh(.24, 5200, 700, .3), .20, 0, .2)                                                                                  # crash zoom
u = T_(2.); dist = np.interp(u, [0, .5, 1., 1.5, 2.], [8, 4, .9, 3.5, 6]); dop = np.interp(u, [0, .85, 1.1, 2.], [1.10, 1.08, .90, .92]); ph = np.cumsum(2 * np.pi * 196 * dop * (1 + .02 * np.sin(2 * np.pi * 7 * u)) / SR); dr = lp(sum(np.sin(k * ph + k) / k for k in range(1, 12)) + .6 * np.sin(2.03 * ph), 3800) / (.6 + dist); put(S_(11, 0), pad_(dr, .05, .08), .20, .1, .15)          # drone
put(S_(8, 0), pad_(roll(.52, 1.2, 1.3), .01, .03), .12); put(S_(8, 1.5), pad_(roll(.5, 1.3, 1.), .01, .05), .14)                                                                                          # skate cam
for a in (.05, 1.62): b_ = T_(.34); put(S_(12, a), bp(noise(len(b_)), 220, 1300) * np.sin(np.pi * np.clip(b_ / .34, 0, 1)) ** 2, .26, 0, .1)                                                          # its own breath
put(S_(12, .5), pad_(sweep(noise(SR), 500 + 700 * np.sin(np.pi * np.linspace(0, 1, SR))), .2, .2), .16, 0, .1); put(S_(10, .1), whoosh(1.8, 250, 1100, .5), .13, 0, .3); put(S_(6, .4), whoosh(1.2, 180, 500, .5), .10, 0, .4)
# all twelve at once, twice, then let it ring
put(25.55, whoosh(.55, 500, 4200, .85), .24, 0, .3)
for i, b in enumerate((13, 14)): r, ch = PROG[(0, 3)[i]]; bar(b, r, ch, 3); jump(b, .9); [put(b * BAR + 1. + .012 * j, pluck(n, 1.4), .055, (j % 5 - 2) / 2.5, .7) for j, n in enumerate(CLIMB[::2])]
put(29.5, chord((48, 55, 60, 64, 67, 72), .5, 4200), .5, 0, .8)
mus *= duck[:, None]; dry += mus; r_ = np.exp(-np.arange(int(1.5 * SR)) / SR / .33)[:, None] * g.normal(size=(int(1.5 * SR), 2)); r_ = np.stack([bp(r_[:, k], 250, 6500) for k in (0, 1)], 1); r_ /= np.sqrt((r_ ** 2).sum(0)); rev = np.stack([fftconvolve(wet[:, k], r_[:, k])[:N] for k in (0, 1)], 1); m = dry + .55 * rev; m = np.stack([hp(m[:, k], 28) for k in (0, 1)], 1); m = np.tanh(m * 1.15) / 1.15; m *= np.minimum(1, np.minimum(tt / .01, (DUR - tt) / .12))[:, None]; m *= .89 / np.abs(m).max()
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
print('rms dB per bar', [round(20 * np.log10(np.sqrt((m[int(b * 2 * SR):int((b + 1) * 2 * SR)] ** 2).mean()) + 1e-9), 1) for b in range(15)])
