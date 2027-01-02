"""python film.py mattes EXRDIR GRADED OUTDIR cams [frames]          makes cNN/mNNNN.png: how much of every pixel is the animal or the props, cleaned with the finished picture as a guide
python film.py cut GRADED MATTES SPRITES TITLES CAMS.npz SCORE.wav OUT.mp4 [crf] [a-b] [WxH]     the reel: the look at you (2 s), twelve cameras with their lettering behind the animal (24 s), all of them at once (4 s)"""
import sys, os, subprocess, numpy as np, cv2; F = np.float32; W, H, FPS, NJ = 1080, 1920, 24, 48; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
def span(s): return [i for p in s.split(',') for i in (range(int(p.split('-')[0]), int(p.split('-')[1]) + 1) if '-' in p else [int(p)])]
def guided(I, p, r, e):
    """Guided filter: the matte becomes, in every small window, a plain function of the picture's colour. Few samples leave it grainy; the picture beside it is clean."""
    b = lambda x: cv2.blur(x, (r * 2 + 1,) * 2); mI, mp = b(I), b(p); C = b((I * p[..., None])) - mI * mp[..., None]; S = np.empty(I.shape[:2] + (3, 3), F)
    for i in range(3):
        for j in range(i, 3): S[..., i, j] = S[..., j, i] = b(I[..., i] * I[..., j]) - mI[..., i] * mI[..., j]
    S[..., range(3), range(3)] += e; a = np.linalg.solve(S.astype(np.float64), C[..., None].astype(np.float64))[..., 0].astype(F); q = mp - (a * mI).sum(-1); return (b(a) * I).sum(-1) + b(q)
def matte(x, g):
    """x: raw matte at the rendered size, g: the graded picture. Only the edge is worked on."""
    h, w = g.shape[:2]; m = cv2.resize(x, (w, h), interpolation=cv2.INTER_CUBIC).clip(0, 1); s = cv2.GaussianBlur(m, (0, 0), w / 1080 * 1.1); q = guided(g.astype(F) / 255, m, max(2, round(3 * w / 1080)), 3e-4).clip(0, 1); q = .65 * q + .35 * s; n = cv2.GaussianBlur(m, (0, 0), w / 1080 * 3.); return np.where((n > .004) & (n < .996), q, np.round(n)).clip(0, 1)
def raw(p):
    import OpenEXR
    for part in OpenEXR.File(p).parts:
        for n, c in part.channels.items():
            if 'matte' in part.name() + n: x = np.asarray(c.pixels, F); return x if x.ndim == 2 else x[..., 0]
LIN = 2.4        # lens and motion blur mix light, not pixel values: the fringe is taken apart and put together in (near) linear light
def spread(x, w, sig):
    """Carries the colour x of the pixels where w is 1 into the rest, from as near as it can."""
    o = None
    for s in sig[::-1]: z = cv2.GaussianBlur(w, (0, 0), s)[..., None]; y = cv2.GaussianBlur(x * w[..., None], (0, 0), s) / np.maximum(z, 1e-4); u = np.clip(z / .05, 0, 1); o = y if o is None else y * u + o * (1 - u)
    return o
def under(B, m, T, sh=.34):
    """Slides the lettering T (premultiplied) between the animal and everything behind it. The colour that shows through the fringe of the coat is taken out and the letters put in its place."""
    a = T[..., 3:]; y = np.where(a[..., 0].max(1) > 0)[0]
    if not len(y): return B
    k = B.shape[1] / 1080; p = int(30 * k); y0, y1 = max(int(y[0]) - 2, 0), int(y[-1]) + 3; q0, q1 = max(y0 - p, 0), min(y1 + p, len(B)); L = lambda x: (np.clip(x, 0, 255) / 255) ** LIN
    b, m_, a, t = L(B[q0:q1]), m[q0:q1, :, None], a[q0:q1], T[q0:q1, :, :3]; n = m_[..., 0]; G = spread(b, (n < .015).astype(F), (7 * k, 40 * k)); C = spread(b, (n > .985).astype(F), (4 * k, 12 * k, 40 * k)); G = b + (G - b) * np.clip(m_ / .05, 0, 1)
    # where coat and sky differ, the picture itself says how much of each there is; where they are alike, the rendered matte does
    D = G - C; dd = (D * D).sum(-1, keepdims=True); mc = ((G - b) * D).sum(-1, keepdims=True) / np.maximum(dd, 1e-5); e = np.clip(4.5 * m_ * (1 - m_), 0, 1) * dd / (dd + .02); m2 = np.clip(m_ + (np.clip(mc, m_ - .4, m_ + .4) - m_) * e, 0, 1)
    f = np.maximum(b - (1 - m2) * G, 0); f = np.where(m_ > .985, m2 * b, np.where(m_ < .015, m_ * C, m2 * C * np.clip(f.sum(-1, keepdims=True) / np.maximum((m2 * C).sum(-1, keepdims=True), 1e-5), .7, 1.25))); d = np.roll(cv2.GaussianBlur(m, (0, 0), 15 * k), (int(16 * k), int(7 * k)), (0, 1))[q0:q1, :, None]; P = 255 * G ** (1 / LIN)
    R = 255 * (f + (1 - m2) * L(t * (1 - sh * d) + (1 - a) * P)) ** (1 / LIN); O = B.copy(); g = np.clip(cv2.GaussianBlur((a[..., 0] > 0).astype(F), (0, 0), 2 * k) * 2.2, 0, 1)[..., None]; O[y0:y1] = (B[q0:q1] + (R - B[q0:q1]) * g)[y0 - q0:y1 - q0]; return O
def coat(B, m, k=.7):
    """Low sun turns black fur the colour of rust. Dark pixels of the animal that lean to orange go most of the way back to black; white fur, skates and boxes are left alone."""
    b, g, r = (B[..., i] for i in range(3)); v = np.maximum(r, 1e-3); q = (g - b) / np.maximum(r - b, 1e-3); st = lambda a, c, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (c - a), 0, 1)); w = m * st(.18, .42, (r - b) / v) * st(205, 130, r) * st(.12, .24, q) * st(.86, .74, q) * (r > b)
    w = k * cv2.GaussianBlur(w.astype(F), (0, 0), 1.2 * B.shape[1] / 1080)[..., None]; y = (.114 * b + .587 * g + .299 * r)[..., None]; return B + (y * F([.90, .97, 1.08]) * .86 - B) * w
def alone(m):
    """Only the animal: boxes that stand elsewhere in the picture are dropped from the matte."""
    n, l, st, _ = cv2.connectedComponentsWithStats((m > .04).astype(np.uint8)); return m * (l == 1 + int(np.argmax(st[1:, 4]))) if n > 2 else m
def over(B, T): return B * (1 - T[..., 3:]) + T[..., :3]
ease = lambda x: 1 - (1 - np.clip(x, 0, 1)) ** 3
def back(x): x = np.clip(x, 0, 1) - 1; return 1 + 2.6 * x ** 3 + 1.6 * x ** 2
class Cut:
    def __init__(s, G, M, SPR, TI, Z): from captions import Captions; s.G, s.M, s.K = G, M, Captions(SPR, os.environ.get('CAPTIONS', HERE + '/captions.json')); s.C = s.K.D; s.Z = np.load(Z); s.band = s.rd(TI + '/band.png') if os.path.exists(TI + '/band.png') else None; s.win = {c: s.window(c) for c in range(1, 13)}
    def rd(s, p): x = cv2.imread(p, -1); x = x if x.shape[:2] == (H, W) else cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA if x.shape[0] > H else cv2.INTER_CUBIC); return x.astype(F)
    def mat(s, c, f): return s.rd(f'{s.M}/c{c:02d}/m{f:04d}.png') / 255
    def pic(s, c, f): return coat(s.rd(f'{s.G}/c{c:02d}/p{f:04d}.png'), s.mat(c, f))
    def text(s, n, f, parts='lp'): x = s.K.at(n, f, W, H, parts); x[..., :3] *= 255; return x
    def shot(s, c, f):
        I, n = s.pic(c, f), f'c{c:02d}'; T = s.text(n, f, 'l'); g = np.random.default_rng(f).normal(0, 1.5, (H, W, 1)).astype(F); T[..., :3] = T[..., :3] * F(s.C[n].get('tint', (.955, .975, 1.))) + g * T[..., 3:]; m = s.mat(c, f); I = under(I, alone(m) if s.C[n].get('alone') else m, T); return over(I, s.text(n, f, 'p')) if s.C[n].get('pill') else I
    def window(s, c):
        """A 9:10 window for the small picture that keeps the animal in the middle, moving as little as it can."""
        b = s.Z[f'box{c}'][:NJ, 1]; b = np.where((b < .1) | (b > .75), {7: .42, 12: .46}.get(c, .45), b); y = np.clip(b * 1920 - 600, 0, 720) / 1920 * H; return np.convolve(np.pad(y, 7, 'edge'), np.ones(15) / 15, 'valid')
    def grid(s, f, k):
        u = W // 3; cw, ch = u, int(round(H * 400 / 1920)); RY = [int(round(H * v / 1920)) for v in (0, 400, 1120, 1520)]; I = np.zeros((H, W, 3), F) + (255, 144, 0); h12 = int(H * 1200 / 1920)
        for c in range(1, 13):
            n = k - (c - 1); e = min(float(back((n + 1) / 6)) if n < 6 else 1., 1.)
            if n < 0: continue
            y = int(round(s.win[c][f])); w, h = max(2, int(cw * e)), max(2, int(ch * e)); q = cv2.resize(s.pic(c, f)[y:y + h12], (w, h), interpolation=cv2.INTER_AREA); x0, y0 = (c - 1) % 3 * cw + (cw - w) // 2, RY[(c - 1) // 3] + (ch - h) // 2; I[y0:y0 + h, x0:x0 + w] = q
        t = max(1, round(W / 540))
        for v in (cw, 2 * cw): I[:, v - t:v + t] = (12, 10, 12)
        for v in (RY[1], RY[3]): I[v - t:v + t] = (12, 10, 12)
        return I
    def frame(s, n):
        b, f = divmod(n, NJ)
        if b <= 12: return s.shot(b, f)
        k = n - 13 * NJ; I = s.grid(f, k)
        if s.band is not None: e = float(ease((k - 8) / 9)); T = s.band.copy(); T[..., 3] *= min(1, e * 1.5) / 255; T[..., :3] *= T[..., 3:]; I = over(I, np.roll(T, int(-(1 - e) * 40 * H / 1920), 0))
        for q in ('cells', 'ask'): I = over(I, s.text(q, k))
        return I
if __name__ == '__main__':
    A = sys.argv[2:]; cv2.setNumThreads(2)
    if sys.argv[1] == 'mattes':
        for c in span(A[3]):
            os.makedirs(f'{A[2]}/c{c:02d}', exist_ok=True)
            for f in (span(A[4]) if len(A) > 4 else range(NJ)):
                o, e, g = f'{A[2]}/c{c:02d}/m{f:04d}.png', f'{A[0]}/c{c:02d}/f{f:04d}.exr', f'{A[1]}/c{c:02d}/p{f:04d}.png'
                if os.path.exists(o) or not os.path.exists(e) or not os.path.exists(g): continue
                cv2.imwrite(o, (matte(raw(e), cv2.imread(g)) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
            print('@@ mattes', c, flush=True)
    else:
        G, M, BAL, TI, Z, WAV, OUT = A[:7]; CRF = A[7] if len(A) > 7 else '16'; a, b = (int(v) for v in (A[8] if len(A) > 8 else f'0-{15 * NJ - 1}').split('-'))
        if len(A) > 9: W, H = map(int, A[9].split('x'))
        C = Cut(G, M, BAL, TI, Z); p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-ss', str(a / FPS), '-i', WAV, '-map', '0:v', '-map', '1:a', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', CRF, '-profile:v', 'high', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
        for n in range(a, b + 1): p.stdin.write(np.clip(C.frame(n) + .5, 0, 255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); print('@@ frames', b - a + 1, OUT)
