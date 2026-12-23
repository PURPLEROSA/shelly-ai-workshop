"""python geo_body.py OUT.npz
The skater, written as signed-distance formulas and turned into meshes with marching cubes: head, skin, ribbed top, cargo pants, inline skates,
hands in four poses, eyes, brows, lashes and every strand of hair. Rest pose: standing on her skates, arms 35 degrees out. Metres, x right, y forward, z up."""
import sys, os, numpy as np, time
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
OUT = sys.argv[1] if len(sys.argv) > 1 else 'body.npz'; F = np.float32; R = {}
# ---- skeleton (shared with rig.py)
HIP, KNEE, ANK = np.array([.088, 0, 1.005]), np.array([.094, .012, .592]), np.array([.096, 0, .178]); SHO = np.array([.162, -.008, 1.432]); ARM = np.array([np.sin(np.radians(35)), 0, -np.cos(np.radians(35))]); ELB = SHO + ARM * .272; WRI = ELB + ARM * .240
J = dict(pelvis=(0, 0, 1.03), spine=(0, 0, 1.12), chest=(0, 0, 1.24), neck=(0, -.012, 1.478), head=(0, .004, 1.568), hip=HIP, knee=KNEE, ank=ANK, cla=(.03, 0, 1.445), sho=SHO, elb=ELB, wri=WRI)

# ---- distance helpers on point arrays P (..., 3)
def ln(v): return np.sqrt((v * v).sum(-1))
def sph(P, c, r): return ln(P - F(c)) - r
def ell(P, c, r): q = (P - F(c)) / F(r); k0 = ln(q); k1 = ln(q / F(r)) + 1e-9; return k0 * (k0 - 1) / k1
def cone(P, a, b, r1, r2):
    a, b = F(a), F(b); ab = b - a; h = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return ln(P - a - h[..., None] * ab) - (r1 + (r2 - r1) * h)
def poly(P, pts, rs):
    d = None
    for i in range(len(pts) - 1): e = cone(P, pts[i], pts[i + 1], rs[i], rs[i + 1]); d = e if d is None else np.minimum(d, e)
    return d
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)            # smooth union
def ss_(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a + (-b - a) * h + k * h * (1 - h)          # smooth a minus b
def st(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rbox(P, c, h, r, ax=None):
    q = P - F(c)
    if ax is not None: q = q @ F(ax).T
    q = np.abs(q) - (F(h) - r); return ln(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r
def column(P, zs, a, b, cx, cy, n=2.25):
    """Tower of rounded cross-sections: half widths a(z), b(z), centre cx(z), cy(z)."""
    z = P[..., 2]; A, B, X, Y = (np.interp(z, zs, k).astype(F) for k in (a, b, cx, cy)); q = (np.abs((P[..., 0] - X) / A) ** n + np.abs((P[..., 1] - Y) / B) ** n + 1e-9) ** (1 / n); d = (q - 1) * np.minimum(A, B); return np.maximum(d, np.maximum(zs[0] - z, z - zs[-1]))
_g = np.random.default_rng(5); _f = np.fft.fftfreq(64) * 64; _r = np.sqrt(_f[:, None, None] ** 2 + _f[None, :, None] ** 2 + _f[None, None, :] ** 2)
VOL = np.real(np.fft.ifftn(np.fft.fftn(_g.normal(size=(64,) * 3)) * (_r > 0) / np.maximum(_r, 2) ** 1.6 * (_r < 14))); VOL = (VOL / VOL.std()).astype(F)
def noi(P, s, o=0.):
    """Band-limited noise, s = cycles per metre along each axis."""
    q = np.moveaxis((P * F(s) + (o[..., None] if np.ndim(o) else o)) * 16, -1, 0).astype(F); return map_coordinates(VOL, q, order=1, mode='wrap')
def smooth_curve(xs, ys, n=80):
    from scipy.interpolate import PchipInterpolator; x = np.linspace(xs[0], xs[-1], n); return x, PchipInterpolator(xs, ys)(x)
def surf(fn, lo, hi, h, chunk=48):
    """Marching cubes of fn in the box lo..hi; only slabs are held in memory while evaluating."""
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[k] + h * np.arange(n[k]) for k in range(3)]; V = np.empty(n, F)
    for i in range(0, n[0], chunk): G = np.stack(np.meshgrid(ax[0][i:i + chunk], ax[1], ax[2], indexing='ij'), -1).astype(F); V[i:i + chunk] = fn(G)
    v, f, _, _ = marching_cubes(V, 0., spacing=(h,) * 3); v = v + lo; e = h * .6; g = np.stack([fn((v + d).astype(F)) - fn((v - d).astype(F)) for d in np.eye(3) * e], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
    fn_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); 
    if (fn_ * g[f[:, 0]]).sum(-1).mean() < 0: f = f[:, ::-1]
    return v.astype(F), f.astype(np.int32), g.astype(F)
def put(k, v, f, n, **a):
    R[k + '_v'], R[k + '_f'], R[k + '_n'] = v, f, n
    for q, x in a.items(): R[f'{k}_{q}'] = np.asarray(x, F)
    print(f'{k}: {len(v)} v {len(f)} f  {time.time() - T0:.0f}s', flush=True)
T0 = time.time()

# =====================================================================  HEAD (centimetres, origin between the ears)
HC = np.array([0, .012, 1.672]); toH = lambda P: (P - F(HC)) * 100
def m(P): return np.concatenate([np.abs(P[..., :1]), P[..., 1:]], -1)                                                       # mirror x
EYE = np.array([3.15, 6.55, .30]); ER = 1.46
def lid_open(Q):
    """Almond opening of the eye: signed vertical clearance in cm, > 0 inside."""
    x = (Q[..., 0] - EYE[0]) / 1.72; z = Q[..., 2] - EYE[2] - .20 * x; up = .52 * np.sqrt(np.clip(1 - np.clip(x, -1, 1) ** 2, 0, 1)) ** .9; lo = .34 * np.sqrt(np.clip(1 - np.clip(x, -1, 1) ** 2, 0, 1)); return np.where(np.abs(x) < 1, np.minimum(up - z, z + lo), -1.)
def head_sdf(P):
    H = toH(P); Q = m(H)
    d = ell(H, (0, -1.3, 3.0), (7.15, 9.0, 7.6)); d = su(d, ell(H, (0, 2.1, -1.0), (5.60, 6.15, 6.6)), 2.2)
    d = su(d, cone(Q, (4.25, .3, -3.5), (.95, 6.25, -7.35), 1.25, 1.25), 2.6); d = su(d, sph(H, (0, 6.75, -7.45), 1.25), 1.6)     # jaw, chin
    d = su(d, ell(Q, (3.95, 5.15, -1.75), (1.8, 1.8, 1.35)), 2.0)                                                              # cheekbone
    d = su(d, ell(Q, (2.95, 6.1, -4.0), (1.95, 1.6, 1.55)), 2.0)                                                                # cheek, lifted by the smile
    d = su(d, cone(Q, (1.3, 7.55, 2.45), (4.4, 6.0, 2.55), .45, .4), 1.6)                                                       # brow, soft
    d = ss_(d, ell(Q, (3.2, 9.15, .25), (2.25, 1.75, 1.45)), 1.3)                                                               # orbit
    n = cone(H, (0, 7.75, 1.3), (0, 9.35, -1.75), .36, .46); n = su(n, sph(H, (0, 9.45, -1.95), .54), .6); n = su(n, ell(Q, (.70, 8.70, -2.20), (.48, .66, .43)), .42); d = su(d, n, .95)
    d = ss_(d, ell(Q, (.38, 9.15, -2.60), (.20, .34, .20)), .20)                                                                # nostrils
    d = ss_(d, cone(H, (0, 8.75, -3.1), (0, 8.55, -4.1), .18, .24), .5)                                                          # philtrum
    # lips along a curve that bows round the teeth, corners up: a smile with the mouth just closed
    x = Q[..., 0]; w = 2.62; s = np.clip(x / w, 0, 1); yl = 8.12 - 1.50 * s ** 2; zl = -4.98 + .66 * s ** 2.2
    up = np.sqrt((x - np.minimum(x, w)) ** 2 + ((H[..., 1] - yl) / 1.0) ** 2 + ((H[..., 2] - zl - .30 + .10 * np.exp(-(x / .35) ** 2)) / .95) ** 2) - (.46 * (1 - s ** 2.4) + .05)
    lo = np.sqrt((x - np.minimum(x, w)) ** 2 + ((H[..., 1] - yl + .02) / 1.0) ** 2 + ((H[..., 2] - zl + .40) / 1.0) ** 2) - (.57 * (1 - s ** 2.2) + .04)
    d = su(d, up, .42); d = su(d, lo, .42)
    cr = np.sqrt((x - np.minimum(x, w - .30)) ** 2 + np.maximum(np.abs(H[..., 1] - yl - .35) - .22, 0) ** 2 + (H[..., 2] - zl) ** 2) - .045; d = ss_(d, cr, .14)
    d = ss_(d, sph(Q, (3.02, 6.95, -4.40), .20), .7)                                                                               # corners tuck in
    # lids: a skin over the eyeball with an almond cut
    li = sph(Q, EYE, ER + .17); d = su(d, np.where(Q[..., 1] > 4.6, li, 9.), .40); cut = np.minimum(lid_open(Q) * .9, Q[..., 1] - 6.3); d = np.maximum(d, cut); d = np.maximum(d, -(sph(Q, EYE, ER + .02)))
    fold = np.abs(sph(Q, EYE, ER + .19)); zf = Q[..., 2] - EYE[2] - .98 + .30 * ((Q[..., 0] - EYE[0]) / 1.7) ** 2; d = d + .10 * np.exp(-(zf / .10) ** 2) * np.exp(-(np.maximum(np.abs(Q[..., 0] - EYE[0]) - 1.4, 0) / .3) ** 2) * (Q[..., 1] > 6.4)
    ear = ell(Q, (7.2, -.8, -.4), (.75, 1.55, 2.7)); ear = ss_(ear, ell(Q, (7.95, -.4, .1), (.55, .85, 1.6)), .35); d = su(d, ear, .5)
    return (d / 100).astype(F)
def neck_sdf(P):
    d = cone(P, (0, -.020, 1.44), (0, -.010, 1.60), .0465, .0415); Q = m(P); d = su(d, cone(Q, (.016, .030, 1.445), (.044, .000, 1.60), .008, .011), .018); return d
hn = lambda P: su(head_sdf(P), neck_sdf(P), .016)
v, f, n = surf(hn, (-.095, -.115, 1.525), (.095, .135, 1.80), .0017)
H = toH(v); Q = m(H); x = Q[:, 0]; w = 2.62; s = np.clip(x / w, 0, 1); yl = 8.12 - 1.50 * s ** 2; zl = -4.98 + .66 * s ** 2.2
upd = np.sqrt((x - np.minimum(x, w)) ** 2 + (H[:, 1] - yl) ** 2 + ((H[:, 2] - zl - .28 + .10 * np.exp(-(x / .35) ** 2)) / .95) ** 2) - (.50 * (1 - s ** 2.4) + .05); lod = np.sqrt((x - np.minimum(x, w)) ** 2 + (H[:, 1] - yl) ** 2 + (H[:, 2] - zl + .38) ** 2) - (.58 * (1 - s ** 2.2) + .04)
lip = 1 - st(-.04, .10, np.minimum(upd, lod)); lip *= H[:, 1] > 6
lo_ = lid_open(Q); line = np.exp(-(np.clip(-lo_, 0, 9) / .10) ** 2) * (Q[:, 1] > 6.2) * (np.abs(Q[:, 0] - EYE[0]) < 2.1) * (np.abs(H[:, 2] - EYE[2]) < 1.2) * np.where(H[:, 2] > EYE[2] - .1, 1., .35)
blush = np.exp(-(((Q[:, 0] - 4.1) / 1.6) ** 2 + ((H[:, 2] + 2.2) / 1.3) ** 2)) * (H[:, 1] > 3) + .7 * np.exp(-((H[:, 1] - 9.8) ** 2 + H[:, 0] ** 2 + (H[:, 2] + 1.9) ** 2) / .9); shade = np.exp(-(((Q[:, 0] - 3.1) / 1.7) ** 2 + ((H[:, 2] - 1.35) / .70) ** 2)) * (H[:, 1] > 5)
def scalp(H):
    """> 0 where hair grows: forehead line, temples, over the ears, nape."""
    a = np.abs(H[..., 0]); front = 6.35 - .055 * a ** 2 + .35 * np.exp(-(a / .8) ** 2); return np.where(H[..., 1] > 1.6, H[..., 2] - front + .0 * a - np.clip((H[..., 1] - 1.6), 0, 9) * 0, H[..., 2] - np.interp(H[..., 1], [-9, -5, -2.2, -.2, 1.6], [-6.2, -5.4, -1.0, 2.3, 4.6]))
cap = st(-.3, .5, scalp(H)); put('head', v, f, n, lip=lip, line=line, blush=blush, shade=shade, cap=cap)

# =====================================================================  SKIN of trunk, neck and arms
def trunk_sdf(P):
    zs = np.array([.94, 1.02, 1.08, 1.14, 1.20, 1.26, 1.32, 1.38, 1.43, 1.465]); z, a = smooth_curve(zs, [.166, .158, .140, .1235, .1245, .1345, .1420, .1440, .1300, .060]); b = np.interp(z, zs, [.112, .106, .092, .084, .086, .093, .096, .092, .076, .050]); cy = np.interp(z, zs, [-.012, -.006, .002, .004, .002, -.002, -.006, -.012, -.014, -.014])
    d = column(P, z, a, b, 0 * z, cy, 2.2); Q = m(P)
    d = su(d, ell(Q, (.066, .070, 1.312), (.060, .054, .056)), .040)                                                             # bust
    d = su(d, cone(Q, (.02, -.03, 1.475), (.150, -.012, 1.438), .034, .036), .030); d = su(d, sph(Q, SHO + (-.004, 0, -.004), .047), .035)      # traps, shoulder
    d = su(d, cone(Q, (.012, .046, 1.440), (.135, .022, 1.452), .0075, .0085), .018)                                              # collar bone
    d = ss_(d, cone(P, (0, -.110, 1.04), (0, -.118, 1.38), .010, .008), .030)                                                     # spine
    d = ss_(d, cone(P, (0, .092, 1.10), (0, .094, 1.24), .004, .004), .016); d = ss_(d, sph(P, (0, .091, 1.105), .0055), .006)     # linea alba, navel
    return d
def arm_sdf(P):
    Q = m(P); k = F(ARM); d = cone(Q, SHO, SHO + ARM * .13, .043, .040); d = su(d, cone(Q, SHO + ARM * .10, ELB, .040, .0335), .02); d = su(d, cone(Q, SHO + ARM * .02 + (.012, 0, .008), SHO + ARM * .13 + (.006, .002, 0), .034, .026), .02)
    d = su(d, cone(Q, ELB, ELB + ARM * .09, .0335, .0345), .015); d = su(d, cone(Q, ELB + ARM * .07, WRI, .0345, .0215), .02); d = su(d, sph(Q, ELB + (-.004, -.020, 0), .016), .014); return d
sk = lambda P: su(su(trunk_sdf(P), arm_sdf(P), .022), neck_sdf(P), .024)
hand_cut = lambda P: ((m(P) - F(WRI + ARM * .004)) @ F(ARM))
v, f, n = surf(lambda P: np.maximum(sk(P), hand_cut(P)), (-.52, -.16, .95), (.52, .16, 1.560), .0046); put('skin', v, f, n)

# =====================================================================  RIBBED TOP: a skin four millimetres off the body, cut by a neckline
def neckline(P):
    Q = m(P); x = Q[..., 0]; fr = np.minimum(1.370 + .9 * np.maximum(x - .045, 0) ** 1.35, 1.392 - .55 * np.maximum(x - .098, 0)); bk = np.minimum(1.350 + .12 * x, 1.362 - .4 * np.maximum(x - .10, 0)); k = np.clip(.5 + P[..., 1] / .05, 0, 1); return bk + (fr - bk) * k
def top_sdf(P):
    hug = .0045 + .0035 * np.exp(-((P[..., 2] - 1.285) / .03) ** 2); d = trunk_sdf(P) - hug; d = d - .0018 * np.maximum(noi(P, (9, 9, 26), 2.), -1) * st(1.27, 1.19, P[..., 2])
    c = np.maximum(P[..., 2] - neckline(P), 1.178 + .004 * np.sin(P[..., 0] * 21) - P[..., 2]); d = ln(np.stack([np.maximum(d + .004, 0), np.maximum(c + .004, 0)], -1)) + np.minimum(np.maximum(d + .004, c + .004), 0) - .004       # rounded hem
    arm = ln((m(P) - F(SHO + (.016, 0, -.030))) * F((1, .80, .80))) - .052; return np.maximum(d, -arm)
v, f, n = surf(top_sdf, (-.17, -.15, 1.165), (.17, .165, 1.43), .0028); ang = np.arctan2(v[:, 0], v[:, 1] - 0.); put('top', v, f, n, ang=ang)
STR = []                                                                                                                       # spaghetti straps follow the skin over the shoulder
for sx in (-1, 1):
    a = np.linspace(0, 1, 40); y = .088 - .195 * a; p = np.stack([sx * (.082 + .014 * np.sin(np.pi * a)), y, 1.55 + 0 * a], 1)
    for _ in range(60): p[:, 2] -= np.maximum(sk(p.astype(F)[None])[0] - .0050, -.002) * .8
    lim = np.where(y > 0, 1.383, 1.364); p[:, 2] = np.maximum(p[:, 2], np.where((a < .10) | (a > .90), lim - .012, 0)); p[:, 2] = np.convolve(np.pad(p[:, 2], 4, 'edge'), np.ones(9) / 9, 'valid') + .0025 * np.sin(np.pi * a); STR.append(p)
R['straps'] = np.array(STR)
# necklace: hangs on the same skin
a = np.linspace(-1, 1, 90); p = np.stack([.062 * np.sin(a * np.pi * .98) * 1.0, .02 + 0 * a, 1.5 + 0 * a], 1); ph = a * np.pi; p = np.stack([.066 * np.sin(ph) * (1 - .10 * np.cos(ph)), -.012 + .062 * np.cos(ph), 1.505 - .092 * np.exp(-(ph / 1.15) ** 2)], 1)
for _ in range(40):
    q = p.astype(F)[None]; d = sk(q)[0] - .0014; g = np.stack([sk(q + F(e))[0] - sk(q - F(e))[0] for e in np.eye(3) * .002], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; p -= g * d[:, None] * .7
R['chain'] = p; c = p[45]; q = c.astype(F)[None, None]; g = np.array([float(sk(q + F(e)).item() - sk(q - F(e)).item()) for e in np.eye(3) * .003]); R['pend'] = np.stack([c, g / np.linalg.norm(g)])

# =====================================================================  CARGO PANTS
def pants_sdf(P):
    Q = m(P); z = P[..., 2]; zs = np.array([.80, .90, .96, 1.02, 1.062]); hipc = column(P, zs, [.170, .182, .182, .170, .160], [.118, .126, .124, .116, .108], 0 * zs, [-.010, -.014, -.012, -.006, -.002], 2.3)
    zl = np.array([.120, .16, .22, .32, .45, .60, .75, .88, .97]); leg = column(Q, zl, [.112, .118, .122, .120, .114, .108, .104, .098, .080], [.118, .126, .130, .126, .118, .114, .112, .108, .090], [.112, .114, .116, .114, .110, .106, .101, .094, .088], [.004, .002, -.004, -.006, -.004, .004, .006, .000, -.004], 2.2)
    d = su(hipc, leg, .035); sg = np.where(P[..., 0] > 0, 1., 0.) * 17.3; E = np.stack([Q[..., 0], P[..., 1], z], -1)
    th = np.arctan2(P[..., 1], Q[..., 0] - .108); warp = noi(E, (5, 5, 6), sg)
    stack = np.sin((z + .030 * warp + .018 * np.sin(th * 2 + sg)) * 2 * np.pi / .062); low = st(.36, .16, z); d = d - (.0125 * low) * (.5 + .5 * stack) ** 1.4 + .004 * low      # the hem piles up over the boots
    fold = 1 - np.abs(noi(E, (9.5, 9.5, 2.6), sg + 4)); d = d - .0150 * np.clip(fold, -.5, 1) * st(.20, .42, z) * st(1.06, .97, z)                                                # long soft folds
    kn = np.exp(-((z - .58) / .085) ** 2); d = d - .0085 * kn * np.sin((z + .5 * np.abs(P[..., 1]) * np.sign(.0 - P[..., 1]) + .02 * warp) * 2 * np.pi / .052)                          # break at the knee
    d = d - .0030 * np.clip(1 - 1.6 * np.abs(noi(E, (15, 15, 9), sg + 9)), 0, 1) * st(1.06, 1.0, z)                                                                                   # crisp foil creases
    ax = np.array([[0, 1, 0], [-.05, 0, 1], [1, 0, .05]]); ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); po = rbox(Q, (.208, .008, .700), (.078, .096, .019), .012, ax); po = po - .0035 * noi(E, (16, 16, 16), sg + 2); fl = rbox(Q, (.216, .008, .772), (.083, .034, .022), .008, ax); d = su(d, po, .010); d = su(d, fl, .005)
    d = np.minimum(d, column(P, np.array([1.030, 1.074]), [.1635, .1555], [.111, .1045], [0, 0], [-.004, 0], 2.3) - .003)                                                               # waistband
    for a_ in (.38, 1.25, 2.55): c = np.array([.166 * np.sin(a_), .1125 * np.cos(a_), 1.050]); t_ = np.array([np.cos(a_), -np.sin(a_), 0]); nn = np.array([np.sin(a_), np.cos(a_), 0]); d = np.minimum(d, rbox(Q, c, (.006, .027, .0045), .002, np.stack([t_, (0, 0, 1), nn])))
    d = np.maximum(d, z - 1.0745); inner = column(Q, zl, [.100, .106, .110, .108, .10, .09, .09, .08, .06], [.106, .114, .118, .114, .10, .1, .1, .09, .07], [.112, .114, .116, .114, .110, .106, .101, .094, .088], 0 * zl, 2.2); d = np.maximum(d, -np.maximum(inner, z - .34)); d = np.maximum(d, -np.maximum(trunk_sdf(P) - .0015, 1.045 - z)); return d
v, f, n = surf(pants_sdf, (-.26, -.17, .105), (.26, .17, 1.085), .0050); Q = m(v); put('pants', v, f, n)
R['snaps'] = np.array([[sx * .240, .008 + sy * .055, .757] for sx in (-1, 1) for sy in (-1, 1)] + [[0, .116, 1.050]])

# =====================================================================  INLINE SKATE (right foot, centre line x = 0, ankle joint at y = 0)
def boot_sdf(P):
    d = ell(P, (0, .105, .143), (.050, .078, .043)); d = su(d, cone(P, (0, .10, .140), (0, -.045, .146), .044, .042), .02); d = su(d, cone(P, (0, .075, .165), (0, .010, .235), .030, .044), .03); d = su(d, column(P, np.array([.13, .20, .27, .335]), [.043, .046, .050, .056], [.052, .054, .060, .066], 0 * np.zeros(4), [-.028, -.022, -.018, -.016], 2.3), .025); d = np.maximum(d, .104 - P[..., 2]); d = np.maximum(d, P[..., 2] - .330 - .25 * (P[..., 1] + .02) * -1 * .3)
    return np.maximum(d, -column(P, np.array([.25, .30, .36]), [.038, .043, .047], [.047, .053, .057], np.zeros(3), [-.018, -.018, -.016], 2.3))
v, f, n = surf(boot_sdf, (-.075, -.105, .095), (.075, .200, .35), .0026); put('boot', v, f, n)
def sole_sdf(P): d = rbox(P, (0, .035, .1055), (.041, .128, .0085), .006); fr = rbox(P, (0, .026, .066), (.0125, .150, .036), .004); hole = sph(P * F((0, 1, 1)), (0, 0, 0), 0) * 0 + 1; 
def frame_sdf(P):
    d = rbox(P, (0, .026, .070), (.0150, .152, .031), .003)
    for y in (-.092, -.014, .066, .146): d = np.maximum(d, -(ln((P - F((0, y, .038)))[..., 1:]) - .0415))
    d = np.maximum(d, -(np.abs(P[..., 0]) - .0118) * 1.0 if False else d); pl = rbox(P, (0, .030, .1025), (.036, .130, .0055), .003); return su(d, pl, .006)
v, f, n = surf(frame_sdf, (-.045, -.135, .030), (.045, .19, .115), .0024); put('frame', v, f, n)
R['wheels'] = np.array([-.092, -.014, .066, .146])

# =====================================================================  HANDS (right hand, wrist at the origin, x = back of the hand (outwards), y = thumb side, z = towards the elbow)
def fingers(curl, spread=0., thumb=(.5, .4)):
    B = []; base = [(.0, .031, -.088, .0082, (.040, .024, .020)), (.0, .0105, -.092, .0085, (.044, .028, .021)), (.0, -.0105, -.089, .0080, (.041, .026, .020)), (.0, -.030, -.082, .0070, (.032, .020, .018))]
    for i, (x, y, z, r, L) in enumerate(base):
        p = np.array([x, y, z]); a = 0.; pts = [p]; sp = spread * (1.5 - i) * .16; c = curl[i] if hasattr(curl, '__len__') else curl
        for k, l in enumerate(L): a += c * (.75, 1.0, .7)[k]; p = p + l * np.array([-np.sin(a), np.sin(sp) * np.cos(a), -np.cos(a) * np.cos(sp)]); pts.append(p)
        B.append((pts, [r * 1.04, r, r * .93, r * .80]))
    o, b = thumb; p0 = np.array([-.006, .026, -.022]); d1 = np.array([-.45 * b, np.sin(o + .35), -np.cos(o + .35)]); d1 /= np.linalg.norm(d1); d2 = np.array([-.45 * b - .5 * b, np.sin(o * .7), -np.cos(o * .7)]); d2 /= np.linalg.norm(d2); p1 = p0 + d1 * .040; p2 = p1 + d1 * .012 + d2 * .022; p3 = p2 + d2 * .024; B.append(([p0, p1, p2, p3], [.0145, .0108, .0098, .0082])); return B
def hand_sdf(P, B):
    d = rbox(P, (0, .001, -.052), (.0125, .0375, .042), .0115); d = su(d, cone(P, (0, 0, .012), (0, .002, -.030), .0215, .020), .016); d = su(d, ell(P, (-.008, .022, -.036), (.013, .016, .026)), .012); d = su(d, ell(P, (-.008, -.024, -.048), (.010, .013, .030)), .012)
    for pts, rs in B: d = su(d, poly(P, pts, rs), .0055 if len(B) else .005)
    return d
HP = dict(relax=(fingers([.32, .38, .42, .46], .3, (.45, .5))), open=(fingers(.06, 1.2, (.95, .1))), grip=(fingers([.92, .95, .98, 1.0], 0., (.35, 1.5))), hook=(fingers([.55, .55, .56, .58], .25, (.8, .55))))
for k, B in HP.items():
    v, f, n = surf(lambda P: np.maximum(hand_sdf(P, B), P[..., 2] - .010), (-.085, -.060, -.200), (.030, .085, .012), .0019); tip = np.zeros(len(v))
    for pts, rs in B: e = pts[-1] - pts[-2]; e /= np.linalg.norm(e); back = np.array([1, 0, 0]) - e * e[0]; back /= np.linalg.norm(back) + 1e-9; q = v - (pts[-1] + back * rs[-1] * .75 - e * .002); tip = np.maximum(tip, 1 - st(.0045, .0056, np.sqrt((q * q).sum(1))))
    put('hand_' + k, v, f, n, nail=tip)

# =====================================================================  HAIR: every strand walks down over the skull, then falls
g = np.random.default_rng(11); h = .004; lo = np.array([-.14, -.16, 1.44]); hi = np.array([.14, .16, 1.83]); nn = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[k] + h * np.arange(nn[k]) for k in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(F); VH = hn(G)
def dist(p): return map_coordinates(VH, ((p - lo) / h).T, order=1, mode='nearest')
def grad(p): a = np.stack([dist(p + e) - dist(p - e) for e in np.eye(3) * .003], -1); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)
N = 5200; u = g.normal(size=(N * 5, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); p = np.array([0, -1.0, 2.2]) / 100 + HC + u * .115
for _ in range(30): p -= grad(p) * dist(p)[:, None] * .8
p = p[(scalp(toH(p)) > g.uniform(-.1, .5, len(p))) & (np.abs(dist(p)) < .001)][:N]; N = len(p); side = np.sign(p[:, 0] - .004 * np.sin(toH(p)[:, 1])); side[side == 0] = 1; lift = g.uniform(.0015, .0115, N) ** 1.0; back = g.random(N); S = 30; STEP = .0205; W = [p.copy()]; vel = np.zeros((N, 3)); clump = g.integers(0, 260, N); cj = g.normal(size=(260, 3)); L = g.normal(1.0, .05, N) * np.where(toH(p)[:, 2] < 0, .93, 1.0)
nrm = grad(p); vel = nrm * .5 + np.stack([side * .9, -.45 + 0 * side, .0 * side], 1)
for k in range(1, S):
    H = toH(p); near = np.exp(-np.maximum(dist(p) - .010, 0) / .012); down = np.stack([side * np.interp(H[:, 2], [2, 9], [.0, .85]), np.interp(H[:, 2], [-6, 0, 8], [-.05, -.30, -.62]) * np.where(H[:, 1] > -7, 1, .0), -np.ones(N)], 1); vel = vel * .45 + down * .75; vel += (cj[clump] * .06 + g.normal(size=(N, 3)) * .018) * (k > 6)[None] if False else (cj[clump] * .055 + g.normal(size=(N, 3)) * .016) * float(k > 6)
    vel /= np.linalg.norm(vel, axis=1, keepdims=True); p = p + vel * (STEP * L)[:, None]
    for _ in range(3):
        d = dist(p); q = np.maximum(lift * min(1, k / 3) + .002 - d, 0); p = p + grad(p) * q[:, None]
        bk = -.128 - .02 * back - p[:, 1]; t_ = (p[:, 2] < 1.50) & (np.abs(p[:, 0]) < .17); p[:, 1] = np.where(t_, np.minimum(p[:, 1], -.112 - .035 * back), p[:, 1]) if k > 10 else p[:, 1]
    p[:, 0] = np.where(p[:, 2] < 1.56, p[:, 0] * .985, p[:, 0]); W.append(p.copy())
W = np.stack(W, 1)
for _ in range(3): W[:, 2:-1] = .25 * W[:, 1:-2] + .5 * W[:, 2:-1] + .25 * W[:, 3:]
R['hair'] = W.astype(F); R['hair_c'] = clump.astype(F); print('hair', W.shape, 'lowest', W[..., 2].min(), f'{time.time() - T0:.0f}s')
# brows and lashes
B = []
for sx in (-1, 1):
    for _ in range(230):
        a = g.random() ** .9; x = 1.30 + 3.75 * a; z = 2.42 + .90 * np.sin(a * 2.2) - .35 * a + g.normal(0, .16 * (1 - .55 * a)); th = np.interp(a, [0, .3, 1], [1.2, .45, -.15]) + g.normal(0, .12); l = .75 * (1 - .4 * a); q = np.array([[x + np.cos(th) * l * s_, 9.0, z + np.sin(th) * l * s_] for s_ in (0, .5, 1)])
        P3 = q / 100 + HC; P3[:, 1] = HC[1] + .10
        for _k in range(25): P3[:, 1] -= np.clip(hn(P3.astype(F)[None])[0] - np.array([.0002, .0011, .0012]), -.003, .02) * .8
        P3[:, 0] *= sx; B.append(P3)
R['brow'] = np.array(B); B = []
for sx in (-1, 1):
    for _ in range(74):
        a = g.uniform(-.93, .97); up = 1 if g.random() < .72 else -1; zz = EYE[2] + .20 * a + (up * (.52 if up > 0 else .34)) * np.sqrt(1 - a * a) ** (.9 if up > 0 else 1); xx = EYE[0] + 1.72 * a; yy = EYE[1] + np.sqrt(max(.05, (ER + .12) ** 2 - (xx - EYE[0]) ** 2 - (zz - EYE[2]) ** 2)); l = (.80 if up > 0 else .30) * (.75 + .35 * max(a, 0)); o = np.array([.35 * a, .8, .0]); q = [np.array([xx, yy, zz]) + o * l * s_ + np.array([.15 * a, 0, up * .75]) * l * s_ ** 1.7 for s_ in (0, .4, .7, 1)]; q = np.array(q) / 100 + HC; q[:, 0] *= sx; B.append(q)
R['lash'] = np.array(B); R['eye'] = np.array([[sx * EYE[0] / 100, EYE[1] / 100 + HC[1], EYE[2] / 100 + HC[2]] for sx in (-1, 1)]); R['eye_r'] = ER / 100; R['HC'] = HC
for k, q in J.items(): R['J_' + k] = np.array(q, float)
np.savez(OUT, **R); print('saved', OUT, f'{time.time() - T0:.0f}s')
