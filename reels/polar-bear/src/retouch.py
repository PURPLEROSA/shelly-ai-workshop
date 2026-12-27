"""python retouch.py CAMS.npz PNGDIR OUTDIR cams [frames]    A retoucher's pass on the graded pictures: when the bear crouches with its arms back, the skin folds into a small dark hole in each armpit. The place is known in 3D, so it is projected into every camera and the hole is opened to a soft crease."""
import sys, os, shutil, numpy as np, cv2, cams as CM, motion as MO; from motion import BI
from develop import span
PIT = {'L': ((-.251, .237, 1.525), (-.326, .242, 1.574)), 'R': ((.251, .237, 1.525), (.326, .242, 1.574))}                       # the fold as the chest and as the upper arm carry it
RAD, KEEP = .085, .87                                                                                                         # metres round the fold; how dark a crease may be against the fur beside it
def pits(A, i):
    """Both folds in the world at frame i."""
    j = int(np.argmin(np.abs(A.g - i / MO.FPS))); T = lambda n, p: ((MO.T4(A.R[j]) @ A.S[j, BI[n]]) @ np.append(p, 1.))[:3]; return [(T('chest', a) + T('uarm' + s, b)) / 2 for s, (a, b) in PIT.items()]
def lift(x, u, v, r, w=1.):
    """Grey closing: anything darker and narrower than the brush comes up towards the fur around it."""
    H, W = x.shape[:2]; R = int(2.2 * r) + 4; x0, x1, y0, y1 = max(int(u) - R, 0), min(int(u) + R, W), max(int(v) - R, 0), min(int(v) + R, H)
    if x1 - x0 < 8 or y1 - y0 < 8: return x
    c = x[y0:y1, x0:x1].astype(np.float32); n = max(int(r * .55), 2) * 2 + 1; s = cv2.GaussianBlur(c, (0, 0), max(r * .05, .8)); b = cv2.morphologyEx(s, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))); b = cv2.GaussianBlur(b, (0, 0), r * .18) * KEEP; yy, xx = np.mgrid[y0:y1, x0:x1]; m = np.clip(1.7 - np.hypot(xx - u, yy - v) / r, 0, 1)[..., None]; m = m * m * (3 - 2 * m); d = np.maximum(b - s, 0); d = cv2.GaussianBlur(d, (0, 0), max(r * .06, .8)); x = x.copy(); x[y0:y1, x0:x1] = np.clip(c + d * m * w + .5, 0, 255).astype(np.uint8); return x
if __name__ == '__main__':
    k, d, o = np.load(sys.argv[1]), sys.argv[2], sys.argv[3]; FR = span(sys.argv[5]) if len(sys.argv) > 5 else range(13); A = CM.Act()
    for c in span(sys.argv[4]):
        os.makedirs(f'{o}/c{c:02d}', exist_ok=True)
        for i in FR:
            p = f'{d}/c{c:02d}/p{i:04d}.png'
            if not os.path.exists(p): continue
            x = cv2.imread(p); H, W = x.shape[:2]; M, L = k[f'M{c}'][i], k[f'L{c}'][i]
            for q in pits(A, i):
                q = M[:3, :3].T @ (q - M[:3, 3]); z = -q[2]
                if z < .15: continue
                f = L / 36 * W / z; u, v, r = W / 2 + q[0] * f, H / 2 - q[1] * f, RAD * f
                if -r < u < W + r and -r < v < H + r: x = lift(x, u, v, r, min((13 - i) / 3., 1.))
            cv2.imwrite(f'{o}/c{c:02d}/p{i:04d}.png', x, [cv2.IMWRITE_PNG_COMPRESSION, 2])
        print('@@ camera', c, 'retouched', flush=True)
