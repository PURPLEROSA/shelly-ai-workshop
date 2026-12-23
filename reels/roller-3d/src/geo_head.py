"""The head, in centimetres round a point between the ears (HC). A face is a tower of rounded cross-sections whose front depth is a drawn
profile plus soft features; nose, lids and ears are joined on. Landmark distances follow published averages for women, eyes and lips a touch larger."""
import numpy as np
F = np.float32; HC = np.array([0, .012, 1.656]); toH = lambda P: (P - F(HC)) * 100
EYE = np.array([3.12, 6.72, .25]); ER = 1.30; WE = 1.60; UP, LO, TILT = .54, .42, .15                       # eyeball, half length of the lid slit, its height above and below, outer corner raised
MW, MZ = 2.74, -5.36                                                                                           # half mouth width, height of the line between the lips
def ln(v): return np.sqrt((v * v).sum(-1))
def sph(P, c, r): return ln(P - F(c)) - r
def ell(P, c, r): q = (P - F(c)) / F(r); k0 = ln(q); k1 = ln(q / F(r)) + 1e-9; return k0 * (k0 - 1) / k1
def cone(P, a, b, r1, r2): a, b = F(a), F(b); ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return ln(P - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def ss_(a, b, k): return -su(-a, b, k)
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def m(P): return np.concatenate([np.abs(P[..., :1]), P[..., 1:]], -1)
def G(x, z, cx, cz, sx, sz): return np.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
def pc(z, pts):
    from scipy.interpolate import PchipInterpolator as I
    p = np.array(sorted(pts)); g = np.linspace(p[0, 0], p[-1, 0], 400); return np.interp(z, g, I(p[:, 0], p[:, 1])(g)).astype(F)
FRONT = [(-10.2, 5.2), (-9.4, 7.35), (-8.7, 8.30), (-7.9, 8.52), (-6.75, 8.22), (-5.9, 8.42), (-5.3, 8.55), (-4.3, 8.62), (-3.5, 8.50), (-1.5, 8.05), (.6, 7.85), (1.4, 8.05), (2.4, 8.32), (4., 8.22), (5.4, 7.45), (6.6, 5.7), (7.6, 2.9), (8.4, 1.2)]       # profile of the face without the nose
WIDE = [(-10.2, 1.3), (-9.4, 2.35), (-8.6, 3.25), (-7.4, 4.22), (-6., 5.02), (-4.4, 5.65), (-2.4, 6.22), (-.8, 6.42), (1., 6.38), (3., 6.42), (4.8, 6.0), (6.6, 4.0), (7.6, 1.9), (8.4, .8)]
def mouth(x):
    s = np.clip(x / MW, 0, 1); zl = MZ + .74 * s ** 2.1 - .06 * np.exp(-(x / .45) ** 2); hu = (.68 + .07 * np.exp(-((x - .50) / .34) ** 2) - .06 * np.exp(-(x / .22) ** 2)) * (1 - s ** 2.1) + .03; hl = .84 * (1 - s ** 2.6) + .03; return s, zl, hu, hl
def lips(x, z):
    """Bulge of the vermilion, with a crease between the lips and tucked corners."""
    s, zl, hu, hl = mouth(x); tu, tl = np.clip((z - zl) / hu, 0, 1), np.clip((zl - z) / hl, 0, 1); f = (1 - s ** 3.2)
    b = .50 * f * tu ** .42 * (1 - tu) ** .85 * 1.55 + .58 * f * tl ** .40 * (1 - tl) ** .80 * 1.55; b += .16 * G(x, z, 0, MZ + 1.0, 1.5, .42) + .10 * f * (np.abs(z - zl) < 1.2) * np.exp(-((z - zl) / .8) ** 2)
    return b - .20 * np.exp(-((z - zl) / .115) ** 2) * (x < MW + .10) * (1 - .35 * s) - .20 * G(x, z, MW + .02, MZ + .80, .50, .42)
def feat(x, z):
    f = -1.00 * G(x, z, 3.05, .62, 1.75, .92) - .42 * G(x, z, 1.55, .55, .62, .85) + .20 * G(x, z, 3.2, 2.30, 1.9, .60) - .10 * G(x, z, 0, 2.2, .9, 1.)                       # orbit, inner corner, brow
    f += .40 * G(x, z, 4.65, -1.75, 1.5, 1.15) + .46 * G(x, z, 3.2, -2.75, 1.25, 1.05) - .13 * G(x, z, 4.6, -5.0, 1.2, 1.3)                                         # cheekbone, the cheek a smile lifts, hollow beneath
    f += .30 * G(x, z, 3.15, -1.02, 1.45, .50)                                                                                    # no hollow under the eye
    a = np.array([1.85, -3.3]); b = np.array([3.15, -5.0]); ab = b - a; h = np.clip(((x - a[0]) * ab[0] + (z - a[1]) * ab[1]) / (ab @ ab), 0, 1); dd = np.hypot(x - a[0] - h * ab[0], z - a[1] - h * ab[1]); f -= .13 * np.exp(-(dd / .28) ** 2) * np.sin(np.pi * np.clip(h * .8 + .12, 0, 1))      # smile fold
    return f - .17 * np.exp(-(x / .27) ** 2) * st(-4.62, -4.35, z) * st(-3.35, -3.7, z) + .10 * G(x, z, .62, -4.0, .22, .55) + .12 * G(x, z, 0, -8.05, 1.35, .85) + lips(x, z)
def slit(x): x = np.clip((x - EYE[0]) / WE, -1, 1); c = np.sqrt(np.clip(1 - x * x, 0, 1)); return x, UP * c ** .85 * (1 - .10 * x), LO * c ** 1.15 * (1 + .12 * x)
def lid_open(Q):
    """Signed clearance inside the almond of the eye, in cm, > 0 where the eyeball shows."""
    x, up, lo = slit(Q[..., 0]); z = Q[..., 2] - EYE[2] - TILT * x; return np.where(np.abs(Q[..., 0] - EYE[0]) < WE, np.minimum(up - z, z + lo), -1.)
def head_sdf(P):
    H = toH(P); Q = m(H); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; W, B = pc(z, WIDE), pc(z, FRONT); front = np.maximum(B + feat(x, z), 1.); n = 2.30
    q = ((x / W) ** n + (np.abs(y) / np.where(y > 0, front, 5.5)) ** n + 1e-9) ** (1 / n); d = (q - 1) * np.minimum(W, front) * .92; d = np.maximum(d, np.maximum(-10.2 - z, z - 8.4))
    jaw = (-9.55 + np.clip(8.2 - y, 0, 12) * .50 - z) * .89; d = -su(-d, -jaw, 1.5)                                                                             # underside rises from chin to the angle of the jaw
    d = su(d, ell(H, (0, -1.25, 3.1), (7.00, 8.9, 7.5)), 2.2)                                                                                                     # skull
    n_ = su(cone(H, (0, 7.80, 1.0), (0, 9.40, -1.75), .40, .50), cone(H, (0, 7.0, 1.1), (0, 8.35, -2.1), .72, 1.02), .5); n_ = su(n_, sph(H, (0, 9.55, -2.42), .66), .7); n_ = su(n_, ell(Q, (.34, 9.46, -2.44), (.46, .50, .48)), .4); n_ = su(n_, ell(Q, (1.03, 8.74, -2.76), (.42, .72, .46)), .36); n_ = su(n_, cone(H, (0, 9.35, -2.95), (0, 8.45, -3.35), .26, .30), .3); d = su(d, n_, .72)
    d = ss_(d, ell(Q, (.56, 9.02, -3.20), (.27, .48, .30)), .14)
    li = sph(Q, EYE, ER + .15); d = su(d, np.where(y > 4.6, li, 9.), .34); d = np.maximum(d, np.minimum(lid_open(Q) * .9, y - 6.6 - .78 * st(EYE[0] - WE * .62, EYE[0] - WE * .95, x)))
    xx = (x - EYE[0]) / WE; zf = z - EYE[2] - TILT * xx - (UP + .36) * np.sqrt(np.clip(1.25 - xx ** 2, 0, 2)) * .92; d = d + .060 * np.exp(-(zf / .11) ** 2) * st(1.05, .55, np.abs(xx)) * (y > 6.2)                             # crease of the upper lid
    d = su(d, sph(Q, (EYE[0] - WE + .02, 7.62, EYE[2] - .12), .13), .14)                                                                                         # tear duct
    ear = ell(Q, (6.95, -.8, -.6), (.70, 1.50, 2.6)); ear = ss_(ear, ell(Q, (7.6, -.4, -.1), (.5, .82, 1.5)), .35); d = su(d, ear, .5); return (d / 100).astype(F)
def neck_sdf(P): d = cone(P, (0, -.020, 1.44), (0, -.012, 1.60), .0452, .0385); Q = m(P); return su(d, cone(Q, (.016, .028, 1.445), (.042, -.004, 1.60), .007, .010), .018)
hn = lambda P: su(head_sdf(P), neck_sdf(P), .014)
def paint(v):
    """Where the lips, lash line, blush and lid shadow go."""
    H = toH(v); Q = m(H); x, z = Q[:, 0], H[:, 2]; s, zl, hu, hl = mouth(x); fr = H[:, 1] > 6; lip = st(-.02, .10, np.minimum(np.minimum(zl + hu - z, z - zl + hl), (MW - x) * .8)) * fr
    o = lid_open(Q); line = np.exp(-(np.clip(-o, 0, 9) / .125) ** 2) * (Q[:, 1] > 6.9) * (np.abs(x - EYE[0]) < WE + .15) * (np.abs(z - EYE[2]) < 1.1) * np.where(z > EYE[2] + TILT * (x - EYE[0]) / WE, 1., .42)
    line = np.maximum(line, .85 * np.exp(-((z - EYE[2] - TILT - .26 * (x - EYE[0] - WE)) / .105) ** 2) * st(EYE[0] + WE + .50, EYE[0] + WE - .1, x) * st(EYE[0] + WE * .8, EYE[0] + WE, x) * (Q[:, 1] > 5))
    blush = G(x, z, 4.3, -2.2, 1.5, 1.25) * (H[:, 1] > 3) + .55 * G(x, z, 0, -2.4, .8, .7) * (H[:, 1] > 9); shade = (G(x, z, 3.3, 1.12, 1.55, .52) + .45 * G(x, z, 1.5, .4, .5, .8) + .08 * G(x, z, 3., -.75, 1.3, .35)) * (H[:, 1] > 5); line = np.maximum(line, .55 * np.exp(-((z - zl) / .085) ** 2) * st(MW + .05, MW - .25, x) * fr); return lip, line, blush, shade
def lids(v, amt=1.):
    """Where every point goes when the upper lid comes down by amt (1 = shut): a turn about the eyeball, full at the margin, nothing at the brow."""
    H = toH(np.asarray(v, float)); Q = H.copy(); sx = np.where(Q[:, 0] < 0, -1., 1.); Q[:, 0] *= sx; r = np.linalg.norm(Q - EYE, axis=1); xx, up, lo = slit(Q[:, 0]); e = np.arctan2(Q[:, 2] - EYE[2], Q[:, 1] - EYE[1]); rad_ = np.sqrt(np.maximum(ER ** 2 - (Q[:, 0] - EYE[0]) ** 2, .15)); mu, ml = np.arcsin(np.clip((TILT * xx + up) / rad_, -.9, .9)), np.arcsin(np.clip((TILT * xx - lo) / rad_, -.9, .9))
    on = (np.abs(Q[:, 0] - EYE[0]) < WE * 1.25) & (r < ER + 1.2) & (Q[:, 1] > EYE[1] - .2); mid = (mu + ml) / 2; w = st(mu + .95, mu + .06, e) * (e > mid) * st(ER + 1.1, ER + .35, r) * st(1.22, .92, np.abs((Q[:, 0] - EYE[0]) / WE)) * on; w2 = st(ml - .5, ml, e) * (e <= mid) * on * st(ER + .8, ER + .3, r)
    a = -np.minimum(mu - ml, 1.18 * (UP + LO) / ER * np.clip(1 - ((Q[:, 0] - EYE[0]) / WE) ** 2, 0, 1)) * (.92 * w - .08 * w2) * amt; y, z = Q[:, 1] - EYE[1], Q[:, 2] - EYE[2]; c, s = np.cos(a), np.sin(a); out = Q.copy(); out[:, 1] = EYE[1] + y * c - z * s; out[:, 2] = EYE[2] + y * s + z * c; out[:, 0] *= sx; return out / 100 + HC
def scalp(H):
    """> 0 where hair grows: forehead line, temples, over the ears, nape."""
    a = np.abs(H[..., 0]); front = 6.65 - .060 * a ** 2 + .35 * np.exp(-(a / .8) ** 2); return np.where(H[..., 1] > 1.6, H[..., 2] - front, H[..., 2] - np.interp(H[..., 1], [-9, -5, -2.2, -.2, 1.6], [-6.2, -5.4, -1.0, 2.3, 4.6]))
def settle(P, off):
    """Lay points on the skin of the face, coming from the front."""
    P = P.copy(); P[:, 1] = HC[1] + .105
    for _ in range(26): P[:, 1] -= np.clip(hn(P.astype(F)[None])[0] - off, -.003, .02) * .8
    return P
def brows_lashes(g):
    B = []
    for sx in (-1, 1):
        for _ in range(330):
            a = g.random() ** .95
            if a < .16 and g.random() > .35 + a * 4: continue
            x = 1.45 + 3.75 * a; mid = pc(np.array([a]), [(0, 1.90), (.35, 2.22), (.66, 2.50), (1, 1.98)])[0]; wd = np.interp(a, [0, .12, .6, 1], [.17, .31, .25, .06]); u = g.uniform(-1, 1); z = mid + u * wd; th = np.interp(a, [0, .15, .45, .7, 1], [1.25, .75, .35, .05, -.42]) - .30 * u * (a > .1) + g.normal(0, .08); l = np.interp(a, [0, .3, 1], [.46, .60, .42]) * g.uniform(.8, 1.1); q = np.array([[x + np.cos(th) * l * s_, 9., z + np.sin(th) * l * s_] for s_ in (0, .5, 1)]) / 100 + HC; q = settle(q, np.array([.0001, .0007, .0008])); q[:, 0] *= sx; B.append(q)
    L = []
    for sx in (-1, 1):
        for i in range(124):
            up = i < 96; a = g.uniform(-.80, .99) if up else g.uniform(-.55, .92); xx, u_, l_ = slit(np.array([EYE[0] + WE * a])); z = EYE[2] + TILT * a + (u_[0] + .03 if up else -l_[0] - .05); x = EYE[0] + WE * a; y = EYE[1] + np.sqrt(max(.05, (ER + .13) ** 2 - (x - EYE[0]) ** 2 - (z - EYE[2]) ** 2)); l = (np.interp(a, [-.8, 0, .7, 1], [.30, .56, .80, .80]) if up else .15) * g.uniform(.85, 1.1); o = np.array([.55 * a + g.normal(0, .06), .74, -.10 if up else -.35]); c = np.array([.20 * a, -.10, .72 if up else -.25]); q = np.array([np.array([x, y, z]) + o * l * s_ + c * l * s_ ** 1.8 for s_ in (0, .35, .7, 1)]) / 100 + HC; q[:, 0] *= sx; L.append(q)
    return np.array(B), np.array(L)
