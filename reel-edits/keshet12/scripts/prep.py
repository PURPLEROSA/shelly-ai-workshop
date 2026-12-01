"""Prepare one reel: frame list, voice track, timed captions -> work/<id>/data.json + voice.wav

Usage: prep.py <reel-id>      (run from the project folder)
Video frames are cached by absolute source frame index in work/fc/ (2x lanczos upscale), shared by all reels.
"""
import json, os, re, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.getcwd())
import reels as R

FPS = 30
rid = sys.argv[1]
reel = R.REELS[rid]
out = f'work/{rid}'
os.makedirs(out, exist_ok=True)
os.makedirs('work/fc', exist_ok=True)
CLIPS = json.load(open('work/tr/clips.json', encoding='utf-8'))

# ---------------------------------------------------------------- energy map for onset snapping
_w = wave.open('work/tr/audio16k.wav'); _sr = _w.getframerate()
_x = np.frombuffer(_w.readframes(_w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
_hop = int(_sr * 0.01)
_n = len(_x) // _hop
DB = 20 * np.log10(np.sqrt((_x[:_n * _hop].reshape(_n, _hop) ** 2).mean(axis=1)) + 1e-6)


def snap(t):
    """A word start that Whisper put inside a pause moves forward to where the voice actually starts."""
    i = int(t * 100)
    if DB[i:i + 4].max() > -40:
        return t
    for j in range(i, min(i + 260, len(DB))):
        if DB[j] > -36:
            return round(j / 100, 2)
    return t


# ---------------------------------------------------------------- frames
def extract(first, n):
    """Make sure source frames first..first+n-1 exist in the cache."""
    need = [i for i in range(first, first + n) if not os.path.isfile(f'work/fc/{i:06d}.jpg')]
    if not need:
        return
    a, b = need[0], need[-1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a / FPS - 0.005:.4f}', '-i', R.SRC, '-frames:v', str(b - a + 1),
                    '-vf', 'scale=2560:1440:flags=lanczos+accurate_rnd,unsharp=5:5:0.55:5:5:0.0',
                    '-q:v', '2', '-start_number', str(a), 'work/fc/%06d.jpg'], check=True)


frames, shots, caps, audio_parts = [], [], [], []
t = 0.0   # reel time at the start of the current block
sting = reel.get('sting')
if sting:
    f0 = round(sting['a'] * FPS)
    extract(f0, sting['frames'])
    frames += list(range(f0, f0 + sting['frames']))
    shots.append(dict(t0=0.0, t1=sting['frames'] / FPS, mode='full', cx=sting['cx'], sting=True))
    audio_parts.append(('silence', sting['frames'] / FPS))
    t = sting['frames'] / FPS

MARK = re.compile(r'[*~]')


def parse_caps(markup, words):
    """groups '|', lines '/', *punch*, ~strike~ -> [[[{w,t,p,s}]]] with times taken from words in order."""
    groups, k, punch, strike = [], 0, False, False
    labels = []
    for g in markup.split('|'):
        g = g.strip()
        labels.append({'?': 'השאלה', '!': 'באולפן'}.get(g[:1]))
        if g[:1] in '?!':
            g = g[1:]
        lines = []
        for ln in g.split('/'):
            toks = []
            for raw in ln.split():
                opens = raw.startswith('*') or raw.startswith('~')
                if raw.startswith('*'):
                    punch = True
                if raw.startswith('~'):
                    strike = True
                txt = MARK.sub('', raw)
                toks.append(dict(w=txt, t=words[k][1], p=punch, s=strike))
                k += 1
                if raw.endswith('*'):
                    punch = False
                if raw.endswith('~'):
                    strike = False
            lines.append(toks)
        groups.append(lines)
    parse_caps.labels = labels
    return groups, k


seg_words = {}
slam = None
for seg in reel['segments']:
    a = round(seg['a'] * FPS) / FPS
    n = int(np.ceil((seg['b'] - a) * FPS - 1e-6))
    f0 = round(a * FPS)
    hold_from = seg.get('hold_from')
    if hold_from:
        live = round(hold_from * FPS) - f0
        hold_frame = round(seg['hold_at'] * FPS)
        extract(f0, live)
        frames += list(range(f0, f0 + live)) + [hold_frame] * (n - live)
    else:
        extract(f0, n)
        frames += list(range(f0, f0 + n))
    audio_parts.append(('clip', a, seg['b'], n / FPS, seg.get('fade_in', 0.012)))
    R2 = lambda src: round(t + (src - a), 3)   # source time -> reel time

    # words with source times
    if 'words' in seg:
        words = list(seg['words'])
    else:
        toks = seg['text'].split()
        if 'clip' in seg:
            tw = [w for w in CLIPS[seg['clip']] if a - 0.3 <= w['s'] <= seg['b']]
            assert len(tw) == len(toks), (seg['id'], len(tw), len(toks), [w['w'] for w in tw])
            times = [snap(w['s']) for w in tw]
        else:
            times = [None] * len(toks)
        for i, v in seg.get('times', {}).items():
            times[i] = v
        assert all(v is not None for v in times), seg['id']
        for i in range(1, len(times)):   # keep them increasing
            if times[i] <= times[i - 1]:
                times[i] = round(times[i - 1] + 0.08, 2)
        words = list(zip(toks, times))
    seg_words[seg['id']] = [(w, R2(s)) for w, s in words]

    groups, used = parse_caps(seg['caps'], words)
    glabels = list(parse_caps.labels)
    seg_end = t + n / FPS
    for gi, lines in enumerate(groups):
        for ln in lines:
            for tok in ln:
                tok['t'] = R2(tok['t'])
        caps.append(dict(t0=lines[0][0]['t'], t1=None, lines=lines, seg=seg['id'], seg_end=round(seg_end, 4), q=glabels[gi] or ('השאלה' if seg.get('question') else None)))
    if 'slam' in seg:
        sl, used2 = parse_caps(seg['slam'], words[seg['slam_from']:])
        lines = [ln for g in sl for ln in g]
        for ln in lines:
            for tok in ln:
                tok['t'] = R2(tok['t'])
        slam = dict(t0=lines[0][0]['t'] - 0.02, t1=seg_end, lines=lines)
        assert used + used2 == len(words), (seg['id'], used, used2, len(words))
    else:
        assert used == len(words), (seg['id'], used, len(words))

    # shots of this segment
    s0 = t
    for sh in seg['shots']:
        s1 = R2(sh['to']) if 'to' in sh else seg_end
        shots.append(dict(t0=round(s0, 4), t1=round(s1, 4), mode=sh['mode'], cx=sh['cx'], jump=bool(sh.get('jump')),
                          tag=bool(sh.get('tag', sh['mode'] == 'tight')), zoom=sh.get('zoom', 1), seg=seg['id']))
        s0 = s1
    t = seg_end

speech_end = t
total = round(reel['duration'] * FPS)
end_frames = total - len(frames)
assert end_frames >= 8, f'only {end_frames} frames left for the end card'
frames += [frames[-1]] * end_frames
audio_parts.append(('silence', end_frames / FPS))

# snap shot boundaries to frames; caption group ends
for sh in shots:
    sh['t0'] = round(round(sh['t0'] * FPS) / FPS, 4)
    sh['t1'] = round(round(sh['t1'] * FPS) / FPS, 4)
for i, c in enumerate(caps):
    nxt = caps[i + 1]['t0'] if i + 1 < len(caps) else speech_end
    c['t1'] = round(min(nxt, c['seg_end'], speech_end), 3)   # never carried over a segment cut
if slam:   # captions stop where the slam takes over
    caps = [c for c in caps if c['t0'] < slam['t0']]
    caps[-1]['t1'] = slam['t0']


def title_tokens(lines):
    res = []
    for ln in lines:
        toks, punch = [], False
        for part in re.split(r'(\*)', ln):
            if part == '*':
                punch = not punch
            elif part:
                toks.append(dict(w=part, p=punch))
        res.append(toks)
    return res


data = dict(id=rid, slug=reel['slug'], fps=FPS, nframes=total, frames=frames, shots=shots, caps=caps, slam=slam,
            speech_end=round(speech_end, 3), title=title_tokens(reel['title']),
            kicker=R.SHOW, name=R.NAME, role=R.ROLE, handle=R.HANDLE,
            panel=dict(wide=R.WIDE_PANEL, tight=R.TIGHT_PANEL), scale=dict(wide=R.WIDE_SCALE, tight=R.TIGHT_SCALE))
for key in ('chips', 'path'):
    if key in reel:
        w = seg_words[reel[key]['seg']]
        data[key] = [dict(label=lab, t=w[i][1]) for lab, i in reel[key]['items']]
json.dump(data, open(f'{out}/data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(f'{out}/data.js', 'w', encoding='utf-8').write('window.REEL = ' + json.dumps(data, ensure_ascii=False) + ';\n')

# ---------------------------------------------------------------- voice track (48k stereo, tiny fades at every join)
inputs, filt, labels = [], [], []
for i, part in enumerate(audio_parts):
    if part[0] == 'silence':
        filt.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{part[1]:.5f}[p{i}]')
    else:
        _, a, b, slot, _fi = part
        d = b - a
        inputs += ['-ss', f'{a:.5f}', '-t', f'{d:.5f}', '-i', R.SRC]
        k = len(inputs) // 6 - 1
        filt.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:st=0:d={part[4]:.3f},'
                    f'afade=t=out:st={d - 0.03:.5f}:d=0.03,apad=whole_dur={slot:.5f},atrim=0:{slot:.5f}[p{i}]')
    labels.append(f'[p{i}]')
filt.append(''.join(labels) + f'concat=n={len(labels)}:v=0:a=1[v]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[v]', '-c:a', 'pcm_s16le', f'{out}/voice_raw.wav'], check=True)

print(rid, 'frames', total, 'speech_end', round(speech_end, 3), 'end card', round(end_frames / FPS, 3))
for sh in shots:
    print('  shot', sh)
for c in caps:
    print('  cap', c['t0'], c['t1'], ' / '.join(' '.join(x['w'] for x in ln) for ln in c['lines']))
if slam:
    print('  slam', slam['t0'], slam['t1'], ' / '.join(' '.join(x['w'] for x in ln) for ln in slam['lines']))
