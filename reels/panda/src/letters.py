"""An alphabet of balloons. Every capital is a few round tubes; the black cushion behind a line follows its outline and is stitched like a puffer jacket. Cap height 1, x to the right, y up, z towards the reader."""
import os, sys, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../polar-bear/src'))
from sdf import F, st, su, unit, surf; from scipy.spatial import cKDTree; from skimage.measure import find_contours
R = .137; WX = 1.20                                                                            # radius of a tube; how far the letters are spread for it
def arc(cx, cy, rx, ry, a, b, n=12): t = np.radians(np.linspace(a, b, n)); return [(cx + rx * np.cos(q), cy + ry * np.sin(q)) for q in t]
def L(*p): return list(p)
S_ = arc(.19, .755, .19, .245, 35, 180, 9) + [(.03, .62), (.10, .535), (.28, .455), (.36, .36)] + arc(.19, .245, .19, .245, 10, -150, 10)
G = {                                                                                       # centre lines, heights from 0 to 1
'A': (.42, [L((0, 0), (.19, 1)), L((.42, 0), (.23, 1)), L((.10, .30), (.32, .30))]), 'B': (.36, [L((0, 0), (0, 1)), L((0, 1)) + arc(.10, .77, .20, .23, 90, -90) + L((0, .54)), L((0, .54)) + arc(.13, .27, .23, .27, 90, -90) + L((0, 0))]),
'C': (.38, [arc(.22, .5, .22, .5, 48, 312, 18)]), 'D': (.38, [L((0, 0), (0, 1)), L((0, 1)) + arc(.10, .5, .28, .5, 90, -90, 16) + L((0, 0))]), 'E': (.32, [L((.32, 1), (0, 1), (0, 0), (.32, 0)), L((0, .52), (.28, .52))]), 'F': (.32, [L((.32, 1), (0, 1), (0, 0)), L((0, .50), (.27, .50))]),
'G': (.41, [arc(.22, .5, .22, .5, 50, 335, 18) + L((.41, .40)), L((.41, .42), (.25, .42))]), 'H': (.38, [L((0, 0), (0, 1)), L((.38, 0), (.38, 1)), L((0, .5), (.38, .5))]), 'I': (.0, [L((0, 0), (0, 1))]), 'J': (.30, [L((.30, 1), (.30, .28)) + arc(.13, .24, .17, .24, 0, -150, 10)]),
'K': (.38, [L((0, 0), (0, 1)), L((.36, 1), (.03, .46)), L((.12, .58), (.38, 0))]), 'L': (.30, [L((0, 1), (0, 0), (.30, 0))]), 'M': (.56, [L((0, 0), (.05, 1), (.28, .30), (.51, 1), (.56, 0))]), 'N': (.40, [L((0, 0), (0, 1), (.40, 0), (.40, 1))]), 'O': (.44, [arc(.22, .5, .22, .5, 0, 360, 25)]),
'P': (.35, [L((0, 0), (0, 1)), L((0, 1)) + arc(.11, .71, .24, .29, 90, -90) + L((0, .42))]), 'Q': (.46, [arc(.22, .5, .22, .5, 0, 360, 25), L((.27, .24), (.46, -.02))]), 'R': (.37, [L((0, 0), (0, 1)), L((0, 1)) + arc(.11, .73, .23, .27, 90, -90) + L((0, .46)), L((.14, .44), (.37, 0))]),
'S': (.38, [S_]), 'T': (.42, [L((0, 1), (.42, 1)), L((.21, 1), (.21, 0))]), 'U': (.40, [L((0, 1), (0, .30)) + arc(.20, .28, .20, .28, 180, 360) + L((.40, 1))]), 'V': (.42, [L((0, 1), (.21, 0), (.42, 1))]), 'W': (.62, [L((0, 1), (.13, 0), (.31, .80), (.49, 0), (.62, 1))]), 'X': (.40, [L((0, 0), (.40, 1)), L((0, 1), (.40, 0))]),
'Y': (.42, [L((0, 1), (.21, .44), (.42, 1)), L((.21, .44), (.21, 0))]), 'Z': (.38, [L((0, 1), (.38, 1), (0, 0), (.38, 0))]),
'0': (.38, [arc(.19, .5, .19, .5, 0, 360, 25)]), '1': (.16, [L((0, .80), (.16, 1), (.16, 0))]), '2': (.36, [arc(.18, .72, .18, .28, 165, -30, 11) + L((0, 0), (.37, 0))]), '3': (.34, [arc(.14, .765, .18, .235, 145, -80, 12) + L((.10, .53)), L((.10, .53)) + arc(.13, .26, .21, .26, 75, -145, 13)]), '4': (.40, [L((.29, 0), (.29, 1), (0, .32), (.42, .32))]),
'5': (.36, [L((.33, 1), (.04, 1), (.02, .56)) + arc(.15, .31, .21, .31, 105, -140, 13)]), '6': (.38, [L((.29, 1), (.06, .52)) + arc(.19, .30, .19, .30, 150, 510, 22)]), '7': (.36, [L((0, 1), (.36, 1), (.12, 0))]), '8': (.38, [arc(.19, .77, .165, .23, 0, 360, 20), arc(.19, .26, .19, .26, 0, 360, 20)]), '9': (.38, [L((.09, 0), (.32, .48)) + arc(.19, .70, .19, .30, -30, 330, 22)]),
'#': (.46, [L((.12, .02), (.17, .98)), L((.31, .02), (.36, .98)), L((.02, .70), (.46, .70)), L((.0, .30), (.44, .30))]), '?': (.34, [arc(.17, .75, .17, .25, 165, -40, 11) + L((.17, .44), (.17, .33)), L((.17, .0), (.17, .001))]), '!': (.0, [L((0, 1), (0, .36)), L((0, 0), (0, .001))]), "'": (.0, [L((0, 1), (0, .80))]), '-': (.20, [L((0, .45), (.20, .45))])}
THIN = {'#': .70, '8': .95, 'M': .95, 'W': .95, 'B': .97}                                   # narrower tubes where there is less room
def segs(c): w, s = G[c]; r = R * THIN.get(c, 1.); h = 1 - 2 * r; P = [np.array(p, float) * (WX, h) + (r, r) for p in s]; return r, [np.hstack([p[:-1], p[1:]]) for p in P]
def width(c): return G[c][0] * WX + 2 * R * THIN.get(c, 1.)
def dist2(Q, c, k=.0):
    """Distance in the plane to the centre lines of a letter; strokes melt into one another over k."""
    r, S = segs(c); o = None
    for s in S:
        d = None
        for x0, y0, x1, y1 in s: e = F((x1 - x0, y1 - y0)); q = Q[..., :2] - F((x0, y0)); h = np.clip((q @ e) / max(float(e @ e), 1e-9), 0, 1); v = np.hypot(q[..., 0] - h * e[0], q[..., 1] - h * e[1]); d = v if d is None else np.minimum(d, v)
        o = d if o is None else (su(o, d, k) if k else np.minimum(o, d))
    return o, r
def letter(c, h=.013, flat=.94):
    """One blown-up letter: v, f, n."""
    def fn(P):
        d, r = dist2(P, c, .05); z = P[..., 2] / flat; return np.sqrt(np.maximum(d, 0) ** 2 + z * z) - r - .010 * np.exp(-(z / .10) ** 2)
    return surf(fn, (-.05, -.06, -.20), (width(c) + .05, 1.06, .20), h)
def layout(text, gap=-.035, space=.33, bob=.0, seed=1):
    """x of every letter; letters press against each other."""
    x = 0; o = []; g = np.random.default_rng(seed)
    for i, c in enumerate(text):
        if c == ' ': x += space; continue
        if i and text[i - 1] != ' ' and 'I' in (c, text[i - 1]): x += .055                       # a lone stroke needs air, or it melts into its neighbours
        o.append((c, x, bob * g.uniform(-1, 1), g.uniform(-1, 1))); x += width(c) + gap
    return o, x - gap
def cushion(text, lay, d0=.066, rt=.092, h=.014, rib=.165, z0=-.10, pad=.25):
    """The stitched black tube round a line, and the quilt it holds."""
    W = lay[-1][1] + width(lay[-1][0]); n = .010; X, Y = np.arange(-pad, W + pad, n), np.arange(-pad, 1 + pad, n); Q = np.stack(np.meshgrid(X, Y, indexing='ij'), -1).astype(F); D = None
    for c, x, y, _ in lay: d, r = dist2(Q - F((x, y)), c); d = d - r; D = d if D is None else su(D, d, .09)
    from scipy.ndimage import distance_transform_edt as edt, binary_fill_holes, map_coordinates
    I = binary_fill_holes(D < d0); cl = [q for q in find_contours(np.where(I, np.minimum(D, d0 - 1e-3), D), d0)]; cs = [q * n + (X[0], Y[0]) for q in cl if len(q) > 60]; sd = (edt(~I) - edt(I)) * n; P, A = [], []
    for q in cs: e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; m = max(1, round(e[-1] / rib)); P.append(q); A.append(e / e[-1] * m)
    P, A = np.vstack(P), np.concatenate(A); T = cKDTree(P)
    def fn(V):
        q = V[..., :2].reshape(-1, 2); d, j = T.query(q, workers=-1); d = d.reshape(V.shape[:-1]).astype(F); a = A[j].reshape(V.shape[:-1]); s = np.abs(a - np.round(a)) * rib; z = V[..., 2] - z0; r = rt - .0055 * np.exp(-(s / .010) ** 2) - .0045 * np.exp(-(s / .040) ** 2); t = np.sqrt(d * d + (z * 1.02) ** 2) - r
        i = map_coordinates(sd, np.moveaxis((q - (X[0], Y[0])) / n, -1, 0), order=1, mode='nearest').reshape(d.shape); b = np.maximum(i, np.abs(z + .01) - .055); return su(t, b, .02).astype(F)
    return surf(fn, (-pad, -pad, z0 - .13), (W + pad, 1 + pad, z0 + .13), h)
