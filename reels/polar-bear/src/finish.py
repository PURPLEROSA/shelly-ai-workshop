"""python finish.py EXRDIR OUTDIR cams|all [frames] [WxH] [procs] [jpg]    Photographic finish for the beach: neighbouring frames cleaned along the camera path, lens bloom, AgX, a print curve, fine grain. No invented colours."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../roller-3d/src')); import numpy as np; from develop import span
E_ = lambda k, d: float(os.environ.get(k, d)); EV0, WB, SAT, CON = E_('EV', .45), (E_('WR', .97), 1., E_('WB', 1.02)), E_('SAT', 1.20), E_('CON', 1.30)
SHOT = {3: ((.96, 1., 1.05), .0)}                                                   # the one camera that sees nothing but ground lit by an orange sun: balanced for it, as a colourist would
def curve(x):
    """A gentle S about middle grey, highlights left to roll off."""
    p = .42; y = np.where(x < p, p * (np.clip(x, 0, 1) / p) ** CON, 1 - (1 - p) * ((1 - np.clip(x, 0, 1)) / (1 - p)) ** (1 + (CON - 1) * .55)); return y.astype(np.float32)
def H0(d, c, fr):
    """Size of the rendered pictures of this camera."""
    import post as P
    for j in fr:
        if os.path.exists(f'{d}/c{c:02d}/f{j:04d}.exr'): return P.load(f'{d}/c{c:02d}', j)[0].shape[:2]
def psf(P, hw, G=.40):
    """A clean modern lens looking into the sun: a soft halo and faint short rays, no streak."""
    P._psf.clear()
    if hw is None: return
    h, w = hw[0] // 2, hw[1] // 2; k = w / 960; y, x = np.mgrid[0:2 * h, 0:2 * w].astype(np.float32); y -= h; x -= w; r2, a = (x * x + y * y) / k ** 2, np.arctan2(y, x); g = np.random.default_rng(8); ray = sum(np.cos(n * a + g.uniform(0, 6.28)) * g.uniform(.4, 1) for n in (14, 23, 37, 58, 91)); P._psf[h, w] = np.fft.rfft2(np.fft.ifftshift(G * .011 / (r2 + 40) * np.exp(.30 * ray * np.clip(np.sqrt(r2) / 18, 0, 1)) * np.exp(-np.sqrt(r2) / 300) / k ** 2))
def job(a):
    d, out, c, fr, W, H, q = a; import post as P, cv2; cv2.setNumThreads(1); k = np.load(d + ('/cams.npz' if c else '/cams0.npz')); I0 = int(k['I0']); M, L, ev = k[f'M{c}'], k[f'L{c}'], float(k[f'ev{c}']); P.STORE.clear(); psf(P, H0(d, c, fr), E_(f'HALO{c}', E_('HALO', .40))); P.STORE.clear(); n = len(M); P.EYE[I0:I0 + n, 1] = M[:, :3, 3]; P.ROT[I0:I0 + n, 1] = M[:, :3, :3]; P.LENS[I0:I0 + n] = L[:n]; P.OW, P.OH = W, H; os.makedirs(f'{out}/c{c:02d}', exist_ok=True); ld = P.load; P.load = lambda d_, i: ld(f'{d}/c{c:02d}', i - I0) if i >= I0 else None
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - W / 2) / max(W, H), (y - H / 2) / max(W, H)) * 2; vig = (1 - .16 * np.clip(r, 0, 1.4) ** 2.6)[..., None].astype(np.float32); g = np.random.default_rng(4); GR = [cv2.GaussianBlur(g.normal(size=(H, W, 1)).astype(np.float32), (0, 0), .62 * W / 1080 + .1).reshape(H, W, 1) * 1.6 for _ in range(4)]
    for j in fr:
        o = f'{out}/c{c:02d}/p{j:04d}.{q}'
        if os.path.exists(o) or not os.path.exists(f'{d}/c{c:02d}/f{j:04d}.exr'): continue
        x, _ = P.temporal(d, I0 + j); x = P.glare(np.ascontiguousarray(x)) * np.float32(2. ** (EV0 + ev)) * np.float32(2. ** SHOT.get(c, (0, 0.))[1]) * np.float32(WB) * np.float32(SHOT.get(c, ((1, 1, 1), 0))[0])
        if x.shape[1] != W: s = np.log2(np.maximum(x, 1e-5)); s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LANCZOS4); s = s + .45 * (s - cv2.GaussianBlur(s, (0, 0), 1.2)).clip(-.5, .5); x = 2. ** s
        else: s = np.log2(np.maximum(x, 1e-5)); s = s + E_('SHARP', .30) * (s - cv2.GaussianBlur(s, (0, 0), 1.0)).clip(-.4, .4); x = 2. ** s
        x = P.agx(np.ascontiguousarray((P.fringe(x, .0004) * vig).astype(np.float32)), P.LUT, float(P.AG['lo']), float(P.AG['hi'])); x = curve(x); l = x @ np.float32([.2126, .7152, .0722]); l = l[..., None]; x = l + (x - l) * SAT; G = np.random.default_rng(j); nz = np.roll(GR[j % 4][::G.choice([1, -1]), ::G.choice([1, -1])], (int(G.integers(H)), int(G.integers(W))), (0, 1)); x = x + nz * (.002 + .0065 * np.sqrt(l.clip(0, 1)) * (1 - .8 * l.clip(0, 1))); x = (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1]; cv2.imwrite(o, x, [cv2.IMWRITE_JPEG_QUALITY, 94] if q == 'jpg' else [cv2.IMWRITE_PNG_COMPRESSION, 2])
    P.load = ld; return c
if __name__ == '__main__':
    from multiprocessing import get_context
    a = sys.argv[1:]; q = 'jpg' if 'jpg' in a else 'png'; a = [x for x in a if x != 'jpg']; cs = list(range(1, 13)) if a[2] == 'all' else span(a[2]); fr = span(a[3]) if len(a) > 3 else range(48); W, H = map(int, (a[4] if len(a) > 4 else '1080x1920').split('x')); n = int(a[5]) if len(a) > 5 else 4
    with get_context('spawn').Pool(min(n, len(cs))) as P: [print('@@ camera', c, 'done', flush=True) for c in P.imap_unordered(job, [(a[0], a[1], c, list(fr), W, H, q) for c in cs])]
