"""python geo_body.py OUT.npz
The skater, written as signed-distance formulas and turned into meshes with marching cubes: head, skin, ribbed top, cargo pants, inline skates,
hands in four poses, eyes, brows, lashes and every strand of hair. Rest pose: standing on her skates, arms 35 degrees out. Metres, x right, y forward, z up."""
import sys, os, numpy as np, time
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
OUT = sys.argv[1] if len(sys.argv) > 1 else 'body.npz'; F = np.float32; R = {}
# ---- skeleton (shared with rig.py)
HIP, KNEE, ANK = np.array([.088, 0, 1.005]), np.array([.094, .012, .592]), np.array([.096, 0, .178]); SHO = np.array([.162, -.008, 1.432]); ARM = np.array([np.sin(np.radians(35)), 0, -np.cos(np.radians(35))]); ELB = SHO + ARM * .265; WRI = ELB + ARM * .236
J = dict(pelvis=(0, 0, 1.03), spine=(0, 0, 1.12), chest=(0, 0, 1.24), neck=(0, -.012, 1.478), head=(0, .004, 1.552), hip=HIP, knee=KNEE, ank=ANK, cla=(.03, 0, 1.445), sho=SHO, elb=ELB, wri=WRI)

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

# =====================================================================  FLESH: the anatomical body, turned into distance volumes so that cloth and hair can lie on it
import anatomy as AN; from geo_head import HC, toH, m; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter
BD = AN.build(); HL = np.array(AN.LIKE.get('hair', [[0, 1, 3, 5, 6.5, 8], [6.4, 6.3, 5.9, 4.6, 1.5, -1]])) * (AN.HEADK[-1] if AN.LIKE else 1); EZ_ = (BD['eye'][2] - HC[2]) * 100
def scalp(H):
    """> 0 where hair grows: forehead line and temples as drawn, over the ears, nape."""
    a = np.abs(H[..., 0]); return np.where(H[..., 1] > 1.6, H[..., 2] - EZ_ - np.interp(a, HL[0], HL[1]), H[..., 2] - np.interp(H[..., 1], [-9, -5, -2.2, -.2, 1.6], [-6.2, -5.4, -1.0, 2.3, 4.2]))

fv, ff, fn = BD['v'], BD['f'], BD['n']; J['elb'], J['wri'] = ELB, WRI; armw = sum(BD['W'][k + c] for k in ('dlt', 'utw', 'uarm', 'farm', 'ftw', 'hand') for c in 'RL'); print('flesh', fv.shape, f'{time.time() - T0:.0f}s', flush=True)
class Vol:
    """Signed distance to a set of oriented surface points, sampled on a grid."""
    def __init__(s, lo, hi, h, on, sm=.6):
        s.lo, s.h = np.array(lo, float), h; n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1; G = np.stack(np.meshgrid(*[s.lo[k] + h * np.arange(n[k]) for k in range(3)], indexing='ij'), -1); t = cKDTree(fv[on]); P = G.reshape(-1, 3); c = max(1, int(.016 / h)); Gc = G[::c, ::c, ::c]; dc, ic = t.query(Gc.reshape(-1, 3), workers=-1); sg = np.sign(((Gc.reshape(-1, 3) - fv[on][ic]) * fn[on][ic]).sum(1)); C_ = (dc * sg).reshape(Gc.shape[:3]); full = map_coordinates(C_, np.indices(n) / c, order=1, mode='nearest').ravel(); near = np.abs(full) < .034; d, i = t.query(P[near], k=5, workers=-1); p, q = fv[on][i], fn[on][i]; w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); pl = (((P[near][:, None] - p) * q).sum(-1) * w).sum(1); far = np.clip((d[:, 0] - .004) / .006, 0, 1); full[near] = pl * (1 - far) + np.sign(pl) * d[:, 0] * far; s.V = gaussian_filter(full.reshape(n), sm).astype(F)
    def __call__(s, P): return map_coordinates(s.V, np.moveaxis((np.asarray(P) - s.lo) / s.h, -1, 0), order=1, mode='nearest').astype(F)
sk = Vol((-.56, -.20, .92), (.56, .20, 1.84), .005, np.arange(0, len(fv), 2)); tr_on = armw < .5; trunk_sdf = Vol((-.21, -.19, .92), (.21, .19, 1.50), .0045, tr_on); soft = Vol((-.21, -.19, .92), (.21, .19, 1.50), .0045, tr_on, 2.4); print('volumes', f'{time.time() - T0:.0f}s', flush=True)
def cloth_sdf(P):
    """The trunk as a stretched knit sees it: small forms of the chest are bridged, not followed."""
    u = st(1.20, 1.25, P[..., 2]) * st(1.375, 1.33, P[..., 2]) * st(-.01, .03, P[..., 1]); return trunk_sdf(P) * (1 - u) + (soft(P) - .0030) * u
hn = sk
def blend_W(P, k=6):
    """Weights for something lying on the skin: those of the skin beneath it."""
    d, i = cKDTree(fv).query(P, k=k, workers=-1); w = 1 / (d + 2e-3); w /= w.sum(1, keepdims=True); return {n: (a[i] * w).sum(1) for n, a in BD['W'].items() if a[i].max() > 0}
def put_W(key, P):
    for n, a in blend_W(P).items(): R[f'{key}_W_{n}'] = a.astype(F)

# =====================================================================  RIBBED TOP: a skin four millimetres off the body, cut by a neckline
def neckline(P):
    Q = m(P); x = Q[..., 0]; fr = np.minimum(1.370 + .9 * np.maximum(x - .045, 0) ** 1.35, 1.392 - .55 * np.maximum(x - .098, 0)); bk = np.minimum(1.350 + .12 * x, 1.362 - .4 * np.maximum(x - .10, 0)); k = np.clip(.5 + P[..., 1] / .05, 0, 1); return bk + (fr - bk) * k
def top_sdf(P):
    hug = .0045 + .0035 * np.exp(-((P[..., 2] - 1.285) / .03) ** 2); d = cloth_sdf(P) - hug; d = d - .0018 * np.maximum(noi(P, (9, 9, 26), 2.), -1) * st(1.27, 1.19, P[..., 2])
    c = np.maximum(P[..., 2] - neckline(P), 1.178 + .004 * np.sin(P[..., 0] * 21) - P[..., 2]); d = ln(np.stack([np.maximum(d + .004, 0), np.maximum(c + .004, 0)], -1)) + np.minimum(np.maximum(d + .004, c + .004), 0) - .004       # rounded hem
    arm = ln((m(P) - F(SHO + (.016, 0, -.030))) * F((1, .80, .80))) - .052; return np.maximum(d, -arm)
v, f, n = surf(top_sdf, (-.17, -.15, 1.165), (.17, .165, 1.43), .0034); ang = np.arctan2(v[:, 0], v[:, 1] - 0.); put('top', v, f, n, ang=ang); put_W('top', v)
STR = []                                                                                                                       # spaghetti straps follow the skin over the shoulder
for sx in (-1, 1):
    a = np.linspace(0, 1, 40); y = .088 - .195 * a; p = np.stack([sx * (.109 + .012 * np.sin(np.pi * a)), y, 1.55 + 0 * a], 1)
    for _ in range(60): p[:, 2] -= np.maximum(sk(p.astype(F)[None])[0] - .0050, -.002) * .8
    lim = np.where(y > 0, 1.381, 1.360); p[:, 2] = np.maximum(p[:, 2], np.where((a < .10) | (a > .90), lim - .012, 0)); p[:, 2] = np.convolve(np.pad(p[:, 2], 4, 'edge'), np.ones(9) / 9, 'valid') + .0025 * np.sin(np.pi * a); STR.append(p)
R['straps'] = np.array(STR); put_W('straps', R['straps'].reshape(-1, 3))
# necklace: hangs on the same skin
a = np.linspace(-1, 1, 90); p = np.stack([.062 * np.sin(a * np.pi * .98) * 1.0, .02 + 0 * a, 1.5 + 0 * a], 1); ph = a * np.pi; p = np.stack([.066 * np.sin(ph) * (1 - .10 * np.cos(ph)), -.012 + .062 * np.cos(ph), 1.505 - .092 * np.exp(-(ph / 1.15) ** 2)], 1)
for _ in range(40):
    q = p.astype(F)[None]; d = sk(q)[0] - .0014; g = np.stack([sk(q + F(e))[0] - sk(q - F(e))[0] for e in np.eye(3) * .002], -1); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; p -= g * d[:, None] * .7
R['chain'] = p; put_W('chain', p); c = p[45]; q = c.astype(F)[None, None]; g = np.array([float(sk(q + F(e)).item() - sk(q - F(e)).item()) for e in np.eye(3) * .003]); R['pend'] = np.stack([c, g / np.linalg.norm(g)])

# =====================================================================  CARGO PANTS
def waist(a, off, z=1.050):
    d_ = np.array([np.sin(a), np.cos(a), 0]); r = np.linspace(.05, .20, 300); q = np.array([0, -.015, z]) + d_ * r[:, None]; k = trunk_sdf(q.astype(F)[None])[0]; return q[np.argmin(np.abs(k - off))]
def pants_sdf(P):
    Q = m(P); z = P[..., 2]; zs = np.array([.80, .90, .96, 1.02, 1.062]); hipc = column(P, zs, [.170, .182, .182, .170, .160], [.118, .126, .124, .116, .108], 0 * zs, [-.010, -.014, -.012, -.006, -.002], 2.3)
    hipc = hipc * (1 - st(.985, 1.035, z)) + (trunk_sdf(P) - .0125) * st(.985, 1.035, z); hipc = np.where(z > .935, su(hipc, np.maximum(trunk_sdf(P) - .008, .935 - z), .02), hipc)
    zl = np.array([.120, .16, .22, .32, .45, .60, .75, .88, .97]); leg = column(Q, zl, [.112, .118, .122, .120, .114, .108, .104, .098, .080], [.118, .126, .130, .126, .118, .114, .112, .108, .090], [.112, .114, .116, .114, .110, .106, .101, .094, .088], [.004, .002, -.004, -.006, -.004, .004, .006, .000, -.004], 2.2)
    d = su(hipc, leg, .035); sg = np.where(P[..., 0] > 0, 1., 0.) * 17.3; E = np.stack([Q[..., 0], P[..., 1], z], -1)
    th = np.arctan2(P[..., 1], Q[..., 0] - .108); warp = noi(E, (5, 5, 6), sg)
    stack = np.sin((z + .030 * warp + .018 * np.sin(th * 2 + sg)) * 2 * np.pi / .062); low = st(.36, .16, z); d = d - (.0088 * low) * (.5 + .5 * stack) ** 1.2 + .004 * low      # the hem piles up over the boots
    fold = 1 - np.abs(noi(E, (9.5, 9.5, 2.6), sg + 4)); d = d - .0135 * np.clip(fold, -.5, 1) * st(.20, .42, z) * st(1.06, .97, z)                                                # long soft folds
    kn = np.exp(-((z - .58) / .085) ** 2); d = d - .0060 * kn * np.sin((z + .5 * np.abs(P[..., 1]) * np.sign(.0 - P[..., 1]) + .02 * warp) * 2 * np.pi / .052)                          # break at the knee
    d = d - .0014 * np.clip(1 - 1.6 * np.abs(noi(E, (15, 15, 9), sg + 9)), 0, 1) * st(1.06, 1.0, z)                                                                                   # crisp foil creases
    ax = np.array([[0, 1, 0], [-.05, 0, 1], [1, 0, .05]]); ax = ax / np.linalg.norm(ax, axis=1, keepdims=True); po = rbox(Q, (.208, .008, .700), (.078, .096, .019), .012, ax); po = po - .0035 * noi(E, (16, 16, 16), sg + 2); fl = rbox(Q, (.216, .008, .772), (.083, .034, .022), .008, ax); d = su(d, po, .010); d = su(d, fl, .005)
    d = np.minimum(d, np.maximum(trunk_sdf(P) - .0150, np.maximum(1.030 - z, z - 1.0745)))                                                               # waistband
    for a_ in (.38, 1.25, 2.55): c = waist(a_, .0165); t_ = np.array([np.cos(a_), -np.sin(a_), 0]); nn = np.array([np.sin(a_), np.cos(a_), 0]); d = np.minimum(d, rbox(Q, c, (.006, .027, .0045), .002, np.stack([t_, (0, 0, 1), nn])))
    d = np.maximum(d, z - 1.0745); inner = column(Q, zl, [.100, .106, .110, .108, .10, .09, .09, .08, .06], [.106, .114, .118, .114, .10, .1, .1, .09, .07], [.112, .114, .116, .114, .110, .106, .101, .094, .088], 0 * zl, 2.2); d = np.maximum(d, -np.maximum(inner, z - .34)); d = np.maximum(d, -np.maximum(trunk_sdf(P) - .0015, 1.045 - z)); return d
v, f, n = surf(pants_sdf, (-.26, -.17, .105), (.26, .17, 1.085), .0058); Q = m(v); put('pants', v, f, n)
R['snaps'] = np.array([[sx * .240, .008 + sy * .055, .757] for sx in (-1, 1) for sy in (-1, 1)] + [waist(0., .0165)])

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

# =====================================================================  HAIR: every strand walks down over the skull, then falls
g = np.random.default_rng(11); h = .004; lo = np.array([-.14, -.16, 1.44]); hi = np.array([.14, .16, 1.83]); nn = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[k] + h * np.arange(nn[k]) for k in range(3)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(F); VH = Vol(lo, hi, h, np.flatnonzero(fv[:, 2] > 1.40)).V[:nn[0], :nn[1], :nn[2]]
def dist(p): return map_coordinates(VH, ((p - lo) / h).T, order=1, mode='nearest')
def grad(p): a = np.stack([dist(p + e) - dist(p - e) for e in np.eye(3) * .003], -1); return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)
N = 13000; u = g.normal(size=(N * 4, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); p = np.array([0, -1.0, 2.2]) / 100 + HC + u * .115
for _ in range(30): p -= grad(p) * dist(p)[:, None] * .8
p = p[(scalp(toH(p)) > g.uniform(-.1, .5, len(p))) & (np.abs(dist(p)) < .001)][:N]; N = len(p); front = (toH(p)[:, 1] > 1.2) & (g.random(N) < .46); side = np.sign(p[:, 0] + .008 - .004 * np.sin(toH(p)[:, 1])); side[side == 0] = 1; lift = g.uniform(.0015, .0115, N) ** 1.0; back = g.random(N); S = 30; STEP = .0205; W = [p.copy()]; vel = np.zeros((N, 3)); clump = g.integers(0, 260, N); cj = g.normal(size=(260, 3)); L = g.normal(1.0, .05, N) * np.where(toH(p)[:, 2] < 0, .93, 1.0)
nrm = grad(p); vel = nrm * .5 + np.stack([side * .9, -.45 + 0 * side, .0 * side], 1)
for k in range(1, S):
    H = toH(p); near = np.exp(-np.maximum(dist(p) - .010, 0) / .012); down = np.stack([side * np.interp(H[:, 2], [2, 9], [.0, .85]), np.interp(H[:, 2], [-6, 0, 8], [-.05, -.30, -.62]) * np.where(H[:, 1] > -7, 1, .0), -np.ones(N)], 1); vel = vel * .45 + down * .75; vel += (cj[clump] * .06 + g.normal(size=(N, 3)) * .018) * (k > 6)[None] if False else (cj[clump] * .055 + g.normal(size=(N, 3)) * .016) * float(k > 6)
    vel /= np.linalg.norm(vel, axis=1, keepdims=True); p = p + vel * (STEP * L)[:, None]
    for _ in range(3):
        d = dist(p); q = np.maximum(lift * min(1, k / 3) + .002 - d, 0); p = p + grad(p) * q[:, None]
        t_ = (p[:, 2] < 1.50) & (np.abs(p[:, 0]) < .17) & ~front; p[:, 1] = np.where(t_, np.minimum(p[:, 1], -.112 - .035 * back), p[:, 1]) if k > 10 else p[:, 1]
    p[:, 0] = np.where((p[:, 2] < 1.56) & ~front, p[:, 0] * .985, p[:, 0])
    if k > 7:                                                                 # locks that fall forward over the shoulders and lie on the top
        q = p[front]; sx = np.sign(q[:, 0]); low = q[:, 2] < 1.60; q[:, 1] += np.where(low & (q[:, 2] > 1.42), .0062, 0.); q[:, 0] += np.where(low, (sx * (.070 + .030 * back[front]) - q[:, 0]) * .16, 0.)
        for _ in range(4): d = np.minimum(sk(q.astype(F)[None])[0], top_sdf(q.astype(F)[None])[0]) - (.004 + .010 * lift[front] / .0115); g_ = np.stack([sk((q + e).astype(F)[None])[0] - sk((q - e).astype(F)[None])[0] for e in np.eye(3) * .004], -1); g_ /= np.linalg.norm(g_, axis=1, keepdims=True) + 1e-9; q = q - g_ * np.minimum(d, 0)[:, None]
        p[front] = q
    W.append(p.copy())
W = np.stack(W, 1)
for _ in range(3): W[:, 2:-1] = .25 * W[:, 1:-2] + .5 * W[:, 2:-1] + .25 * W[:, 3:]
R['hair'] = W.astype(F); R['hair_front'] = front.astype(F); R['hair_c'] = clump.astype(F); print('hair', W.shape, 'lowest', W[..., 2].min(), f'{time.time() - T0:.0f}s')

# =====================================================================  FACE: colour masks, brows, lashes; then the skin nobody sees is dropped
EY, ER = BD['eye'], BD['eye_r']; Hv = toH(fv); Qh = m(Hv); ex, ey, ez = (EY - HC) * 100; x, y, z = Qh[:, 0], Qh[:, 1], Hv[:, 2]; ed = np.minimum(BD['eyed']['R'], BD['eyed']['L']); GG = lambda cx, cz, sx, sz: np.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)
face = st(2., 4., y) * (z > -9.5); up = z > ez + .10 * (x - ex) - .06; mo = BD['lipd'] < 5.; mz = Hv[(BD['lipd'] < 1.3) & (y > 6)][:, 2].mean(); lip = 1 - st(5.25, 5.95, BD['lipd']); R['mouth'] = fv[(BD['lipd'] < 2.) & (np.abs(fv[:, 0]) < .004)].max(0) * (0, 1, 0) + (0, 0, mz / 100 + HC[2]); print('mouth', (R['mouth'] - HC) * 100, 'eye', ex, ey, ez)
line = np.where(up, .92 * (1 - st(1.0, 1.8, ed)), .40 * (1 - st(.7, 1.5, ed))) * (x > ex - 1.25); line = np.maximum(line, .60 * np.exp(-((z - ez - .24 - .34 * (x - ex - 1.30)) / .070) ** 2) * st(ex + 1.72, ex + 1.42, x) * st(ex + 1.15, ex + 1.35, x) * (y > 4)); line = np.maximum(line, .30 * np.exp(-(BD['lipd'] / .40) ** 2))
blush = GG(ex + 1.35, ez - 2.6, 1.6, 1.15) * face * .9 + .50 * GG(0, ez - 3.1, .9, .8) * (y > 8.6) + .35 * GG(0, mz - 2.6, 1.0, .7) * face; shade = np.where(up, 1 - st(1.6, 4.6, ed), .22 * (1 - st(1., 3.2, ed))) * face
ear = st(6.3, 7.0, x) * (np.abs(z - ez + 1.2) < 3.6) * (y < 2) * (y > -4); blush = np.maximum(blush, .35 * ear)
def lateral(P, n):                                                          # blood under knuckles, fingertips, elbows
    q = P - WRI; o = np.zeros(len(P)); nail = np.zeros(len(P)); L = (q @ AN.HB.T); Hn = n @ AN.HB.T
    for f_ in range(1, 6):
        p = [BD['handJ'][f_, i] for i in (1, 2, 3, 4)]; d_ = [unit_(p[i + 1] - p[i]) for i in range(3)]; bk = BD['handB'][f_]
        for i in (0, 1, 2): c = p[i] + bk * .008; o = np.maximum(o, .55 * np.exp(-(ln(L - c) / .0085) ** 2) * st(.1, .5, Hn @ bk))
        o = np.maximum(o, .40 * np.exp(-(ln(L - p[3]) / .010) ** 2)); a, s_ = d_[2], np.cross(d_[2], bk); s_ = unit_(s_); lr, wr = (.0078, .0060) if f_ == 1 else (.0062, .0048 if f_ < 5 else .0041); c = p[3] - a * .0050; e = L - c; r_ = (np.abs(e @ a / lr) ** 3 + np.abs(e @ s_ / wr) ** 3) ** (1 / 3); nail = np.maximum(nail, (1 - st(.88, 1.02, r_)) * st(.30, .55, Hn @ bk) * (ln(e) < .013))
    return o, nail
unit_ = lambda v: np.asarray(v) / (np.linalg.norm(v) + 1e-12); red, nail = np.zeros(len(fv)), np.zeros(len(fv))
for sx in (-1, 1): on = np.sign(fv[:, 0]) == sx; a_, b_ = lateral(fv[on] * (sx, 1, 1), fn[on] * (sx, 1, 1)); red[on], nail[on] = a_, b_
el = ln(m(fv) - F(ELB + (0, -.022, 0))); red = np.maximum(red, .45 * np.exp(-(el / .022) ** 2)); red = np.maximum(red, .22 * np.exp(-(ln(m(fv) - F(SHO + (.02, 0, .035))) / .04) ** 2)); blush = np.maximum(blush, red)
fc_ = np.flatnonzero((fv[:, 2] > 1.58) & (fv[:, 1] > -.02)); FT = cKDTree(fv[fc_])
def settle(P, off):
    """Lay points on the skin of the face: come from the front, then drop along the skin's own normal."""
    P = P.copy(); P[:, 1] = HC[1] + .125; k_ = np.argsort(((fv[fc_][:, None, (0, 2)] - P[None][..., (0, 2)]) ** 2).sum(-1) - .02 * fv[fc_][:, None, 1] * .01, axis=0)[0]; P[:, 1] = fv[fc_][k_, 1]
    for _ in range(4): d, i = FT.query(P, k=6); w = 1 / (d + 3e-4) ** 2; w /= w.sum(1, keepdims=True); c, n = (fv[fc_][i] * w[..., None]).sum(1), (fn[fc_][i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); P += n * (off - ((P - c) * n).sum(1))[:, None]
    return P
BX = np.array(AN.LIKE.get('brow', [[1.55, 3.0, 4.0, 5.0], [1.22, 1.50, 1.72, 1.32]])) * (AN.HEADK[-1] if AN.LIKE else 1); BR = []
for sx in (-1, 1):
    for _ in range(420):
        a = g.random() ** .95
        if a < .14 and g.random() > .30 + a * 4.5: continue
        xb = np.interp(a, [0, .42, .66, 1], BX[0]); mid = ez + np.interp(a, [0, .42, .66, 1], BX[1]); wd = np.interp(a, [0, .12, .6, 1], [.15, .22, .15, .04]); u = g.uniform(-1, 1); th = np.interp(a, [0, .15, .45, .7, 1], [1.15, .62, .28, .04, -.38]) - .30 * u * (a > .1) + g.normal(0, .10); l = np.interp(a, [0, .3, 1], [.42, .55, .40]) * g.uniform(.75, 1.1); q = np.array([[xb + np.cos(th) * l * s_, 9., mid + u * wd + np.sin(th) * l * s_] for s_ in (0, .5, 1)]) / 100 + HC; q = settle(q, np.array([.0001, .0007, .0009])); q[:, 0] *= sx; BR.append(q)
LA, LR = [], []; rim = np.flatnonzero((ed < 1.15) & (ed > .35) & (fv[:, 0] > 0))
for sx in (-1, 1):
    pr = fv[rim]; pu = pr[z[rim] > ez + .10 * (x[rim] - ex)]; pl_ = pr[z[rim] <= ez + .10 * (x[rim] - ex)]; ru, rl = rim[z[rim] > ez + .10 * (x[rim] - ex)], rim[z[rim] <= ez + .10 * (x[rim] - ex)]
    for i in range(150):
        top_ = i < 112; P_, I_ = (pu, ru) if top_ else (pl_, rl); lo_, hi_ = P_[:, 0].min(), P_[:, 0].max(); a = g.uniform(.10, .985) if top_ else g.uniform(.25, .95); X0 = lo_ + (hi_ - lo_) * a; k_ = np.argsort(np.abs(P_[:, 0] - X0))[:5]; k_ = k_[np.argmax(P_[k_, 1])]; b0 = P_[k_]; e = b0 - EY; e = unit_(e * (0, 1, 1)); l = (np.interp(a, [0, .3, .75, 1], [.24, .40, .58, .50]) if top_ else .15) * g.uniform(.8, 1.1) / 100; fan = np.array([(a - .42) * .95 + g.normal(0, .07), 0, 0]); d0 = unit_(e * (1, 1, .55 if top_ else 1.) + fan); c0 = np.array([fan[0] * .35, -.05, .55 if top_ else -.25]); q = np.array([b0 + d0 * l * s_ * .95 + c0 * l * s_ ** 1.9 for s_ in (0, .35, .7, 1)]); q[:, 0] *= sx; LA.append(q); LR.append(I_[k_] if sx > 0 else -I_[k_])
fl = cKDTree(fv).query(fv[[abs(i) for i in LR]] * np.where(np.array(LR)[:, None] < 0, -1, 1) ** np.array([1, 0, 0]))[1]
R['brow'], R['lash'] = np.array(BR), np.array(LA); R['lash_d'] = np.stack([BD['keys'][k][fl] for k in AN.FACE], 1); R['eye'] = np.array([EY * (-1, 1, 1), EY]); R['eye_r'] = ER; R['HC'] = HC; R['canl'] = BD['canl']; R['keynames'] = np.array(AN.FACE); R['teeth_v'], R['teeth_f'] = BD['teeth_v'].astype(F), BD['teeth_f']; R['teeth_n'] = AN.normals(BD['teeth_v'], BD['teeth_f']).astype(F); R.update({'teeth_K_' + k: a.astype(F) for k, a in BD['teeth_K'].items() if np.abs(a).max() > 1e-5})
cap = st(-.3, .5, scalp(Hv)) * (z > -7); tp = top_sdf(fv[None])[0]; hid = (((tp < -.0022) & (fv[:, 2] > 1.196) & (fv[:, 2] < neckline(fv) - .012) & (armw < .3)) | ((fv[:, 2] < 1.030) & (armw < .3))); keepf = ~hid[ff].all(1); us = np.unique(ff[keepf]); re_ = np.full(len(fv), -1); re_[us] = np.arange(len(us)); put('flesh', fv[us].astype(F), re_[ff[keepf]].astype(np.int32), fn[us].astype(F), lip=lip[us], line=line[us], blush=blush[us], shade=shade[us], cap=cap[us], nail=nail[us])
for k, a in BD['W'].items(): R['flesh_W_' + k] = a[us].astype(F)
for k, a in BD['keys'].items(): R['flesh_K_' + k] = a[us].astype(F)
for k, q in J.items(): R['J_' + k] = np.array(q, float)
np.savez(OUT, **R); print('saved', OUT, f'{time.time() - T0:.0f}s')
