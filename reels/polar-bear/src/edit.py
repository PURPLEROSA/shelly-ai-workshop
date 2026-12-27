"""python edit.py GRADED EXRDIR TITLES SCORE.wav OUT.mp4 [crf] [frames a-b]    Puts the reel together: the look at you (2 s), twelve cameras (24 s), all of them at once (4 s).
GRADED/cNN/pNNNN.png|jpg from develop.py, EXRDIR/cams*.npz from shots.py, TITLES from titles.js or titles_fine.js. Every cut falls on the first beat of a bar. FINE=1: captions arrive quietly, thin pink rules between the small pictures."""
import sys, os, subprocess, numpy as np, cv2
G, X, TI, WAV, OUT = sys.argv[1:6]; CRF = sys.argv[6] if len(sys.argv) > 6 else '16'; W, H, FPS, NJ = 1080, 1920, 24, 48; NF = 15 * NJ; a_, b_ = (int(v) for v in sys.argv[7].split('-')) if len(sys.argv) > 7 else (0, NF - 1)
FINE = os.environ.get('FINE') == '1'; RULE = (224, 208, 255) if FINE else (46, 14, 40); RW = 1 if FINE else 2
def rd(p): return cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32)
def pic(c, f):
    for e in ('png', 'jpg'):
        q = f'{G}/c{c:02d}/p{f:04d}.{e}'
        if os.path.exists(q): I = cv2.imread(q); return I if I.shape[0] == H else cv2.resize(I, (W, H), interpolation=cv2.INTER_CUBIC)
    raise SystemExit('missing ' + q)
def over(I, T, k=1., s=1., dx=0., dy=0., c=(W / 2, H / 2)):
    """Lay a transparent title over a picture: opacity k, scale s about c, shift dx, dy."""
    if k <= 0: return I
    if s != 1 or dx or dy: M = np.float32([[s, 0, c[0] * (1 - s) + dx], [0, s, c[1] * (1 - s) + dy]]); T = cv2.warpAffine(PM(T), M, (W, H), flags=cv2.INTER_LINEAR)
    else: T = PM(T)
    al = T[..., 3:] * k / 255; return I * (1 - al) + T[..., :3] * k
_pm = {}
def PM(T):
    if id(T) not in _pm: _pm[id(T)] = np.concatenate([T[..., :3] * T[..., 3:] / 255, T[..., 3:]], 2)
    return _pm[id(T)]
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
def back(x): x = np.clip(x, 0, 1) - 1; return 1 + 2.6 * x ** 3 + 1.6 * x ** 2                                    # overshoots a little, then sits
T = {n: rd(f'{TI}/{n}.png') for n in ['hook1', 'hook2', 'cells', 'band'] + (['hook3'] if FINE else []) + [f'n{k:02d}' for k in range(1, 13)]}
CW, CH = 360, 400; RY = (0, 400, 1120, 1520); crop = {}                             # four rows, and a gap in the middle for the question
Z = np.load(X + '/cams.npz') if os.path.exists(X + '/cams.npz') else None
def window(c):
    """A 9:10 window for the small picture that keeps the bear in the middle, moving as little as it can."""
    b = np.full(NJ, .5) if Z is None or f'box{c}' not in Z else Z[f'box{c}'][:NJ, 1]; b = np.where((b < .1) | (b > .75), {7: .42, 12: .46}.get(c, .45), b); y = np.clip(b * H - 600, 0, H - 1200); k = np.ones(15) / 15; return np.convolve(np.pad(y, 7, 'edge'), k, 'valid')
crop = {c: window(c) for c in range(1, 13)}
def grid(f, k):
    I = np.zeros((H, W, 3), np.float32) + RULE
    for c in range(1, 13):
        n = k - (c - 1); s = float(back((n + 1) / 6)) if n < 6 else 1.
        if n < 0: continue
        P = pic(c, f); y = int(round(crop[c][f])); q = cv2.resize(P[y:y + 1200], (CW, CH), interpolation=cv2.INTER_AREA); x0, y0 = (c - 1) % 3 * CW, RY[(c - 1) // 3]
        if s < .999: w, h = max(2, int(CW * min(s, 1))), max(2, int(CH * min(s, 1))); q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA); I[y0 + (CH - h) // 2:y0 + (CH - h) // 2 + h, x0 + (CW - w) // 2:x0 + (CW - w) // 2 + w] = q
        else: I[y0:y0 + CH, x0:x0 + CW] = q
    for v in (CW, 2 * CW): I[:, v - RW:v + RW] = RULE
    for v in (400, 1520): I[v - RW:v + RW] = RULE
    return I
def behind(I, J):
    """Puts what was drawn on J behind the bear: warm fur against a blue sky is a clean key."""
    q = cv2.GaussianBlur(I, (0, 0), 1.2); t = np.clip((q[..., 2] - q[..., 0] + 14) / 22, 0, 1)[..., None]; t = t * t * (3 - 2 * t); return J * (1 - t) + I * t
def frame(n):
    b, f = divmod(n, NJ)
    if FINE and b <= 12:
        I = pic(b, f).astype(np.float32); up = lambda a, d=9.: ease((f - a) / d)
        if b:
            J = over(I.copy(), T[f'n{b:02d}'], up(-1, 6), 1, 0, 22 * (1 - up(-1, 10)))
            if b == 8: J[:700] = behind(I[:700], J[:700])                                       # the arm passes in front of the caption, as on a magazine cover
            return J
        return over(I, T['hook1'], up(1), 1, 0, 24 * (1 - up(1, 13))) if f < 20 else over(over(I, T['hook1']), T['hook3'], up(20), 1, 0, 24 * (1 - up(20, 13)))
    if b == 0:
        I = pic(0, f).astype(np.float32); I = over(I, T['hook1'], ease((f - 1) / 4), 1 + .10 * (1 - ease((f - 1) / 6)), 0, 0, (540, 1250)) if f < 24 else over(I, T['hook2'], 1.); 
        return over(I, T['hook2'], ease((f - 20) / 4), 1., 0, 26 * (1 - ease((f - 20) / 5))) if 20 <= f < 24 else I
    if b <= 12: return over(pic(b, f).astype(np.float32), T[f'n{b:02d}'], ease((f + 1) / 3), 1 + .34 * (1 - float(back((f + 1) / 6))), 0, 0, (64, 330))
    k = n - 13 * NJ; I = grid(f, k); I = over(I, T['cells'], ease((k - 9) / 5)); return over(I, T['band'], ease((k - 8) / 7), 1, (1 - ease((k - 8) / 10)) * -30) if FINE else over(I, T['band'], ease((k - 12) / 3), 1, (1 - ease((k - 12) / 8)) * -W)
if __name__ == '__main__':
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-ss', str(a_ / FPS), '-i', WAV, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', CRF, '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for n in range(a_, b_ + 1): p.stdin.write(np.clip(frame(n) + .5, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print('frames', b_ - a_ + 1, OUT)
