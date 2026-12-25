"""python develop.py EXRDIR OUTDIR cams|all [frames] [WxH] [procs] [jpg]    The film's finishing chain on every camera: neighbouring frames cleaned along the known camera path, air, sun disc, glare, AgX, grain."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../roller-3d/src')); import numpy as np
VEIL = {0: .35, 2: .35, 4: .35, 5: .35, 6: .55, 8: .35, 10: .30, 11: .35}; EVS = float(os.environ.get('EV', -.30))
def span(s): return [i for p in s.split(',') for i in (range(int(p.split('-')[0]), int(p.split('-')[1]) + 1) if '-' in p else [int(p)])]
def guided(I, p, r, eps):
    """Colour-guided filter: p follows the edges of the picture I."""
    import cv2; bx = lambda x: cv2.blur(x, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT); mI, mp = bx(I), bx(p); cov = np.stack([bx(I[..., k] * p) - mI[..., k] * mp for k in range(3)], -1); S = np.empty(I.shape[:2] + (3, 3), np.float32)
    for i in range(3):
        for j in range(i, 3): S[..., i, j] = S[..., j, i] = bx(I[..., i] * I[..., j]) - mI[..., i] * mI[..., j]
    S += np.eye(3, dtype=np.float32) * eps; a = np.linalg.solve(S, cov[..., None])[..., 0]; b = mp - (a * mI).sum(-1); return np.clip((bx(a) * I).sum(-1) + bx(b), 0, 1).astype(np.float32)
def split(c, m):
    """How much of each pixel is sky, and how far away the rest is. With fast blur the distance pass holds that share as noise, so it is smoothed along the picture's own edges."""
    import cv2; near = cv2.erode(m, np.ones((31, 31), np.uint8)); close = cv2.erode(m, np.ones((9, 9), np.uint8)); near = np.where(close < .10, near, close); sky = cv2.dilate((m > .9995).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0; mixed = (m - near > .02) & sky & (cv2.dilate(m, np.ones((5, 5), np.uint8)) - cv2.erode(m, np.ones((5, 5), np.uint8)) > .03) | (m > .999); s = np.where(mixed, np.clip((m - near) / np.maximum(1 - near, 1e-3), 0, 1), 0); s = np.where(m > .9995, 1., s).astype(np.float32); g = np.log2(np.maximum(c, 1e-3)).astype(np.float32); q = guided(g, s, 6, .03); busy = cv2.dilate(s, np.ones((9, 9))) - cv2.erode(s, np.ones((9, 9))) > .02; d = np.where(mixed, near, m).astype(np.float32); edge = cv2.dilate(d, np.ones((7, 7))) - cv2.erode(d, np.ones((7, 7))) > .04; d = np.where(edge, guided(g, d, 6, .03), cv2.medianBlur(d, 5)); return np.where(busy, q, s).astype(np.float32), (d * 20000.).astype(np.float32)
def ribs(c, m, ray, ez):
    """Palm ribs come out of the renderer a neon red. Only high up and only among leaves, the red that no leaf has is turned into a warm green-brown."""
    import cv2; near = cv2.erode(m, np.ones((15, 15), np.uint8)) * 20000.; high = ((ez + ray * near > 4.) & (near < 400)).astype(np.float32); R, G, B = c[..., 0], c[..., 1], c[..., 2]; leaf = high * (G > 1.25 * B) * (R < 2. * G); x = np.clip((cv2.GaussianBlur(leaf, (0, 0), 18) - .02) / .08, 0, 1); w = cv2.GaussianBlur(high, (0, 0), 3) * x * x * (3 - 2 * x); e = np.maximum(R - 1.6 * G - .35 * B, 0) * w; c += e[..., None] * np.float32([-.74, .26, .05])
def job(a):
    d, out, c, fr, W, H, q = a; import post as P, cv2; cv2.setNumThreads(1); k = np.load(d + ('/cams.npz' if c else '/cams0.npz')); I0 = int(k['I0']); M, L, ev = k[f'M{c}'], k[f'L{c}'], float(k[f'ev{c}']); P.STORE.clear()
    if not hasattr(P, '_sh'):
        P._sh, P._ev, P._ld = P.shafts, P.EV.copy(), P.load; P.OW, P.OH = W, H; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - W / 2) / max(W, H), (y - H / 2) / max(W, H)) * 2; P.VIG = (1 - .22 * np.clip(r, 0, 1.4) ** 2.6)[..., None].astype(np.float32); g = np.random.default_rng(4); P.GR = [cv2.GaussianBlur(g.normal(size=(H, W, 1)).astype(np.float32), (0, 0), .75).reshape(H, W, 1) * 1.75 for _ in range(4)]
        P.ghosts = lambda c_, *a_: c_; P.SKYTINT = 0.; P.split = split
    held = lambda t: 1 - .55 * float(P.ss(21.7, 22.5, t) * P.ss(24.4, 23.6, t)); P.shafts = lambda c_, s_, i, p, f: c_ + (P._sh(c_, s_, i, p, f) - c_) * VEIL.get(c, .3) / held(i / 30) * .45                    # a white coat needs contrast, not fog
    P.EV[:] = P._ev[I0] + EVS + ev; n = len(M); P.EYE[I0:I0 + n, 1] = M[:, :3, 3]; P.ROT[I0:I0 + n, 1] = M[:, :3, :3]; P.LENS[I0:I0 + n] = L[:n]; P.SUN[I0 - 3:I0 + n + 3] = P.SUN[I0 + 24]; os.makedirs(f'{out}/c{c:02d}', exist_ok=True)
    def load(d_, i):
        j = i - I0; new = j not in P.STORE; r = P._ld(f'{d}/c{c:02d}', j)
        if new and r is not None: h, w = r[1].shape; v = P.cam_rays(i, w, h); v /= np.linalg.norm(v, axis=-1, keepdims=True); ribs(*r, v @ P.ROT[i, 1][2].astype(np.float32), float(P.EYE[i, 1, 2]))
        return r
    for j in fr:
        o = f'{out}/c{c:02d}/p{j:04d}.{q}'
        if os.path.exists(o) or not os.path.exists(f'{d}/c{c:02d}/f{j:04d}.exr'): continue
        P.load = load; cv2.imwrite(o, P.finish(f'{d}/c{c:02d}', I0 + j)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94] if q == 'jpg' else [cv2.IMWRITE_PNG_COMPRESSION, 2])
    return c
if __name__ == '__main__':
    from multiprocessing import get_context
    a = sys.argv[1:]; q = 'jpg' if 'jpg' in a else 'png'; a = [x for x in a if x != 'jpg']; cs = list(range(1, 13)) if a[2] == 'all' else span(a[2]); fr = span(a[3]) if len(a) > 3 else range(48); W, H = map(int, (a[4] if len(a) > 4 else '1080x1920').split('x')); n = int(a[5]) if len(a) > 5 else 4
    with get_context('spawn').Pool(min(n, len(cs))) as P: [print('@@ camera', c, 'done', flush=True) for c in P.imap_unordered(job, [(a[0], a[1], c, list(fr), W, H, q) for c in cs])]
