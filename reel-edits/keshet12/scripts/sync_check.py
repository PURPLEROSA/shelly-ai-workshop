"""Sanity check: every caption word should land where there is voice in the final mix (not inside a pause)."""
import json, sys, wave
import numpy as np
for rid in sys.argv[1:]:
    D = json.load(open(f'work/{rid}/data.json', encoding='utf-8'))
    w = wave.open(f'work/{rid}/voice.wav'); sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32).reshape(-1, 2).mean(axis=1) / 32768
    hop = int(sr * 0.01); n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(axis=1)) + 1e-6)
    toks = [tk for c in D['caps'] for ln in c['lines'] for tk in ln] + ([tk for ln in D['slam']['lines'] for tk in ln] if D.get('slam') else [])
    bad = []
    for tk in toks:
        i = int(tk['t'] * 100)
        if db[i:i + 14].max() < -38:
            bad.append((tk['w'], tk['t'], round(float(db[i:i + 14].max()), 1)))
    # first voice onset per segment vs first caption word
    print(rid, 'words', len(toks), 'in-silence:', bad)
