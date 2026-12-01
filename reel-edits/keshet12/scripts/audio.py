"""Voice at -14 LUFS + subtle synthesized sound design (whoosh on the jump to Shelly, pop on punch words,
tap on chips, low hit on the slam / end card). Everything is generated here, nothing licensed is used.

Usage: audio.py <reel-id>   -> work/<id>/mix.wav
"""
import json, subprocess, sys, wave
import numpy as np

SR = 48000
rid = sys.argv[1]
D = json.load(open(f'work/{rid}/data.json', encoding='utf-8'))
rng = np.random.default_rng(7)


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def bandpass_sweep(x, f0, f1, q=1.4):
    """State-variable band-pass whose centre glides from f0 to f1 over the buffer."""
    n = len(x); out = np.zeros(n); lp = bp = 0.0
    fs = np.exp(np.linspace(np.log(f0), np.log(f1), n))
    for i in range(n):
        f = 2 * np.sin(np.pi * min(fs[i], SR / 6.5) / SR)
        hp = x[i] - lp - bp / q
        bp += f * hp
        lp += f * bp
        out[i] = bp
    return out


def whoosh(d=0.46, f0=350, f1=3800, peak=0.62):
    n = int(d * SR); t = np.linspace(0, 1, n)
    e = np.where(t < peak, (t / peak) ** 2.2, ((1 - t) / (1 - peak)) ** 1.6)
    y = bandpass_sweep(rng.standard_normal(n), f0, f1) * e
    return y / np.abs(y).max()


def pop():
    n = int(0.085 * SR); t = np.arange(n) / SR
    f = 640 * np.exp(-t * 16) + 190
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.02)
    y[:int(0.002 * SR)] *= np.linspace(0, 1, int(0.002 * SR))
    return y / np.abs(y).max()


def tap():
    n = int(0.05 * SR); t = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 1850 * t) + 0.5 * np.sin(2 * np.pi * 3100 * t)) * env_exp(n, 0.009)
    return y / np.abs(y).max()


def hit(d=0.6, f=58):
    n = int(d * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.9 * np.exp(-t * 28))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * env_exp(n, 0.16)
    th = bandpass_sweep(rng.standard_normal(int(0.07 * SR)), 900, 180, q=0.9) * env_exp(int(0.07 * SR), 0.02)
    y[:len(th)] += 0.35 * th / np.abs(th).max()
    return y / np.abs(y).max()


SFX = dict(whoosh=whoosh(), whoosh_soft=whoosh(0.6, 260, 2200, 0.5), riser=whoosh(0.85, 180, 3200, 0.9), pop=pop(), tap=tap(), hit=hit())
DB = lambda d: 10 ** (d / 20)

# ---------------------------------------------------------------- events
ev = []   # (name, time of the accent, gain dB)
for i, sh in enumerate(D['shots']):
    if sh.get('jump'):
        ev.append(('whoosh', sh['t0'], -21))
    if sh.get('sting'):
        ev.append(('riser', sh['t1'], -20))
        ev.append(('hit', sh['t1'], -15))
chips = D.get('chips') or D.get('path') or []
chip_t = [c['t'] for c in chips]
for t in chip_t:
    ev.append(('tap', t, -23))
last = -9
for c in D['caps']:
    run = False
    for ln in c['lines']:
        for tk in ln:
            if tk['p'] and not run and tk['t'] - last > 1.1 and all(abs(tk['t'] - ct) > 0.25 for ct in chip_t):
                ev.append(('pop', tk['t'], -25)); last = tk['t']
            run = tk['p']
if D.get('slam'):
    ev.append(('hit', D['slam']['t0'] + 0.04, -17))
    fin = [tk for ln in D['slam']['lines'] for tk in ln if tk['p']]
    if fin:
        ev.append(('hit', fin[0]['t'], -12))
ev.append(('whoosh_soft', D['speech_end'] + 0.1, -23))

# ---------------------------------------------------------------- voice -> -14 LUFS, then mix
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'work/{rid}/voice_raw.wav',
                '-af', 'highpass=f=70,loudnorm=I=-14:TP=-2:LRA=11,aresample=48000', '-c:a', 'pcm_s16le', f'work/{rid}/voice.wav'], check=True)
w = wave.open(f'work/{rid}/voice.wav')
assert w.getframerate() == SR and w.getnchannels() == 2
v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
v = v.reshape(-1, 2)
total = int(round(D['nframes'] / D['fps'] * SR))
mix = np.zeros((total, 2)); mix[:min(total, len(v))] = v[:total]
PEAK_AT = dict(whoosh=0.62, whoosh_soft=0.5, riser=0.98, pop=0.0, tap=0.0, hit=0.0)
for name, t, g in ev:
    s = SFX[name] * DB(g)
    a = int(round(t * SR)) - int(PEAK_AT[name] * len(s))
    if a < 0:
        s, a = s[-a:], 0
    b = min(total, a + len(s))
    if b > a:
        mix[a:b] += s[:b - a, None]
pk = np.abs(mix).max()
if pk > DB(-1.5):
    mix *= DB(-1.5) / pk
wo = wave.open(f'work/{rid}/mix.wav', 'wb'); wo.setnchannels(2); wo.setsampwidth(2); wo.setframerate(SR)
wo.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); wo.close()
print(rid, 'sfx events:', [(n, round(t, 2), g) for n, t, g in sorted(ev, key=lambda e: e[1])])
print('peak dBFS', round(20 * np.log10(np.abs(mix).max()), 2), 'dur', round(total / SR, 3))
